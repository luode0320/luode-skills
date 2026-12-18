# -*- coding: utf-8 -*-
"""凭据政策契约测试。

验证相关 Skill 的 SKILL.md 中凭据口径已统一为：
- 凭据由项目代码 / 配置 / 环境变量自行控制
- 知识库 `60-Secrets/` 只作集中备份，可靠来源出现的新凭据或更新同步备份一份
- 禁止在过程性输出中回显凭据原值

不读取真实密钥，不连接外部服务。
"""

import os
import re
import sys
import unittest

SKILLS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "skills")
if not os.path.isdir(SKILLS_DIR):
    SKILLS_DIR = os.path.join(os.path.dirname(__file__), "..", "..")
if not os.path.isdir(SKILLS_DIR):
    SKILLS_DIR = "."


def _read_skill(name: str) -> str:
    """读取 skill 的 SKILL.md 文件内容。

    [参数] name: skill 目录名。
    [返回] str：文件内容；文件不存在时返回空串。
    最近修改时间：2026-12-12 20:30:00；补齐函数头元信息。
    """
    path = os.path.join(SKILLS_DIR, name, "SKILL.md")
    if not os.path.isfile(path):
        # 也尝试在 skills 目录下找
        path2 = os.path.join(SKILLS_DIR, "skills", name, "SKILL.md")
        if os.path.isfile(path2):
            path = path2
        else:
            return ""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


class CredentialPolicyContractTest(unittest.TestCase):
    """凭据政策契约测试：验证九个 Skill 口径统一。"""

    # 瘦身后保留凭据自行控制、知识库备份与禁回显口径的活跃 skill。
    SKILLS = [
        "context-recovery-rules",
        "imagegen",
        "knowledge-flow",
    ]

    # 旧口径模式 - 出现即视为残留
    OLD_PATTERNS = [
        "不得明文写真实",
        "不得写入真实密钥",
        "案例中禁止写入 API key",
        "必须留空由用户自行填写",
        "只从本机环境变量读取",
    ]

    # 新口径模式 - 至少应包含一个
    NEW_PATTERNS = [
        "60-Secrets",
        "知识库",
        "备份",
        "自行控制",
        "允许写入",
        "允许明文",
    ]

    # 禁止回显模式 - 必须保留
    FORBID_ECHO_PATTERNS = [
        "禁止在",
        "过程性输出",
        "不得回显",
        "禁止泄露",
        "禁止回显",
        "Token 明文",
    ]

    def test_01_no_old_patterns(self):
        """八个 Skill 不得有旧口径残留。

        最近修改时间：2026-12-12 20:30:00；补齐函数头元信息。
        """
        failures = []
        for skill in self.SKILLS:
            content = _read_skill(skill)
            if not content:
                continue
            for pattern in self.OLD_PATTERNS:
                if pattern in content:
                    failures.append(f"{skill}: 旧口径残留 '{pattern}'")
        self.assertEqual([], failures, "旧口径残留:\n" + "\n".join(failures))

    def test_02_has_new_patterns(self):
        """八个 Skill 至少包含一个新口径。

        最近修改时间：2026-12-12 20:30:00；补齐函数头元信息。
        """
        failures = []
        for skill in self.SKILLS:
            content = _read_skill(skill)
            if not content:
                failures.append(f"{skill}: 文件不存在或无法读取")
                continue
            found = any(p in content for p in self.NEW_PATTERNS)
            if not found:
                failures.append(f"{skill}: 未找到新口径")
        self.assertEqual([], failures, "缺少新口径:\n" + "\n".join(failures))

    def test_03_keeps_forbid_echo(self):
        """八个 Skill 保留禁止过程性输出回显的口径。

        最近修改时间：2026-12-12 20:30:00；补齐函数头元信息。
        """
        failures = []
        for skill in self.SKILLS:
            content = _read_skill(skill)
            if not content:
                continue
            has_forbid = any(p in content for p in self.FORBID_ECHO_PATTERNS)
            if not has_forbid:
                failures.append(f"{skill}: 缺少禁止过程性输出回显")
        self.assertEqual([], failures, "缺少禁止回显:\n" + "\n".join(failures))

    def test_04_agents_md_declares_project_control_and_vault_backup(self):
        """验证受管规则文件声明凭据由项目自行控制并备份一份到知识库 60-Secrets。

        判据：AGENTS.md 必须存在「凭据与服务器信息由项目自行控制并备份知识库」受管章节，
        且同时包含项目自行控制、知识库备份口径（没有就备份、有变化就更新）、真实凭据有意持久化与过程性输出禁回显口径，
        不得残留旧的「默认落点」「只作回退」表述。

        最近修改时间：2026-12-16；随凭据口径改为项目自行控制 + 知识库备份同步契约。
        """
        agents_path = os.path.join(SKILLS_DIR, "AGENTS.md")
        if not os.path.isfile(agents_path):
            agents_path = os.path.join(os.path.dirname(SKILLS_DIR), "AGENTS.md")
        if not os.path.isfile(agents_path):
            self.skipTest("AGENTS.md 不可读取")
        with open(agents_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("## 凭据与服务器信息由项目自行控制并备份知识库（最高优先级，强制）", content)
        self.assertIn("自行控制", content)
        self.assertIn("60-Secrets", content)
        self.assertIn("备份", content)
        self.assertIn("有意持久化", content)
        self.assertIn("过程性输出中回显凭据原值", content)
        self.assertIn("没有就备份", content)
        self.assertIn("有变化就更新", content)
        self.assertIn("值没有变化时不重复写", content)
        self.assertNotIn("凭据与服务器信息默认存知识库", content)
        self.assertNotIn("默认落点", content)
        self.assertNotIn("只作回退", content)

    def test_05_knowledge_flow_carries_credential_contract(self):
        """验证 knowledge-flow 承载现行凭据存取契约。

        原用例读的是已随 2026-12-15 Skill 瘦身删除的 skill-hit-check-rules，
        目录不存在时只会 skip，用例长期处于「跳过即通过」状态，实际什么都没验。
        现行凭据存取契约的 owner 是 knowledge-flow：它同时负责 60-Secrets 备份落点、
        索引定位顺序与过程性输出禁回显。此用例改为直接断言该 owner 的契约正文。

        与 test_03（禁止回显）、test_04（AGENTS.md 受管章节）的分工：
        本用例盯 knowledge-flow 自身的凭据路由与备份口径契约。

        最近修改时间：2026-12-12 20:30:00；补齐函数头元信息。
        最近修改时间：2026-12-17 改指 knowledge-flow，目录不可读时由 skip 改为失败。
        """
        content = _read_skill("knowledge-flow")
        self.assertTrue(content, "knowledge-flow 的 SKILL.md 不可读取，凭据契约无 owner 可验")
        # 凭据路由三要素：索引定位顺序、备份口径、过程性输出禁回显
        self.assertIn("60-Secrets/_SECRETS_INDEX.md", content, "knowledge-flow 缺少凭据索引定位顺序")
        self.assertIn("没有就备份", content, "knowledge-flow 缺少「没有就备份」备份口径")
        self.assertIn("有变化就更新", content, "knowledge-flow 缺少「有变化就更新」备份口径")
        self.assertIn("禁止回显", content, "knowledge-flow 缺少过程性输出禁止回显口径")

    def test_06_agents_md_declares_missing_skill_install_from_repo(self):
        """验证受管规则文件声明缺失 skill 从本仓库安装的规则。

        判据：AGENTS.md 必须存在「缺失 skill 从本仓库安装」受管章节，
        且同时包含仓库地址、项目本地 skills 目录、默认自动执行与安装命令四项。

        最近修改时间：2026-12-12 20:30:00；新增缺失 skill 安装规则契约用例。
        """
        agents_path = os.path.join(SKILLS_DIR, "AGENTS.md")
        if not os.path.isfile(agents_path):
            agents_path = os.path.join(os.path.dirname(SKILLS_DIR), "AGENTS.md")
        if not os.path.isfile(agents_path):
            self.skipTest("AGENTS.md 不可读取")
        with open(agents_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("## 缺失 skill 从本仓库安装（强制）", content)
        self.assertIn("https://github.com/luode0320/luode-skills", content)
        self.assertIn("skills/", content)
        self.assertIn("默认自动执行", content)
        self.assertIn("install-skill-from-github.py", content)

if __name__ == "__main__":
    unittest.main()
