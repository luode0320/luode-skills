from dataclasses import dataclass
from pathlib import Path
from micro_base import log


MARKER_SECTION_HEADER = "微函数架构约束"



MARKER_SECTION_BODY = """本项目采用微函数架构, 由 `micro-function-rules` skill 守护。

- 业务函数强制单一调用方: 外部只调无后缀入口函数; 出现第二个调用方时克隆为独立函数单元, 禁止在共享函数里加分支或 flag。
- 业务函数按「入口 + 版本化实现」组织为单文件函数单元: 文件名即入口函数名, 实现函数首版即带 `_v1` 后缀。
- 实现只增不改: 已提交的 `_vN` 实现函数体永不原地修改, 任何修改一律新增 `_vN+1` 版本并把入口调用改指新版本; 旧版本标记过期后全部保留。
- 入口函数只做转发, 禁止写业务逻辑; 实现函数只能被本文件入口调用, 外部禁止直接引用 `_vN` 实现。
- 文件内拆分子步骤用 `micro-function: helper <理由>` 声明私有辅助函数(允许副作用, 只能被本文件调用, 被外部引用即 FAIL); 修改被活跃版本调用的 helper 等同于改该版本, 须提供该版本的测试证据。
- 新增/修改业务函数收口前必须有覆盖「主路径 + 边界情况 + 异常路径」三类用例的单元测试通过(增量强制)。
- 版本切换与共享函数改动前必须冻结输入输出基线(契约冻结)。
- 改动后用 `micro_function.py check` 校验门禁。"""



DESIGN_SECTION_HEADER = "微函数架构与函数单元索引"



DESIGN_SECTION_BODY = """本项目采用微函数架构。业务函数按「入口 + `_vN` 实现」组织为单文件函数单元, 外部只调入口, 实现只增不改; 架构约束见规则文件的「微函数架构约束」章节。"""



@dataclass
class RuleSection:
    header: str
    body: str


def upsert_section(file_path, section):
    """幂等 upsert 一个 `## 章节` 到 Markdown 文件。

    [参数] file_path: 目标 Markdown 文件路径; section: 章节标题及正文
    [返回] "created"(新建文件) / "updated"(替换已有章节) / "appended"(追加到文末)
    最近修改时间: 2026-10-20 恢复原有函数。
    规则: 按 `## header` 定位; 已存在则替换该章节正文直到下一个 `## `; 不存在则追加; 重复运行不堆叠。
    """
    header, body = section.header, section.body
    header_line = f"## {header}"
    section = f"{header_line}\n\n{body}\n"
    if not file_path.exists():
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(f"# {file_path.stem}\n\n{section}", encoding="utf-8")
        return "created"
    lines = file_path.read_text(encoding="utf-8").split("\n")
    out = []
    i = 0
    total = len(lines)
    replaced = False
    while i < total:
        if lines[i].strip() == header_line:
            out.append(header_line)
            out.append("")
            out.extend(body.split("\n"))
            out.append("")
            i += 1
            while i < total and not lines[i].startswith("## "):
                i += 1
            replaced = True
            continue
        out.append(lines[i])
        i += 1
    if not replaced:
        while out and out[-1].strip() == "":
            out.pop()
        out.append("")
        out.append(header_line)
        out.append("")
        out.extend(body.split("\n"))
        out.append("")
    file_path.write_text("\n".join(out), encoding="utf-8")
    return "updated" if replaced else "appended"



def cmd_init(args):
    """init 子命令: 幂等写入微函数标记到目标项目规则文件与 项目设计.md。

    [参数] args: argparse 解析结果(含 root)
    [返回] 退出码 0
    最近修改时间: 2026-10-20 恢复原有函数。
    """
    root = Path(args.root).resolve()
    log(f"开始写入微函数标记: root={root}")
    for rule_file in ["CLAUDE.md", "AGENTS.md"]:
        result = upsert_section(root / rule_file, RuleSection(MARKER_SECTION_HEADER, MARKER_SECTION_BODY))
        log(f"  {rule_file}: 微函数架构约束章节 -> {result}")
    result = upsert_section(root / "项目设计.md", RuleSection(DESIGN_SECTION_HEADER, DESIGN_SECTION_BODY))
    log(f"  项目设计.md: 微函数架构与函数单元索引段 -> {result}")
    log("微函数标记写入完成(幂等, 重复运行不重复堆叠)")
    return 0
