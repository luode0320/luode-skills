"""微函数结构和历史版本引用检查。"""
import re
from pathlib import Path


def archived_versions(data, declarations):
    """找出过期标记有效且没有任何生产引用的历史实现。

    [参数] data: 类型盘点; declarations: 项目业务声明
    [返回] 可以证明不可达的历史版本符号集合
    最近修改时间: 2026-11-30 排除无引用的历史调用方。
    """
    archived = set()
    by_symbol = {item["symbol"]: item for item in declarations}
    for item in declarations:
        marker = re.search(r"deprecated-by:\s*([A-Za-z_][A-Za-z0-9_]*)", item.get("doc", ""))
        number = re.search(r"_v([0-9]+)$", item["name"])
        if not marker or not number or data.get("uses", {}).get(item["symbol"]):
            continue
        current = item
        seen = set()
        while current["symbol"] not in seen:
            seen.add(current["symbol"])
            target = re.search(r"deprecated-by:\s*([A-Za-z_][A-Za-z0-9_]*)", current.get("doc", ""))
            if not target:
                break
            next_items = [other for other in declarations if other["name"] == target.group(1)
                          and other["location"]["file"] == item["location"]["file"]
                          and other.get("receiver", "") == item.get("receiver", "")]
            previous_number = re.search(r"_v([0-9]+)$", current["name"])
            next_number = re.search(r"_v([0-9]+)$", target.group(1))
            if len(next_items) != 1 or not previous_number or not next_number or int(next_number.group(1)) <= int(previous_number.group(1)):
                break
            current = next_items[0]
        if any(entry.get("forwarded_to") == current["symbol"] for entry in by_symbol.values()):
            archived.add(item["symbol"])
    return archived


def helper_declared(item):
    """判断声明是否带 helper 私有辅助函数标记。

    [参数] item: 类型化声明
    [返回] 文档注释含 micro-function: helper 时为真
    最近修改时间: 2026-12-09 引入本文件私有辅助函数类别。
    """
    return bool(re.search(r"micro-function:\s*helper\s+\S", item.get("doc", "")))


def check_structure(root, declarations):
    """基于类型化声明检查单元、转发与版本结构。

    [参数] root: 项目根目录; declarations: 已选择的业务声明
    [返回] 结构违规列表
    最近修改时间: 2026-12-09 helper 辅助函数不再计为入口。
    """
    errors = []
    files = {item["location"]["file"] for item in declarations}
    for file in sorted(files):
        units = [item for item in declarations if item["location"]["file"] == file]
        entries = [item for item in units if not re.search(r"_v[0-9]+$", item["name"])
                   and not helper_declared(item)]
        versions = [item for item in units if re.search(r"_v[0-9]+$", item["name"])]
        header = (root / file).read_text(encoding="utf-8").splitlines()[:10]
        if len(entries) > 1 and not re.search(r"exemption:\s*\[?single-file\]?\s+\S", "\n".join(header)):
            errors.append(f"[E 单文件单元] {file}: 存在多个入口")
        for entry in entries:
            if not entry["name"][0].isupper():
                errors.append(f"[F 版本结构] {entry['symbol']}: 业务入口必须导出")
            snake = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", entry["name"])
            snake = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", snake).lower()
            if len(entries) == 1 and Path(file).stem != snake:
                errors.append(f"[E 单文件单元] {file}: 文件名与入口 {entry['name']} 不一致")
            owned = [v for v in versions if v["name"].rsplit("_v", 1)[0].lower() == entry["name"].lower()
                     and v.get("receiver", "") == entry.get("receiver", "")]
            target = entry.get("forwarded_to", "")
            if not owned or target not in {v["symbol"] for v in owned}:
                errors.append(f"[F 版本结构] {entry['symbol']}: 入口未纯转发同单元版本")
            numbers = sorted(int(v["name"].rsplit("_v", 1)[1]) for v in owned)
            if numbers and numbers != list(range(1, max(numbers) + 1)):
                errors.append(f"[F 版本结构] {entry['symbol']}: 版本号不连续或重复")
            for version in owned:
                marker = re.search(r"deprecated-by:\s*([A-Za-z_][A-Za-z0-9_]*)", version.get("doc", ""))
                if version["symbol"] != target and marker is None:
                    errors.append(f"[F 版本结构] {version['symbol']}: 历史版本缺少过期标记")
                if marker and (marker.group(1) not in {v["name"] for v in owned} or version["symbol"] == target):
                    errors.append(f"[F 版本结构] {version['symbol']}: 过期标记无效")
                if marker:
                    by_name = {item["name"]: item for item in owned}
                    current = version
                    seen = set()
                    while current["symbol"] != target and current["symbol"] not in seen:
                        seen.add(current["symbol"])
                        link = re.search(r"deprecated-by:\s*([A-Za-z_][A-Za-z0-9_]*)", current.get("doc", ""))
                        next_item = by_name.get(link.group(1)) if link else None
                        old_num = re.search(r"_v([0-9]+)$", current["name"])
                        next_num = re.search(r"_v([0-9]+)$", next_item["name"]) if next_item else None
                        if not next_item or not old_num or not next_num or int(next_num.group(1)) <= int(old_num.group(1)):
                            break
                        current = next_item
                    if current["symbol"] != target:
                        errors.append(f"[F 版本结构] {version['symbol']}: 过期链必须递增并最终指向活跃版本")
        for version in versions:
            if not any(version["name"].rsplit("_v", 1)[0].lower() == entry["name"].lower()
                       and version.get("receiver", "") == entry.get("receiver", "") for entry in entries):
                errors.append(f"[F 版本结构] {version['symbol']}: 缺少同文件入口")
        active_lines = units[0]["file_lines"] - sum(v["lines"] for v in versions if "deprecated-by:" in v.get("doc", ""))
        if active_lines > 200 and not re.search(r"exemption:\s*\[?file-lines\]?\s+\S", "\n".join(header)):
            errors.append(f"[D 行数] {file}: 活跃代码超过文件行数上限")
        for item in units:
            if (item["parameters"] > 2 or item["results"] > 2) and not re.search(r"exemption:\s*\[?params\]?\s+\S", item.get("doc", "")):
                errors.append(f"[D 参数] {item['symbol']}: 参数或返回值超过上限")
            if item["lines"] > 80 and "deprecated-by:" not in item.get("doc", "") and not re.search(r"exemption:\s*\[?function-lines\]?\s+\S", item.get("doc", "")):
                errors.append(f"[D 行数] {item['symbol']}: 函数超过行数上限")
    return errors
