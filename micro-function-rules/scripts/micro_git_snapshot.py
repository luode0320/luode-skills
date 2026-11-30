"""从 Git 基线创建只含普通文件的隔离源码快照。"""
import io
import re
import subprocess
import tarfile
import tempfile
from pathlib import Path, PurePosixPath


def snapshot_baseline(baseline):
    """安全导出 Git tree 并返回由调用方管理的临时目录。

    [参数] baseline: 包含 root 和 base 的基线对象
    [返回] 可调用 cleanup 的临时目录对象
    最近修改时间: 2026-11-30 新增历史版本隔离快照。
    """
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", baseline.base):
        raise ValueError("基线快照必须使用已固定的 Git 树标识")
    listing = subprocess.run(["git", "ls-tree", "-r", "-z", "--full-tree", baseline.base],
                             cwd=str(baseline.root), capture_output=True, timeout=120)
    if listing.returncode:
        raise ValueError("无法读取 Git 基线目录")
    expected = set()
    for entry in listing.stdout.split(b"\0"):
        if not entry:
            continue
        metadata, name = entry.split(b"\t", 1)
        mode, kind, _ = metadata.split(b" ", 2)
        if mode not in (b"100644", b"100755") or kind != b"blob":
            raise ValueError("Git 基线含链接或非普通文件")
        expected.add(name.decode("utf-8"))
    temporary = tempfile.TemporaryDirectory(prefix="micro-baseline-")
    try:
        root = Path(temporary.name)
        if root.resolve().is_relative_to(Path(baseline.root).resolve()):
            raise ValueError("隔离快照不能创建在项目目录内")
        with tempfile.TemporaryDirectory(prefix="micro-archive-") as staging:
            if Path(staging).resolve().is_relative_to(Path(baseline.root).resolve()):
                raise ValueError("临时归档不能创建在项目目录内")
            with (Path(staging) / "baseline.tar").open("w+b") as stream:
                archive = subprocess.run(["git", "archive", "--format=tar", baseline.base],
                                         cwd=str(baseline.root), stdout=stream, stderr=subprocess.PIPE,
                                         timeout=120)
                if archive.returncode:
                    raise ValueError("无法导出 Git 基线快照")
                stream.seek(0)
                actual = extract_archive(stream, root)
        if actual != expected:
            raise ValueError("归档与 Git 基线文件清单不一致")
        if not (Path(temporary.name) / "go.mod").is_file():
            raise ValueError("Git 基线快照缺少 go.mod")
        return temporary
    except BaseException:
        temporary.cleanup()
        raise


def extract_archive(content, root):
    """校验路径和文件类型后逐项解包 Git 归档。

    [参数] content: tar 字节或二进制流; root: 新建隔离目录
    [返回] 已解包的普通文件路径集合；非法条目抛出错误
    最近修改时间: 2026-11-30 禁止路径穿越和链接。
    """
    seen = set()
    files = set()
    stream = io.BytesIO(content) if isinstance(content, bytes) else content
    with tarfile.open(fileobj=stream, mode="r:") as archive:
        for member in archive:
            name = member.name
            path = PurePosixPath(name)
            if (not name or "\\" in name or ":" in name or path.is_absolute()
                    or any(part in (".", "..") for part in name.split("/"))):
                raise ValueError(f"归档路径不安全: {name}")
            target = root.joinpath(*path.parts)
            if not target.resolve().is_relative_to(root.resolve()):
                raise ValueError(f"归档路径越界: {name}")
            if not (member.isfile() or member.isdir()):
                raise ValueError(f"归档包含不允许的文件类型: {name}")
            if target in seen:
                raise ValueError(f"归档包含重复路径: {name}")
            seen.add(target)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            files.add(path.as_posix())
            target.parent.mkdir(parents=True, exist_ok=True)
            source = archive.extractfile(member)
            if source is None:
                raise ValueError(f"无法读取归档文件: {name}")
            with source, target.open("xb") as output:
                while chunk := source.read(1024 * 1024):
                    output.write(chunk)
    return files
