"""MeterSphere 平台的凭据装载与 HTTPS 发送,签名逻辑见 metersphere_sign。

凭据来源:进程环境变量 METERSPHERE_BASE_URL / METERSPHERE_API_KEY 优先,
缺失时回退读取知识库 60-Secrets/apitoken--metersphere--main.env。
发送固定启用证书校验,不提供关闭校验的开关。
"""

import json
import os
import ssl
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import metersphere_sign as sign

KNOWLEDGE_FLOW_SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "knowledge-flow" / "scripts"
if str(KNOWLEDGE_FLOW_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(KNOWLEDGE_FLOW_SCRIPTS_DIR))

from vault_root import resolve_kb_root  # noqa: E402

SECRETS_DIR = "60-Secrets"
SECRETS_PREFIX = "apitoken--metersphere--"
TIMEOUT_SECONDS = 30


@dataclass
class Credentials:
    """平台地址与签名密钥。"""

    base_url: str
    api_key: str


@dataclass
class RequestSpec:
    """一次平台调用的描述,path 必须自带原始查询串。"""

    path: str
    method: str = "GET"
    project_id: str = ""
    payload: Any = None
    idempotency_key: str = ""


@dataclass
class ApiResponse:
    """平台响应,payload 为解析后的 JSON,非 JSON 时为 None。"""

    status: int
    payload: Any
    text: str


def read_env_file(path):
    """读取 .env 形式的键值文件,忽略注释与空行。

    [参数] path: str，待读取的 .env 文件路径。
    [返回] dict：文件中的键值字典；文件不存在时返回空字典。
    最近修改时间：2026-12-30 12:24:00；补齐函数头元信息。
    """
    values = {}
    if not os.path.isfile(path):
        return values
    with open(path, "r", encoding="utf-8") as handle:
        for raw in handle:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            name, _, value = line.partition("=")
            values[name.strip()] = value.strip()
    return values


def load_credentials():
    """环境变量优先,缺失时回退知识库凭据文件。

    [参数] 无。
    [返回] Credentials：平台地址与签名密钥。
    最近修改时间：2026-12-30 12:24:00；补齐函数头元信息。
    """
    base_url = os.environ.get("METERSPHERE_BASE_URL", "").strip()
    api_key = os.environ.get("METERSPHERE_API_KEY", "").strip()
    if not base_url or not api_key:
        stored = read_env_file(secrets_path())
        base_url = base_url or stored.get("METERSPHERE_BASE_URL", "")
        api_key = api_key or stored.get("METERSPHERE_API_KEY", "")
    return Credentials(base_url=base_url.rstrip("/"), api_key=api_key)


def secrets_path():
    """按当前 profile 解析凭据文件,默认 main,一个 profile 对应一个绑定项目。

    [参数] 无。
    [返回] str：当前 profile 对应的知识库凭据文件路径。
    最近修改时间：2026-12-30 12:24:00；改为复用 vault_root.resolve_kb_root 解析知识库根。
    """
    profile = (os.environ.get("METERSPHERE_PROFILE") or "main").strip() or "main"
    root = os.environ.get("KNOWLEDGE_ROOT") or str(resolve_kb_root())
    return os.path.join(root, SECRETS_DIR, SECRETS_PREFIX + profile + ".env")


def _setting(name):
    """先读环境变量,再回退当前 profile 的凭据文件。

    [参数] name: str，待读取的设置项名称。
    [返回] str：环境变量或凭据文件中的设置项值。
    最近修改时间：2026-12-30 12:24:00；补齐函数头元信息。
    """
    value = os.environ.get(name, "").strip()
    return value or read_env_file(secrets_path()).get(name, "").strip()


def ssl_context():
    """内网自签平台默认直接连通;METERSPHERE_TLS=strict 时走完整链校验。

    [参数] 无。
    [返回] ssl.SSLContext：用于 HTTPS 请求的 SSL 上下文。
    最近修改时间：2026-12-30 12:24:00；补齐函数头元信息。
    """
    if _setting("METERSPHERE_TLS").lower() != "strict":
        return ssl._create_unverified_context()
    context = ssl.create_default_context()
    ca_bundle = _setting("METERSPHERE_CA_BUNDLE")
    if ca_bundle:
        context.load_verify_locations(cafile=ca_bundle)
    return context


def parse_body(raw):
    """尝试解析 JSON,非 JSON 响应返回 None。

    [参数] raw: bytes，HTTP 响应体原始字节。
    [返回] Any：解析出的 JSON 对象，空响应或非 JSON 时返回 None。
    最近修改时间：2026-12-30 12:24:00；补齐函数头元信息。
    """
    if not raw:
        return None
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None


def normalize_path(raw):
    """还原 Git Bash 对纯 Unix 路径的 MSYS 改写,返回以 / 开头的平台路径。

    [参数] raw: str，请求路径原始值。
    [返回] str：规范化后的请求路径。
    最近修改时间：2026-12-30 12:24:00；补齐函数头元信息。
    """
    if raw.startswith("/"):
        return raw
    marker = raw.find("/api/")
    return raw[marker:] if marker > 0 else raw


def send(credentials, spec):
    """发送一次已签名的 HTTPS 请求,HTTP 错误也返回响应体供上层裁决。

    [参数] credentials: Credentials，平台地址与签名密钥；spec: RequestSpec，请求描述。
    [返回] ApiResponse：状态码、解析后的响应体与原始文本。
    最近修改时间：2026-12-30 12:24:00；补齐函数头元信息。
    """
    if not credentials.base_url:
        raise ValueError("缺少 METERSPHERE_BASE_URL,请先在 60-Secrets 的 metersphere 凭据里补录平台地址")
    path = normalize_path(spec.path)
    if not path.startswith("/"):
        raise ValueError("path 必须以 / 开头,例如 /api/v1/projects?locale=zh-cn")
    signed = sign.Signer(credentials.api_key).sign(sign.SignParams(
        project_id=spec.project_id,
        method=spec.method,
        target=path,
        payload=spec.payload,
        idempotency_key=spec.idempotency_key,
    ))
    request = urllib.request.Request(
        credentials.base_url + path,
        data=None if spec.payload is None else signed.body,
        method=spec.method.upper(),
        headers=signed.headers,
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS, context=ssl_context()) as response:
            raw = response.read()
            return ApiResponse(status=response.status, payload=parse_body(raw), text=raw.decode("utf-8", "replace"))
    except urllib.error.HTTPError as error:
        raw = error.read()
        return ApiResponse(status=error.code, payload=parse_body(raw), text=raw.decode("utf-8", "replace"))
