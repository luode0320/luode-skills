#!/usr/bin/env python3
"""把人工核对过的 JSON 候选写回 SKILL.md。"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from skill_frontmatter import read_description, read_front, replace_description


def main() -> int:
    """只写 JSON 中列出的目录，不改其他文件。"""
    parser = argparse.ArgumentParser(description="应用 description 候选")
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--proposals", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    rows = json.loads(args.proposals.read_text(encoding="utf-8"))
    before = after = 0
    for row in rows:
        path = args.root / row["directory"] / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        front = read_front(text)
        if front is None:
            continue
        fm, body = front
        parsed = read_description(fm)
        if parsed is None:
            continue
        proposed = row["proposed"]
        if len(proposed) > 180 or "样例" not in proposed or "边界" not in proposed:
            continue
        before += len(parsed[0])
        after += len(proposed)
        if args.apply:
            new_front = replace_description(fm, proposed, parsed[1])
            path.write_text("---" + new_front + "\n---" + body, encoding="utf-8", newline="\n")
    mode = "APPLY" if args.apply else "DRY-RUN"
    print(f"DESC APPLY mode={mode} count={len(rows)} before={before} after={after}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())