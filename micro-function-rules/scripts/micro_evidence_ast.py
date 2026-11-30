"""离线编译、复用并清理 Go 语法检查器。"""
import atexit
import hashlib
import json
import os
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

_directories = []


@lru_cache(maxsize=4)
def ast_binary(root, fingerprint):
    """离线编译语法检查器并在进程结束时清理。

    [参数] root: Go 模块根; fingerprint: 源码指纹
    [返回] 临时二进制路径
    最近修改时间: 2026-11-30 避免重复编译。
    """
    directory = tempfile.TemporaryDirectory(prefix="micro-ast-")
    binary = Path(directory.name) / "evidence-ast.exe"
    sources = sorted((Path(__file__).parent / "evidence_ast").glob("*.go"))
    env = dict(os.environ, GOPROXY="off", GOSUMDB="off", GOTOOLCHAIN="local", GOWORK="off")
    try:
        result = subprocess.run(["go", "build", "-o", str(binary), *map(str, sources)], cwd=root, env=env,
                                stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
        if result.returncode:
            raise ValueError("Go 语法检查器编译失败")
    except BaseException:
        directory.cleanup()
        raise
    _directories.append(directory)
    atexit.register(directory.cleanup)
    return binary

def ast_probe(root, request):
    """用 Go 语法树检查受限的入口断言或输出形态。

    [参数] root: Go 模块根; request: 文件、函数、入口包和模式
    [返回] 检查结果和标准化实参
    最近修改时间: 2026-11-30 验证调用与输出关系。
    """
    sources = sorted((Path(__file__).parent / "evidence_ast").glob("*.go"))
    fingerprint = hashlib.sha256(b"".join(p.name.encode("utf-8") + b"\0" + p.read_bytes() for p in sources)).hexdigest()
    binary = ast_binary(root, fingerprint)
    result = subprocess.run([str(binary), "-file", str(request["file"]), "-function", request["function"], "-import", request["import"], "-entry", request["entry"], "-mode", request["mode"], "-category", request.get("category", "")], cwd=root, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    if result.returncode:
        return False, None
    if request["mode"] == "main":
        return True, json.loads(result.stdout.decode("utf-8"))
    return True, None

def cleanup_ast_cache():
    """清理语法检查器临时目录并清除缓存。

    [参数] 无
    [返回] 无；清理失败时抛出异常
    最近修改时间: 2026-11-30 显式暴露清理失败。
    """
    errors = []
    for directory in _directories[:]:
        try:
            directory.cleanup()
            atexit.unregister(directory.cleanup)
            _directories.remove(directory)
        except OSError as exc:
            errors.append(exc)
    ast_binary.cache_clear()
    if errors:
        raise OSError("语法检查器临时目录清理失败") from errors[0]
