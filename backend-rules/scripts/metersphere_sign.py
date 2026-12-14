"""MeterSphere AI 签名密钥的签名核心,仅使用标准库。

签名原文按 scheme、app_id、project_id、method、target、timestamp、nonce、
idempotency_key、protocol、body_sha256 的固定顺序拼接九行,空行也要占位,
再用 HMAC-SHA256 取十六进制签名。
"""

import base64
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass
from typing import Any

SCHEME = "MS-HMAC-SHA256"
KEY_PREFIX = "msai_v1"


@dataclass
class SignParams:
    """一次签名的输入,缺省值对应平台的空行占位。"""

    project_id: str = ""
    method: str = "GET"
    target: str = ""
    payload: Any = None
    idempotency_key: str = ""
    protocol: str = ""


@dataclass
class MessageParts:
    """九行原文的组成,单独建模便于自检逐行对拍。"""

    app_id: str
    project_id: str
    method: str
    target: str
    timestamp: str
    nonce: str
    body_digest: str
    idempotency_key: str = ""
    protocol: str = ""


@dataclass
class SignedRequest:
    """签名结果,headers 可直接用于发送。"""

    headers: dict
    body: bytes


def decode_api_key(api_key):
    """拆出三段式密钥里的 AppID 与 Base64URL 签名密钥。"""
    parts = api_key.split(".")
    if len(parts) != 3 or parts[0] != KEY_PREFIX:
        raise ValueError("METERSPHERE_API_KEY 必须是 msai_v1.<AppID>.<SigningKey> 三段式")
    padded = parts[2] + "=" * (-len(parts[2]) % 4)
    return parts[1], base64.urlsafe_b64decode(padded)


def encode_body(payload):
    """按平台口径紧凑序列化请求体,无请求体时返回空字节串。"""
    if payload is None:
        return b""
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def build_message(parts):
    """按固定九行顺序拼签名原文,缺省项保留空行。"""
    return "\n".join([
        SCHEME, parts.app_id, parts.project_id, parts.method.upper(),
        parts.target, parts.timestamp, parts.nonce, parts.idempotency_key,
        parts.protocol, parts.body_digest,
    ])


class Signer:
    """持有 AppID 与签名密钥,为每次请求生成独立签名。"""

    def __init__(self, api_key):
        self.app_id, self.key = decode_api_key(api_key)

    def sign(self, params):
        """返回可发送的请求头与请求体字节串。"""
        body = encode_body(params.payload)
        timestamp = str(int(time.time()))
        nonce = secrets.token_hex(16)
        parts = MessageParts(
            app_id=self.app_id,
            project_id=params.project_id or "",
            method=params.method,
            target=params.target,
            timestamp=timestamp,
            nonce=nonce,
            body_digest=hashlib.sha256(body).hexdigest(),
            idempotency_key=params.idempotency_key,
            protocol=params.protocol,
        )
        signature = hmac.new(self.key, build_message(parts).encode("utf-8"), hashlib.sha256).hexdigest()
        return SignedRequest(headers=self._headers(params, timestamp, nonce, signature), body=body)

    def _headers(self, params, timestamp, nonce, signature):
        """按平台要求组装认证头,缺省项不出现在请求头里。"""
        headers = {
            "Authorization": "{} {}:{}".format(SCHEME, self.app_id, signature),
            "X-MS-Timestamp": timestamp,
            "X-MS-Nonce": nonce,
        }
        if params.project_id:
            headers["X-MS-Project-Id"] = params.project_id
        if params.payload is not None:
            headers["Content-Type"] = "application/json"
        if params.idempotency_key:
            headers["Idempotency-Key"] = params.idempotency_key
        if params.protocol:
            headers["MCP-Protocol-Version"] = params.protocol
        return headers
