from micro_common import BUSINESS_DIRS, VERSION_SUFFIX_RE


def log(message):
    """向控制台输出过程日志(带前缀便于观察执行进度)。

    [参数] message: 日志正文
    [返回] 无
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    print(f"[micro-function] {message}")


def classify_function(name):
    """按命名把函数分为入口函数与版本实现函数。

    [参数] name: 函数名
    [返回] (kind, base)；kind 为 "entry" 或 "impl"；impl 时 base 为去掉 _vN 的入口名
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    match = VERSION_SUFFIX_RE.match(name)
    if match:
        return "impl", match.group("base")
    return "entry", name


def list_business_go_files(root, business_dir):
    """列出源码根下业务目录内的全部 .go 文件。

    [参数] root: 项目根目录 Path; business_dir: 源码根相对路径(如 internal)
    [返回] .go 文件 Path 列表
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    source_root = root / business_dir
    files = []
    if not source_root.is_dir():
        return files
    for biz in BUSINESS_DIRS:
        for domain in sorted(source_root.iterdir()) if source_root.is_dir() else []:
            target = domain / biz
            if target.is_dir():
                files.extend(sorted(target.rglob("*.go")))
    # 兼容业务目录直接挂在源码根下的形态(无域中间层)
    for biz in BUSINESS_DIRS:
        direct = source_root / biz
        if direct.is_dir():
            files.extend(sorted(direct.rglob("*.go")))
    # 去重并保持稳定顺序
    seen = set()
    unique = []
    for f in files:
        if f not in seen:
            seen.add(f)
            unique.append(f)
    return unique
