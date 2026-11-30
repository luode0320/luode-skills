#!/usr/bin/env python3
"""把部署 workflow 里的 ssh 脚本抽成可打桩执行的文件。

用法：
    python extract-workflow-scripts.py .github/workflows/deploy.yml deploy ./stub

做的事：
  1. 读 workflow，取 jobs.<job>.env 当渲染表；
  2. 每个带 `with.script` 的步骤输出成一个 `step<N>.sh`；
  3. `if: always()` 的步骤额外输出 `<...>-success.sh` 与 `<...>-failure.sh` 两份（`${{ job.status }}` 两种取值）；
  4. 路径类变量（APP_DIR / REMOTE_BASE_DIR / DATA_DIR …）一律渲染成 `${STUB_APP_DIR}`，
     字面量赋值（`APP_DIR="/usr/local/src/app"`）也一样改指临时目录，
     这样同一个脚本能在临时目录里反复跑，不碰任何真实服务器路径；
  5. `${{ vars.X || '默认' }}` 取默认值，可用同名环境变量覆盖；`${{ secrets.* }}` 用占位符；
  6. 渲染后仍有 `${{` 残留就报错退出——漏替换会让桩测在错误的前提下全绿。

打印出「步骤名 → 文件名」映射，喂给同目录的 stub-test.sh。
"""
import argparse
import os
import re
import sys

import yaml

PATH_KEYS = ("APP_DIR", "REMOTE_BASE_DIR", "DATA_DIR", "LOG_DIR", "UPLOAD_DIR", "ARCHIVE_DIR")

# `${{ vars.X || '2g' }}` 是仓库变量：桩测没有仓库变量，默认值就是上线默认值；
# 想测非默认取值就用同名环境变量覆盖（例如 KEEP_LEGACY_BACKUPS=1）。
VARS_WITH_DEFAULT = re.compile(r"\$\{\{\s*vars\.([A-Za-z0-9_]+)\s*\|\|\s*'([^']*)'\s*\}\}")

EXPR = re.compile(
    r"\$\{\{\s*(?:"
    r"env\.(?P<key>[A-Za-z0-9_]+)"
    r"|vars\.(?P<vname>[A-Za-z0-9_]+)"
    r"|job\.status"
    r"|github\.(?P<github>repository_id|run_id|run_attempt)"
    r"|secrets\.(?P<secret>[A-Za-z0-9_]+)"
    r")\s*\}\}"
)

# 远端目录写成字面量时（APP_DIR="/usr/local/src/app"）也必须改指临时目录：
# 不改的话桩测会真的在 /usr/local 下建目录、删文件，测的是本机而不是脚本。
LITERAL_PATH = re.compile(r'^(?P<indent>[ \t]*)(?P<key>APP_DIR|REMOTE_BASE_DIR|DATA_DIR)="(?P<val>/[^"]*)"', re.M)

# `X="${REMOTE_BASE_DIR}/${PROJECT_SLUG}"` / `X="${STUB_APP_DIR}/${PROJECT_SLUG}"`：根目录 + slug 拼接
JOINED_DIR = re.compile(r'(APP_DIR|DATA_DIR|LOG_DIR)="\$\{(?:REMOTE_BASE_DIR|STUB_APP_DIR)\}/\$\{PROJECT_SLUG\}"')


def render(text, env, status):
    """渲染远端脚本中的表达式和本地测试路径。

    [参数] text: 脚本文本；env: 作业变量；status: 作业状态。
    [返回] str：渲染后的脚本。
    最近修改时间：2026-11-30 13:51:46；支持渲染运行唯一标识。
    """
    defaults = dict(VARS_WITH_DEFAULT.findall(text))
    text = VARS_WITH_DEFAULT.sub(lambda m: "${{ vars.%s }}" % m.group(1), text)

    def sub(match):
        """将单个工作流表达式转换为测试值。

        [参数] match: 正则匹配结果。
        [返回] str：表达式对应的测试值。
        最近修改时间：2026-11-30 13:51:46；校验并渲染运行标识。
        """
        if match.group("key"):
            key = match.group("key")
            if key in PATH_KEYS:
                return "${STUB_APP_DIR}"
            value = env.get(key)
            if value is None:
                raise SystemExit(f"${{{{ env.{key} }}}} 在 job env 里不存在")
            return str(value)
        if match.group("vname"):
            name = match.group("vname")
            if name in os.environ:
                return os.environ[name]
            if name in defaults:
                return defaults[name]
            raise SystemExit(f"${{{{ vars.{name} }}}} 没有默认值，请用环境变量 {name}=... 给一个")
        if match.group("secret"):
            # 凭据不参与逻辑，占位即可；真实值不进桩测
            return "STUB_SECRET"
        if match.group("github"):
            name = match.group("github").upper()
            value = os.environ.get(f"STUB_GITHUB_{name}", "1")
            if not value.isascii() or not value.isdigit():
                raise SystemExit(f"STUB_GITHUB_{name} 必须是数字")
            return value
        return status

    out = EXPR.sub(sub, text)
    out = LITERAL_PATH.sub(lambda m: '%s%s="${STUB_APP_DIR}"' % (m.group("indent"), m.group("key")), out)
    # 模板常用 `REMOTE_BASE_DIR/$PROJECT_SLUG` 拼出 APP_DIR：两个路径变量都渲染成 ${STUB_APP_DIR}
    # 之后就成了嵌套的第二层目录，桩测在 STUB_APP_DIR 里铺的夹具一个也对不上（表现为「包都在、
    # 脚本却报缺包」或「删了 0 个却 exit 0」）。把「根 + slug」的拼接塌缩成单层。
    slug = str(env.get("PROJECT_SLUG") or "")
    if slug:
        out = out.replace('"${STUB_APP_DIR}/' + slug + '"', '"${STUB_APP_DIR}"')
        out = out.replace('"${STUB_APP_DIR}/${PROJECT_SLUG}"', '"${STUB_APP_DIR}"')
    # `APP_DIR="${REMOTE_BASE_DIR}/${PROJECT_SLUG}"` 走的是 shell 变量拼接，表达式替换碰不到它；
    # 不塌缩的话脚本里的 APP_DIR 会比桩测铺夹具的目录多一层 slug，表现就是「包都在，脚本却报缺包」。
    out = JOINED_DIR.sub(lambda m: '%s="${STUB_APP_DIR}"' % m.group(1), out)
    if "${{" in out:
        bad = out[out.index("${{"):][:80]
        raise SystemExit("还有未替换的表达式：" + bad)
    return out


def main():
    """从工作流提取各远端脚本供本地测试。

    [参数] 无：参数来自命令行。
    [返回] 无：提取失败时以非零状态退出。
    最近修改时间：2026-11-30 13:41:04；补充提取入口说明。
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("workflow")
    ap.add_argument("job")
    ap.add_argument("outdir")
    args = ap.parse_args()

    with open(args.workflow, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)

    job = (data.get("jobs") or {})[args.job]
    env = {k: v for k, v in (job.get("env") or {}).items()}
    steps = job.get("steps") or []

    os.makedirs(args.outdir, exist_ok=True)
    written = []
    index = 0
    for step in steps:
        with_ = step.get("with") or {}
        if "script" not in with_:
            index += 1
            continue
        name = step.get("name") or f"step{index + 1}"
        is_always = str(step.get("if", "")).replace(" ", "") == "always()"
        base = os.path.join(args.outdir, f"step{index + 1}")
        if is_always:
            for status in ("success", "failure"):
                path = f"{base}-{status}.sh"
                with open(path, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(render(with_["script"], env, status))
                written.append((name, path))
        else:
            path = f"{base}.sh"
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(render(with_["script"], env, "success"))
            written.append((name, path))
        index += 1

    for name, path in written:
        print(f"{name}\t{path}")
    if not written:
        sys.exit("没有找到任何 with.script 步骤")


if __name__ == "__main__":
    main()
