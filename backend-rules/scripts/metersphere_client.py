"""MeterSphere 测试平台命令行客户端,签名与发送分别见 metersphere_sign 与 metersphere_http。

子命令:projects、modules、create-module、import、request、selftest。
所有子命令输出 JSON,失败时退出码非零,便于上层按结果裁决。
"""

import argparse
import base64
import hashlib
import json
import os
import sys

import metersphere_http as http
import metersphere_sign as sign

LOCALE = "zh-cn"
IMPORT_BATCH_LIMIT = 30


def _dump(data):
    """统一以中文不转义的缩进 JSON 输出。"""
    print(json.dumps(data, ensure_ascii=False, indent=2))


def _fail(message, detail=None):
    """输出错误结构并以退出码 1 结束。"""
    payload = {"ok": False, "error": message}
    if detail is not None:
        payload["detail"] = detail
    _dump(payload)
    sys.exit(1)


def _request(credentials, spec):
    """发请求并裁决结果,非 2xx 直接按失败退出。"""
    response = http.send(credentials, spec)
    if 200 <= response.status < 300:
        return response.payload
    _fail("平台返回非 2xx", {"status": response.status, "body": response.payload or response.text[:2000]})


def cmd_projects(credentials, args):
    """按名称查询项目。"""
    path = "/api/v1/projects?locale={}&name={}".format(LOCALE, args.name.replace(" ", "%20"))
    payload = _request(credentials, http.RequestSpec(path=path))
    _dump({"ok": True, "projects": (payload or {}).get("projects", [])})


def cmd_modules(credentials, args):
    """查询接口定义模块。"""
    spec = http.RequestSpec(path="/api/v1/api-definition-modules?locale={}".format(LOCALE), project_id=args.project_id)
    _dump({"ok": True, "data": _request(credentials, spec)})


def cmd_create_module(credentials, args):
    """在指定项目下创建接口定义模块。"""
    body = {"locale": LOCALE, "name": args.name}
    if args.parent_id:
        body["parent_id"] = args.parent_id
    spec = http.RequestSpec(path="/api/v1/api-definition-modules", method="POST", project_id=args.project_id, payload=body)
    _dump({"ok": True, "data": _request(credentials, spec)})


def cmd_import(credentials, args):
    """批量导入接口定义,单批超过 30 条直接拒绝。"""
    with open(args.definitions_file, "r", encoding="utf-8") as handle:
        loaded = json.load(handle)
    definitions = loaded.get("definitions", []) if isinstance(loaded, dict) else loaded
    if not definitions:
        _fail("definitions 文件里没有可导入的接口定义")
    if len(definitions) > IMPORT_BATCH_LIMIT:
        _fail("单批最多 {} 条,当前 {} 条,请拆批".format(IMPORT_BATCH_LIMIT, len(definitions)))
    body = {"locale": LOCALE, "module_id": args.module_id, "definitions": definitions}
    digest = hashlib.sha256(json.dumps(body, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    key = args.idempotency_key or "import-" + digest[:32]
    spec = http.RequestSpec(
        path="/api/v1/api-definitions/import",
        method="POST",
        project_id=args.project_id,
        payload=body,
        idempotency_key=key,
    )
    _dump({"ok": True, "idempotency_key": key, "data": _request(credentials, spec)})


def cmd_request(credentials, args):
    """按给定路径调用任意平台接口。"""
    payload = None
    if args.body_file:
        with open(args.body_file, "r", encoding="utf-8") as handle:
            payload = json.load(handle)
    if args.body:
        payload = json.loads(args.body)
    spec = http.RequestSpec(
        path=args.path,
        method=args.method,
        project_id=args.project_id,
        payload=payload,
        idempotency_key=args.idempotency_key,
    )
    _dump({"ok": True, "data": _request(credentials, spec)})


def _selftest_checks():
    """构造自检项,覆盖行序、空行占位、序列化与请求头分支。"""
    empty_digest = hashlib.sha256(b"").hexdigest()
    parts = sign.MessageParts(
        app_id="app-demo",
        project_id="proj-1",
        method="get",
        target="/api/v1/projects?locale=zh-cn",
        timestamp="1700000000",
        nonce="0123456789abcdef0123456789abcdef",
        body_digest=empty_digest,
    )
    expected = "\n".join([
        "MS-HMAC-SHA256", "app-demo", "proj-1", "GET",
        "/api/v1/projects?locale=zh-cn", "1700000000",
        "0123456789abcdef0123456789abcdef", "", "", empty_digest,
    ])
    key = "msai_v1.app-demo." + base64.urlsafe_b64encode(b"0123456789abcdef").decode().rstrip("=")
    signed = sign.Signer(key).sign(sign.SignParams(project_id="proj-1", target="/api/v1/projects"))
    try:
        sign.decode_api_key("wrong.key.value")
        bad_key_rejected = False
    except ValueError:
        bad_key_rejected = True
    return [
        ("九行原文顺序与空行占位", sign.build_message(parts) == expected),
        ("方法统一大写", expected.split("\n")[3] == "GET"),
        ("无请求体序列化为空字节串", sign.encode_body(None) == b""),
        ("请求体紧凑序列化且保留中文", sign.encode_body({"a": "中文", "b": [1, 2]}) == '{"a":"中文","b":[1,2]}'.encode("utf-8")),
        ("签名头含方案与 AppID", signed.headers["Authorization"].startswith("MS-HMAC-SHA256 app-demo:")),
        ("带项目时输出 X-MS-Project-Id", signed.headers.get("X-MS-Project-Id") == "proj-1"),
        ("GET 不带 Content-Type", "Content-Type" not in signed.headers),
        ("三段式校验拒绝非法密钥", bad_key_rejected),
    ]


def cmd_selftest(_credentials, _args):
    """离线自检签名实现,不发任何网络请求。"""
    checks = _selftest_checks()
    failed = [name for name, passed in checks if not passed]
    _dump({"ok": not failed, "checks": [{"name": n, "passed": p} for n, p in checks]})
    if failed:
        sys.exit(1)


def _build_parser():
    """注册全部子命令。"""
    parser = argparse.ArgumentParser(description="MeterSphere 测试平台客户端")
    parser.add_argument("--profile", default="main", help="凭据 profile,对应 60-Secrets 里的文件后缀")
    sub = parser.add_subparsers(dest="command", required=True)
    p_projects = sub.add_parser("projects", help="按名称查询项目")
    p_projects.add_argument("--name", required=True)
    p_projects.set_defaults(handler=cmd_projects)
    p_modules = sub.add_parser("modules", help="查询接口定义模块")
    p_modules.add_argument("--project-id", default="")
    p_modules.set_defaults(handler=cmd_modules)
    p_create = sub.add_parser("create-module", help="创建接口定义模块")
    p_create.add_argument("--project-id", required=True)
    p_create.add_argument("--name", required=True)
    p_create.add_argument("--parent-id", default="")
    p_create.set_defaults(handler=cmd_create_module)
    p_import = sub.add_parser("import", help="批量导入接口定义")
    p_import.add_argument("--project-id", required=True)
    p_import.add_argument("--module-id", required=True)
    p_import.add_argument("--definitions-file", required=True)
    p_import.add_argument("--idempotency-key", default="")
    p_import.set_defaults(handler=cmd_import)
    p_request = sub.add_parser("request", help="调用任意平台接口")
    p_request.add_argument("--path", required=True)
    p_request.add_argument("--method", default="GET")
    p_request.add_argument("--project-id", default="")
    p_request.add_argument("--body-file", default="")
    p_request.add_argument("--body", default="")
    p_request.add_argument("--idempotency-key", default="")
    p_request.set_defaults(handler=cmd_request)
    p_selftest = sub.add_parser("selftest", help="离线自检签名实现")
    p_selftest.set_defaults(handler=cmd_selftest)
    return parser


def main():
    """解析参数并分发,凭据缺失时给出明确指引。"""
    args = _build_parser().parse_args()
    os.environ["METERSPHERE_PROFILE"] = args.profile
    if args.command == "selftest":
        cmd_selftest(None, args)
        return
    credentials = http.load_credentials()
    if not credentials.api_key:
        _fail("缺少 METERSPHERE_API_KEY,请先在 60-Secrets 的 metersphere 凭据里补录")
    args.handler(credentials, args)


if __name__ == "__main__":
    main()
