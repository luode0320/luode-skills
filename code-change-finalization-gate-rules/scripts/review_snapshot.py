"""为审核范围及对应版本生成可复核快照。"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from review_snapshot_git import ReviewGit
from review_snapshot_worktree import matlab_rule, read_worktree_file


@dataclass
class SnapshotRequest:
    """审核范围、路径、片段与已加载规则。"""

    scope: bytes
    paths: list[str]
    snippet: bytes | None
    rules: dict[str, str]


@dataclass
class ReviewSnapshot:
    """供加载器和校验器交换的审核快照。"""

    token: str
    required: dict[str, list[str]]
    limitations: list[str]
    coverage: dict[str, list[str]]


def scope_sections(raw: bytes) -> dict[str, list[str]]:
    """解析已验证的范围分组。

    [参数] raw 为包含结束标志的原始范围字节。
    [返回] 各分组名称及对应内容。
    最近修改时间：2026-12-01，保留历史对象和审核模式。
    """
    if not raw:
        return {"[direct]": []}
    groups = raw[1:-1].decode("utf-8", errors="surrogateescape").split("\0\0")
    return {group.split("\0")[0]: group.split("\0")[1:] for group in groups[:-1]}


def choose_git_rules(request: dict, state: dict) -> None:
    """从 Git 对象版本确定 .m 文件使用的规则。

    [参数] request 包含 Git 查询和路径，state 保存规则集合与限制。
    [返回] 无，原位补充选择结果。
    最近修改时间：2026-12-01，覆盖基线、目标与索引阶段。
    """
    git = request["git"]
    all_objects = {metadata[1] for entries in request["versions"] for metadata in entries.values()
                   if metadata[0] in {"100644", "100755", "120000"}}
    invalid = git.invalid_blobs(sorted(all_objects))
    object_ids = {metadata[1] for entries in request["versions"] for path, metadata in entries.items()
                  if path.endswith(".m") and metadata[0] in {"100644", "100755"} and metadata[1] not in invalid}
    blobs = git.scan_m_blobs(sorted(object_ids))
    # 1. 对每个 .m 版本检查全文编码并选择首行对应的规则。
    for entries in request["versions"]:
        for path, metadata in entries.items():
            mode, object_id = metadata[:2]
            if object_id in invalid:
                state["limitations"].append(f"{path}：所需 Git blob 缺失或类型不符")
                continue
            if mode in {"120000", "160000"}:
                note = ("仅审核符号链接元数据，未覆盖链接目标内容" if mode == "120000"
                        else "仅审核子模块指针元数据，未覆盖子模块内部")
                state["coverage"].setdefault(path, set()).add(note)
                if path.endswith(".m"):
                    state["required"].setdefault(path, set()).update(("matlab.md", "objc.md"))
                continue
            if not path.endswith(".m"):
                continue
            if mode not in {"100644", "100755"}:
                state["limitations"].append(f"{path}：Git 版本无法判定 .m 语言")
                continue
            content = blobs[object_id]
            if not content["text"]:
                state["limitations"].append(f"{path}：Git 版本含 NUL 或不是 UTF-8 文本")
                continue
            try:
                rule = matlab_rule(bytes.fromhex(content["first"]), content["first_truncated"])
                state["required"].setdefault(path, set()).add(rule)
            except ValueError:
                state["limitations"].append(f"{path}：Git 版本无法判定 .m 语言")


def choose_worktree_rules(request: dict, state: dict) -> None:
    """从工作树版本确定 .m 语言并记录无法取证的路径。

    [参数] request 为工作树内容摘要，state 保存规则集合与限制。
    [返回] 无，原位补充选择结果。
    最近修改时间：2026-12-01，保留文件类型与覆盖限制。
    """
    for path, value in request["worktree"].items():
        kind = value["kind"]
        if kind == "symlink":
            state["coverage"].setdefault(path, set()).add("仅审核符号链接元数据，未覆盖链接目标内容")
            if path.endswith(".m"):
                state["required"].setdefault(path, set()).update(("matlab.md", "objc.md"))
            continue
        if kind == "directory" and path in request["gitlinks"]:
            state["coverage"].setdefault(path, set()).add("仅审核子模块指针元数据，未覆盖子模块内部")
            if path.endswith(".m"):
                state["required"].setdefault(path, set()).update(("matlab.md", "objc.md"))
            continue
        if kind in {"outside", "directory", "special"}:
            state["limitations"].append(f"{path}：无法安全绑定工作树内容（{kind}）")
        if not path.endswith(".m") or kind == "missing":
            continue
        if kind != "file":
            state["limitations"].append(f"{path}：工作树版本无法判定 .m 语言")
            continue
        if not value["text"]:
            state["limitations"].append(f"{path}：工作树版本含 NUL 或不是 UTF-8 文本")
            continue
        try:
            rule = matlab_rule(bytes.fromhex(value["first"]), value["first_truncated"])
            state["required"].setdefault(path, set()).add(rule)
        except ValueError:
            state["limitations"].append(f"{path}：工作树版本无法判定 .m 语言")


def capture_git_snapshot(request: SnapshotRequest, sections: dict) -> dict:
    """采集 Git 目标和工作树的审核状态。

    [参数] request 为审核输入，sections 为范围分组。
    [返回] 含版本数据、必需规则与覆盖限制的字典。
    最近修改时间：2026-12-01，绑定历史对象、索引和工作树内容。
    """
    git = ReviewGit(Path.cwd(), request.paths)
    result = {"root": str(git.root.resolve()), "required": {}, "limitations": [], "coverage": {}}
    historical = "[commit]" in sections or "[tip]" in sections
    # 1. 历史审核使用范围中已解析的不可变对象。
    if historical:
        base = sections["[base]"][0]
        target = sections.get("[commit]", sections.get("[tip]"))[0]
        trees = [git.tree("" if base == "(empty tree)" else base), git.tree(target)]
        choose_git_rules({"git": git, "versions": trees}, result)
        return result
    # 2. 工作树审核绑定 HEAD、索引各阶段及文件实际字节。
    if git.bare:
        raise ValueError("当前仓库没有工作树，不能采集工作树快照。")
    head = git.head()
    index = git.index()
    head_tree = git.tree(head)
    worktree = {path: read_worktree_file(git.root, path) for path in request.paths}
    result.update(head=head, index=index, worktree=worktree)
    for path, rows in index.items():
        if any(entry[2] != "0" for entry in rows):
            result["coverage"].setdefault(path, set()).add("存在未合并索引阶段，工作树冲突未解决")
    if "[code]" not in sections:
        versions = [head_tree]
        versions.extend({path: entry for path, rows in index.items() for entry in rows if entry[2] == stage}
                        for stage in ("0", "1", "2", "3"))
        choose_git_rules({"git": git, "versions": versions}, result)
    gitlinks = {path for path, entry in head_tree.items() if entry[0] == "160000"}
    gitlinks.update(path for path, rows in index.items() if any(entry[0] == "160000" for entry in rows))
    choose_worktree_rules({"worktree": worktree, "gitlinks": gitlinks}, result)
    for path, value in worktree.items():
        if value["kind"] == "missing" and ("[code]" in sections or (path not in head_tree and path not in index)):
            result["limitations"].append(f"{path}：所选文件不存在且没有可审的当前版本")
    return result


def capture_snapshot(request: SnapshotRequest) -> ReviewSnapshot:
    """固定范围、内容和规则，并生成供验证使用的摘要。

    [参数] request 为审核范围、片段与已加载规则。
    [返回] 快照摘要、各 .m 路径必需规则和覆盖限制。
    最近修改时间：2026-12-01，防止旧证据认证新版本。
    """
    sections = scope_sections(request.scope)
    data = {"scope": hashlib.sha256(request.scope).hexdigest(), "paths": request.paths}
    data["rules"] = {name: hashlib.sha256(body.encode("utf-8")).hexdigest()
                     for name, body in request.rules.items()}
    if "[snippet]" in sections:
        content = request.snippet
        if not content or b"\0" in content:
            raise ValueError("片段审核需要通过标准输入提供非空 UTF-8 文本。")
        content.decode("utf-8")
        data.update(snippet=hashlib.sha256(content).hexdigest(), required={}, limitations=[], coverage={})
        if request.paths[0].endswith(".m"):
            data["required"][request.paths[0]] = {matlab_rule(content.split(b"\n", 1)[0])}
    else:
        data.update(capture_git_snapshot(request, sections))
    for path in request.paths:
        if path.endswith(".m") and path not in data["required"]:
            data["limitations"].append(f"{path}：没有可判定语言的受审版本")
    data["required"] = {path: sorted(rules) for path, rules in data["required"].items()}
    data["limitations"] = sorted(set(data["limitations"]))
    data["coverage"] = {path: sorted(notes) for path, notes in data["coverage"].items()}
    packed = json.dumps(data, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")
    return ReviewSnapshot("sha256:" + hashlib.sha256(packed).hexdigest(), data["required"],
                          data["limitations"], data["coverage"])
