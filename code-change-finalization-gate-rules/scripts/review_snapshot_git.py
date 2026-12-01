"""只读采集 Git 审核版本与索引对象。"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from review_snapshot_content import ContentInspector


class ReviewGit:
    """提供审核范围内的 Git 对象与索引记录。"""

    def __init__(self, directory: Path, paths: list[str]) -> None:
        """固定仓库目录和待核对的字面路径。

        [参数] directory 为当前目录，paths 为仓库相对路径。
        [返回] 无。
        最近修改时间：2026-12-01，记录只读查询的公共参数。
        """
        self.directory = directory
        self.paths = paths
        self.env = os.environ.copy()
        self.env.update(
            GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1",
            GIT_NO_REPLACE_OBJECTS="1", GIT_ALLOW_PROTOCOL="",
        )
        self.command = ["git", "--no-pager", "-c", "core.fsmonitor=false", "--literal-pathspecs"]
        self.bare = self.run(["rev-parse", "--is-bare-repository"]).strip() == b"true"
        self.root = (directory.resolve() if self.bare else
                     Path(os.fsdecode(self.run(["rev-parse", "--show-toplevel"]).rstrip(b"\n"))))
        self.directory = self.root

    def run(self, arguments: list[str]) -> bytes:
        """执行禁用自动刷新和过滤器的 Git 只读查询。

        [参数] arguments 为 Git 子命令及参数。
        [返回] 原始标准输出，失败时抛出错误。
        最近修改时间：2026-12-01，保留路径的原始字节。
        """
        result = subprocess.run(self.command + arguments, cwd=self.directory, env=self.env, capture_output=True)
        if result.returncode:
            raise ValueError(f"无法只读采集 Git 版本：{os.fsdecode(result.stderr).strip()}")
        return result.stdout

    def head(self) -> str:
        """读取当前 HEAD，尚无提交时返回空字符串。

        [参数] 无。
        [返回] 完整提交对象 ID 或空字符串。
        最近修改时间：2026-12-01，区分未创建首提交的仓库。
        """
        try:
            return self.run(["rev-parse", "--verify", "HEAD^{commit}"]).decode("ascii").strip()
        except ValueError as error:
            try:
                reference = self.run(["symbolic-ref", "--quiet", "HEAD"]).decode("utf-8").strip()
            except ValueError:
                raise error
            result = subprocess.run(self.command + ["show-ref", "--verify", "--quiet", reference],
                                    cwd=self.directory, env=self.env, capture_output=True)
            if result.returncode == 1:
                return ""
            raise error

    def index(self) -> dict[str, list[list[str]]]:
        """读取所选路径的全部索引阶段。

        [参数] 无。
        [返回] 路径对应的模式、对象 ID 和阶段列表。
        最近修改时间：2026-12-01，保留冲突中的多个阶段。
        """
        if not self.paths:
            return {}
        data = self.run(["ls-files", "--stage", "-z", "--", *self.paths])
        entries: dict[str, list[list[str]]] = {}
        for row in data.split(b"\0"):
            if row:
                metadata, path = row.split(b"\t", 1)
                entries.setdefault(os.fsdecode(path), []).append(metadata.decode("ascii").split())
        return entries

    def tree(self, revision: str) -> dict[str, list[str]]:
        """读取指定树中所选路径的 Git 对象。

        [参数] revision 为提交对象 ID，空树使用空字符串。
        [返回] 路径对应的模式和对象 ID。
        最近修改时间：2026-12-01，保留提交与首父版本。
        """
        if not revision or not self.paths:
            return {}
        data = self.run(["ls-tree", "-r", "-z", "--full-tree", revision, "--", *self.paths])
        entries = {}
        for row in data.split(b"\0"):
            if row:
                metadata, path = row.split(b"\t", 1)
                mode, _, object_id = metadata.decode("ascii").split()
                entries[os.fsdecode(path)] = [mode, object_id]
        return entries

    def scan_m_blobs(self, object_ids: list[str]) -> dict[str, dict]:
        """流式检查所选 .m Git 对象的全文编码和首行。

        [参数] object_ids 为待检查的完整 Git 对象 ID。
        [返回] 对象 ID 对应的文本状态及首行。
        最近修改时间：2026-12-01，批量检查 .m 全文且不缓存正文。
        """
        if not object_ids:
            return {}
        result = {}
        with subprocess.Popen(self.command + ["cat-file", "--batch"], cwd=self.directory, env=self.env,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
            try:
                # 1. 逐对象请求并流式读取 Git 定长响应。
                for object_id in object_ids:
                    process.stdin.write((object_id + "\n").encode("ascii"))
                    process.stdin.flush()
                    header = process.stdout.readline().split()
                    if len(header) != 3 or header[1] != b"blob":
                        raise ValueError("无法读取审核所需的 Git blob。")
                    remaining = int(header[2])
                    inspector = ContentInspector(True)
                    while remaining:
                        chunk = process.stdout.read(min(65536, remaining))
                        if not chunk:
                            raise ValueError("Git blob 读取不完整。")
                        inspector.feed(chunk)
                        remaining -= len(chunk)
                    if process.stdout.read(1) != b"\n":
                        raise ValueError("Git blob 结束标记不完整。")
                    result[object_id] = inspector.finish()
                process.stdin.close()
                if process.wait() != 0:
                    raise ValueError("Git blob 批量读取失败。")
            except Exception:
                process.kill()
                raise
        return result

    def invalid_blobs(self, object_ids: list[str]) -> set[str]:
        """检查受审文件对象是否在本地且类型为 blob。

        [参数] object_ids 为待检查的完整 Git 对象 ID。
        [返回] 不存在或类型不符的对象 ID 集合。
        最近修改时间：2026-12-01，禁止缺失对象触发远端获取。
        """
        if not object_ids:
            return set()
        request = "".join(f"{object_id}\n" for object_id in object_ids).encode("ascii")
        command = self.command + ["cat-file", "--batch-check=%(objectname) %(objecttype)"]
        process = subprocess.run(command, cwd=self.directory, env=self.env, input=request, capture_output=True)
        lines = process.stdout.splitlines()
        if process.returncode or len(lines) != len(object_ids):
            raise ValueError("无法检查审核所需的 Git 对象。")
        return {object_id for object_id, line in zip(object_ids, lines)
                if line.split() != [object_id.encode("ascii"), b"blob"]}
