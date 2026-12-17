#!/usr/bin/env python3
"""GitHub Release 发布前置只读检查。

本脚本只做只读盘点，不做任何写远端、写历史的动作，输出 JSON 结论供发布流程判读。

用法：
    python github-release-rules/scripts/release_preflight.py --repo <owner>/<repo> --tag <tag>
    python github-release-rules/scripts/release_preflight.py --repo <owner>/<repo> --tag <tag> --json
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

# 检查项标识：与输出中的 check 字段一一对应。
CHECK_AUTH = "gh_auth"
CHECK_WORKFLOW = "workflow_list"
CHECK_TAG = "remote_tag"
CHECK_RELEASE = "release_list"
CHECK_DIRTY = "worktree_status"

# 阻断级结论：出现即表示不能进入写操作阶段。
BLOCKING_LEVELS = ("BLOCK",)

# 可选命令：gh 未安装时降级为阻断而不是误报通过。
OPTIONAL_COMMAND = "gh"

# 证据字段统一截断长度，避免日志过长。
EVIDENCE_LIMIT = 500


def run_command(command: list, cwd=None) -> dict:
    """执行只读命令并返回结构化结果。

    [参数] command: 命令参数列表；cwd: 可选的工作目录。
    [返回] dict：含 returncode、stdout、stderr 与 combined 字段的执行结果。
    最近修改时间：2026-12-17 04:10:00；新增只读命令执行入口。
    """
    try:
        completed = subprocess.run(
            command,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as error:
        message = str(error)
        return {"returncode": 127, "stdout": "", "stderr": message, "combined": message}
    stdout = completed.stdout or ""
    stderr = completed.stderr or ""
    return {
        "returncode": completed.returncode,
        "stdout": stdout,
        "stderr": stderr,
        "combined": stdout + stderr,
    }


def check_auth() -> dict:
    """检查 gh 登录状态与缺失的权限范围。

    [参数] 无。
    [返回] dict：含 level、detail 与 evidence 字段的检查结论。
    最近修改时间：2026-12-17 04:10:00；新增登录状态检查。
    """
    if shutil.which(OPTIONAL_COMMAND) is None:
        return {
            "level": "BLOCK",
            "detail": "未找到 gh 命令，无法确认登录状态",
            "evidence": "",
        }
    result = run_command([OPTIONAL_COMMAND, "auth", "status"])
    if result["returncode"] != 0:
        return {
            "level": "BLOCK",
            "detail": "gh 未登录或凭据失效",
            "evidence": result["combined"].strip()[:EVIDENCE_LIMIT],
        }
    detail = "已登录"
    if "missing scopes" in result["combined"]:
        detail = "已登录，但存在缺失的权限范围（仅影响跨组织读取，不阻断个人仓库发布）"
    return {
        "level": "PASS",
        "detail": detail,
        "evidence": result["combined"].strip()[:EVIDENCE_LIMIT],
    }


def check_workflows(repo: str) -> dict:
    """统计目标仓库注册的工作流数量并判定发布路径。

    [参数] repo: 目标仓库，格式 owner/name。
    [返回] dict：含 level、detail、count 与 evidence 字段的检查结论。
    最近修改时间：2026-12-17 04:10:00；新增工作流注册数量检查。
    """
    result = run_command([OPTIONAL_COMMAND, "workflow", "list", "--repo", repo])
    if result["returncode"] != 0:
        return {
            "level": "BLOCK",
            "detail": "读取工作流列表失败，无法判定发布路径",
            "count": None,
            "evidence": result["combined"].strip()[:EVIDENCE_LIMIT],
        }
    names = [line.strip() for line in result["stdout"].splitlines() if line.strip()]
    count = len(names)
    if count == 0:
        return {
            "level": "WARN",
            "detail": "该仓库注册了 0 个工作流，tag 触发流水线路径不可用，必须降级为 gh 手工发布",
            "count": count,
            "evidence": "",
        }
    return {
        "level": "PASS",
        "detail": f"该仓库注册了 {count} 个工作流，可核对是否存在 tag 触发工作流",
        "count": count,
        "evidence": "\n".join(names[:20]),
    }


def check_remote_tag(repo_remote: str, tag: str) -> dict:
    """检查远端是否已存在同名 tag。

    [参数] repo_remote: 远端地址；tag: 目标 tag 名。
    [返回] dict：含 level、detail 与 evidence 字段的检查结论。
    最近修改时间：2026-12-17 04:10:00；新增远端 tag 查重检查。
    """
    result = run_command(["git", "ls-remote", "--tags", repo_remote])
    if result["returncode"] != 0:
        return {
            "level": "BLOCK",
            "detail": "读取远端 tag 列表失败",
            "evidence": result["combined"].strip()[:EVIDENCE_LIMIT],
        }
    suffix = "refs/tags/" + tag
    hits = [line.strip() for line in result["stdout"].splitlines() if line.strip().endswith(suffix)]
    if not hits:
        return {"level": "PASS", "detail": "远端尚无同名 tag", "evidence": ""}
    return {
        "level": "BLOCK",
        "detail": "远端已存在同名 tag，需先确认是否重打 tag，不得直接覆盖推送",
        "evidence": "\n".join(hits),
    }


def check_releases(repo: str, tag: str) -> dict:
    """检查目标 tag 下是否已有 release 记录或残留 draft。

    [参数] repo: 目标仓库，格式 owner/name；tag: 目标 tag 名。
    [返回] dict：含 level、detail、drafts 与 evidence 字段的检查结论。
    最近修改时间：2026-12-17 04:10:00；新增 release 记录与残留 draft 检查。
    """
    result = run_command([OPTIONAL_COMMAND, "api", f"repos/{repo}/releases"])
    if result["returncode"] != 0:
        return {
            "level": "WARN",
            "detail": "读取 release 列表失败，需人工用 gh release list 复核",
            "drafts": [],
            "evidence": result["combined"].strip()[:EVIDENCE_LIMIT],
        }
    raw = result["stdout"].strip()
    records = []
    if raw:
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            parsed = []
        if isinstance(parsed, list):
            records = [item for item in parsed if isinstance(item, dict)]
    matched = [
        {
            "id": item.get("id"),
            "draft": bool(item.get("draft")),
            "prerelease": bool(item.get("prerelease")),
            "assets": len(item.get("assets") or []),
        }
        for item in records
        if item.get("tag_name") == tag
    ]
    drafts = [item for item in matched if item["draft"]]
    if drafts:
        return {
            "level": "BLOCK",
            "detail": f"该 tag 下存在 {len(drafts)} 条 draft 记录，需先清理再发布",
            "drafts": drafts,
            "evidence": json.dumps(matched, ensure_ascii=False)[:EVIDENCE_LIMIT],
        }
    if matched:
        return {
            "level": "BLOCK",
            "detail": f"该 tag 下已存在 {len(matched)} 条 release 记录，不得重复创建",
            "drafts": [],
            "evidence": json.dumps(matched, ensure_ascii=False)[:EVIDENCE_LIMIT],
        }
    return {
        "level": "PASS",
        "detail": "该 tag 下没有 release 记录",
        "drafts": [],
        "evidence": "",
    }


def check_worktree(repo_root: Path) -> dict:
    """盘点工作树脏文件数量。

    [参数] repo_root: 本地仓库根目录。
    [返回] dict：含 level、detail 与 count 字段的检查结论。
    最近修改时间：2026-12-17 04:10:00；新增工作树脏文件盘点。
    """
    result = run_command(["git", "status", "--short"], cwd=repo_root)
    if result["returncode"] != 0:
        return {"level": "WARN", "detail": "读取工作树状态失败", "count": None}
    lines = [line for line in result["stdout"].splitlines() if line.strip()]
    count = len(lines)
    if count == 0:
        return {"level": "PASS", "detail": "工作树干净", "count": 0}
    return {
        "level": "WARN",
        "detail": f"工作树有 {count} 项脏文件，发布提交须只纳入本次相关文件",
        "count": count,
    }


def build_report(repo: str, tag: str, repo_root: Path) -> dict:
    """汇总全部只读检查项并生成发布前置结论。

    [参数] repo: 目标仓库，格式 owner/name；tag: 目标 tag 名；repo_root: 本地仓库根目录。
    [返回] dict：含 checks、blocking 与 verdict 字段的完整报告。
    最近修改时间：2026-12-17 04:10:00；新增前置检查报告汇总入口。
    """
    checks = [
        {"check": CHECK_AUTH, **check_auth()},
        {"check": CHECK_WORKFLOW, **check_workflows(repo)},
        {"check": CHECK_TAG, **check_remote_tag("origin", tag)},
        {"check": CHECK_RELEASE, **check_releases(repo, tag)},
        {"check": CHECK_DIRTY, **check_worktree(repo_root)},
    ]
    blocking = [item["check"] for item in checks if item["level"] in BLOCKING_LEVELS]
    if blocking:
        verdict = "BLOCKED：先清掉阻断项再进入写操作阶段"
    elif any(item["level"] == "WARN" for item in checks):
        verdict = "PROCEED_WITH_CAUTION：无阻断项，但有需要人工确认的告警"
    else:
        verdict = "READY：前置检查通过"
    return {
        "repo": repo,
        "tag": tag,
        "checks": checks,
        "blocking": blocking,
        "verdict": verdict,
    }


def main() -> int:
    """执行发布前置只读检查并输出结论。

    [参数] 无：全部参数来自命令行。
    [返回] int：存在阻断项时返回 2，否则返回 0。
    最近修改时间：2026-12-17 04:10:00；新增命令行入口。
    """
    parser = argparse.ArgumentParser(description="GitHub Release 发布前置只读检查")
    parser.add_argument("--repo", required=True, help="目标仓库，格式 owner/name")
    parser.add_argument("--tag", required=True, help="目标 tag 名")
    parser.add_argument("--json", action="store_true", help="只输出 JSON")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[2]
    report = build_report(args.repo, args.tag, repo_root)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"目标仓库: {report['repo']}")
        print(f"目标 tag: {report['tag']}")
        for item in report["checks"]:
            print(f"[{item['level']}] {item['check']}: {item['detail']}")
        print(f"结论: {report['verdict']}")
    return 2 if report["blocking"] else 0


if __name__ == "__main__":
    sys.exit(main())
