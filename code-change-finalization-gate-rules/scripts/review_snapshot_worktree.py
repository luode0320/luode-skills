"""只读采集工作树文件内容与路径类型。"""

from __future__ import annotations

import hashlib
import os
import stat
from pathlib import Path, PurePosixPath

from review_snapshot_content import ContentInspector


def read_worktree_file(root: Path, name: str) -> dict[str, str]:
    """采集单个仓库路径的内容摘要和语言选择信息。

    [参数] root 为仓库根目录，name 为仓库相对路径。
    [返回] 类型、摘要和首行字节的十六进制表示。
    最近修改时间：2026-12-01，禁止读取仓库外的链接目标。
    """
    relative = PurePosixPath(name)
    if relative.is_absolute() or not relative.parts or ".." in relative.parts:
        raise ValueError(f"审核路径不是仓库相对路径：{name!r}")
    path = root.joinpath(*relative.parts)
    if not path.parent.resolve().is_relative_to(root.resolve()):
        return {"kind": "outside"}
    try:
        mode = path.lstat().st_mode
    except (FileNotFoundError, NotADirectoryError):
        return {"kind": "missing"}
    permissions = f"{stat.S_IMODE(mode):o}"
    if stat.S_ISLNK(mode):
        target = os.fsencode(os.readlink(path))
        return {"kind": "symlink", "mode": permissions, "digest": hashlib.sha256(target).hexdigest()}
    if not stat.S_ISREG(mode):
        return {"kind": "directory" if stat.S_ISDIR(mode) else "special", "mode": permissions}

    # 1. 对文件字节流计算摘要，并保留首行用于语言判定。
    inspector = ContentInspector(True) if name.endswith(".m") else None
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(65536), b""):
            if inspector:
                inspector.feed(chunk)
            else:
                digest.update(chunk)
    result = {"kind": "file", "mode": permissions, "digest": digest.hexdigest()}
    if inspector:
        result.update(inspector.finish())
    return result


def matlab_rule(first_line: bytes, truncated: bool = False) -> str:
    """根据 .m 文件首行选择实际语言规则。

    [参数] first_line 为首行原始字节，truncated 表示首行前缀已截断。
    [返回] MATLAB 或 Objective-C 规则文件名。
    最近修改时间：2026-12-01，按审核版本分别判断语言。
    """
    text = first_line.decode("utf-8-sig", errors="ignore").lstrip()
    prefixes = ("#import", "#include", "@interface", "//")
    if truncated and not text.startswith(prefixes) and len(text) < len("@interface"):
        raise ValueError(".m 首行过长，无法确认语言。")
    return "objc.md" if text.startswith(prefixes) else "matlab.md"
