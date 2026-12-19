"""Deterministic, offline compilation of role-separated messages."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

CATALOG = Path(__file__).with_name("cards.json")
NEGATION = re.compile(r"(?:不要|不用|无需|不加|不含|不需要|别|排除|去掉|禁止|没有|不使用|取消|不做|不带|不要用|\bno|\bwithout|\bexclude|\bnot)\s*(?:使用|添加|创建|生成|渲染|包含|带|用|做|加|任何|the\b|a\b|an\b)?\s*$", re.I)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def mentions(text: str, term: str) -> list[bool]:
    pattern = re.escape(term)
    if term.isascii():
        pattern = rf"(?<![a-z0-9_]){pattern}(?![a-z0-9_])"
    return [not NEGATION.search(text[:m.start()]) for m in re.finditer(pattern, text, re.I)]


def compose(user: str, exclude: tuple[str, ...] = (), mode: str = "auto") -> dict:
    if not user.strip() or mode not in {"auto", "base", "raw"}:
        raise ValueError("输入不能为空，模式为 auto、base 或 raw")
    data = CATALOG.read_bytes()
    catalog = json.loads(data)
    cards = catalog["cards"]
    ids = [c["id"] for c in cards]
    if len(set(ids)) != len(ids) or ids[0] != "lab" or set(exclude) - set(ids[1:]):
        raise ValueError("检查规则 ID、重复项或无效排除项")
    trace, blocks = [], []
    for card in cards:
        key = card["id"]
        hits = {term: flags for term in card["terms"] if (flags := mentions(user, term))}
        if mode == "raw" or (mode == "base" and key != "lab"):
            reason = "mode"
        elif key in exclude:
            reason = "excluded"
        elif key == "lab":
            reason = "base"
        elif any(any(flags) for flags in hits.values()):
            reason = "match"
        elif hits:
            reason = "negated"
        else:
            continue
        if reason in {"match", "base"}:
            blocks.append(card["text"])
        trace.append(dict(id=key, source=card["source"], reason=reason, terms=list(hits)))
    messages = []
    if blocks:
        messages.append({"role": "system", "content": "\n\n".join(blocks)})
    messages.append({"role": "user", "content": user})
    return {"messages": messages, "audit": {
        "version": catalog["version"], "catalog_sha256": digest(data),
        "compiler_sha256": digest(Path(__file__).read_bytes()),
        "user_sha256": digest(user.encode()), "system_sha256": digest("\n\n".join(blocks).encode()),
        "mode": mode, "exclude": list(exclude), "trace": trace, "model_call": "NOT_RUN"}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="?", help="缺省从标准输入读取 UTF-8 原文")
    parser.add_argument("--mode", choices=("auto", "base", "raw"), default="auto")
    parser.add_argument("--exclude", action="append", default=[])
    parser.add_argument("--save", type=Path, help="仅写入新目录，保存两条消息与独立审计记录")
    args = parser.parse_args()
    text = args.text if args.text is not None else sys.stdin.buffer.read().decode("utf-8")
    try:
        output = compose(text, tuple(args.exclude), args.mode)
        if args.save:
            args.save.mkdir(parents=True, exist_ok=False)
            for name, payload in output.items():
                (args.save / f"{name}.json").write_text(
                    json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (ValueError, FileExistsError) as exc:
        parser.error(str(exc))
    print(json.dumps(output["messages"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
