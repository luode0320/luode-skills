"""流式识别审核内容的编码和首行。"""

from __future__ import annotations

import codecs
import hashlib


class ContentInspector:
    """累计内容摘要、UTF-8 状态和可选首行。"""

    def __init__(self, need_first: bool) -> None:
        """初始化内容检查状态。

        [参数] need_first 表示是否需要首行。
        [返回] 无。
        最近修改时间：2026-12-01，支持大文件流式检查。
        """
        self.digest = hashlib.sha256()
        self.decoder = codecs.getincrementaldecoder("utf-8-sig")(errors="strict")
        self.text = True
        self.need_first = need_first
        self.first = bytearray()
        self.first_done = False
        self.first_truncated = False

    def feed(self, chunk: bytes) -> None:
        """处理一个文件内容分片。

        [参数] chunk 为原始文件字节。
        [返回] 无。
        最近修改时间：2026-12-01，同时检测 NUL 与 UTF-8 错误。
        """
        self.digest.update(chunk)
        if self.text:
            try:
                if b"\0" in chunk:
                    self.text = False
                else:
                    self.decoder.decode(chunk)
            except UnicodeDecodeError:
                self.text = False
        # 1. 首行只保留语言选择所需的有限前缀。
        if self.need_first and not self.first_done:
            prefix, separator, _ = chunk.partition(b"\n")
            room = 65536 - len(self.first)
            self.first.extend(prefix[:room])
            if len(prefix) > room:
                self.first_truncated = True
                self.first_done = True
            elif separator:
                self.first_done = True

    def finish(self) -> dict:
        """完成编码检查并返回内容事实。

        [参数] 无。
        [返回] 内容摘要、文本状态及可选首行。
        最近修改时间：2026-12-01，识别末尾不完整的 UTF-8 字节。
        """
        if self.text:
            try:
                self.decoder.decode(b"", final=True)
            except UnicodeDecodeError:
                self.text = False
        result = {"digest": self.digest.hexdigest(), "text": self.text}
        if self.need_first:
            result.update(first=self.first.hex(), first_truncated=self.first_truncated)
        return result
