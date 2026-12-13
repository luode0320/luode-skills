"""递归执行根 test 目录中所有 *_test.py 测试。"""

from __future__ import annotations

from pathlib import Path
import importlib.util
import sys
import unittest


TEST_ROOT = Path(__file__).resolve().parent

# 测试通过 importlib 加载镜像目录下的测试文件，测试文件再导入被测生产模块；
# 这些导入会让 Python 把被测模块编译成 .pyc 写回生产目录。
# 关闭字节码写入，保证跑测试不污染工作树。
sys.dont_write_bytecode = True


def test_directories() -> list[Path]:
    """返回直接包含 *_test.py 的目录，避免测试发现依赖包目录。

    [参数] 无。
    [返回] list[Path]：含测试文件的目录列表。
    最近修改时间：2026-12-14 02:10:00；补充返回测试目录列表的元信息说明。
    """
    return sorted({path.parent for path in TEST_ROOT.rglob("*_test.py")})


def load_test_file(path: Path) -> None:
    """显式加载单个测试文件，不要求镜像目录可导入。

    [参数] path: 待加载的测试文件路径。
    [返回] None；加载失败时抛出 ImportError。
    最近修改时间：2026-12-14 02:10:00；补充加载单个测试文件的元信息说明。
    """
    # 1) 把测试文件所在目录加入导入路径，使同目录 fixture 模块可被正常导入。
    directory = str(path.parent)
    if directory not in sys.path:
        sys.path.insert(0, directory)
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"unable to load test module: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)


def main() -> int:
    """运行全部根测试并返回进程退出码。

    [参数] 无。
    [返回] int：全部通过返回 0，否则返回 1。
    最近修改时间：2026-12-14 02:10:00；补充运行全部根测试的元信息说明。
    """
    # 1. 显式加载每个 *_test.py，确保未添加 __init__.py 的镜像目录也能递归执行。
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for directory in test_directories():
        for path in sorted(directory.glob("*_test.py")):
            load_test_file(path)
            suite.addTests(loader.loadTestsFromModule(sys.modules[path.stem]))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    sys.exit(main())
