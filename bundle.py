"""Build a standalone DoseTrace.html from the local web snapshot."""

import base64
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"


def encoded(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def digest(source: str) -> str:
    return "'sha256-" + encoded(hashlib.sha256(source.encode()).digest()) + "'"


def replace_once(page: str, pattern: str, replacement: str) -> str:
    result, count = re.subn(pattern, lambda _: replacement, page, flags=re.IGNORECASE)
    if count != 1:
        raise ValueError(f"Expected one match for {pattern}, found {count}")
    return result


def stylesheet() -> str:
    css = "\n".join(
        (WEB / file).read_text(encoding="utf-8")
        for file in ("style.css", "network.css")
    )
    types = {
        ".ttf": "font/ttf",
        ".woff": "font/woff",
        ".woff2": "font/woff2",
        ".svg": "image/svg+xml",
    }

    def embed(match: re.Match) -> str:
        name = match[1].strip().strip("\"'")
        if name.startswith("data:"):
            return match[0]
        path = (WEB / name).resolve()
        if not path.is_relative_to(WEB) or path.suffix not in types:
            raise ValueError(f"Unsupported stylesheet asset: {name}")
        return f'url("data:{types[path.suffix]};base64,{encoded(path.read_bytes())}")'

    css = re.sub(r"url\(([^)]+)\)", embed, css, flags=re.IGNORECASE)
    if re.search(r"</style|@import", css, re.IGNORECASE):
        raise ValueError("Stylesheet must be self-contained and safe to inline")
    return css


def build() -> None:
    page = (WEB / "index.html").read_text(encoding="utf-8")
    css = stylesheet()
    page = replace_once(
        page, r'<link\b(?=[^>]*\bhref="style\.css")[^>]*>', f"<style>{css}</style>"
    )

    page = replace_once(page, r'<link rel="stylesheet" href="network.css" />', "")
    page = replace_once(
        page,
        'src="pharmacy.webp"',
        'src="data:image/webp;base64,'
        + encoded((WEB / "pharmacy.webp").read_bytes())
        + '"',
    )
    blocks = ["<!--" + (ROOT / "LICENSE").read_text(encoding="utf-8") + "-->"]
    for name in ("evidence", "catalog"):
        raw = (WEB / f"{name}.json").read_bytes()
        data = raw.decode("utf-8")
        json.loads(data)
        # HTML parses closing tags even in inert JSON. Preserve values on JSON.parse.
        data = data.replace("<", r"\u003c")
        blocks.append(
            f'<script type="application/json" id="offline-{name}">{data}</script>'
        )
        if name == "evidence":
            page = replace_once(
                page,
                r'href="evidence\.json"',
                f'download="evidence.json" href="data:application/json;base64,{encoded(raw)}"',
            )

    for license_file in sorted((WEB / "fonts").glob("*-OFL.txt")):
        license_text = license_file.read_text(encoding="utf-8").replace("--", "—")
        blocks.append(f"<!--{license_text}-->")
    scripts = []
    for name in ("dashboard.js", "search.js", "network.js"):
        tag = rf'<script\b(?=[^>]*\bdefer\b)(?=[^>]*\bsrc="{re.escape(name)}")[^>]*>\s*</script>'
        page = replace_once(page, tag, "")
        source = (WEB / name).read_text(encoding="utf-8")
        source = re.sub(
            r"</script", lambda m: r"<\/" + m[0][2:], source, flags=re.IGNORECASE
        )
        source = source.replace("<!--", r"\x3c!--")
        scripts.append(digest(source))
        blocks.append(f"<script>{source}</script>")

    policy = (
        "default-src 'none'; base-uri 'none'; form-action 'none'; connect-src 'none'; "
        "object-src 'none'; worker-src 'none'; img-src data:; font-src data:; "
        f"style-src {digest(css)}; script-src {' '.join(scripts)}"
    )
    page = re.sub(
        r'<meta\b(?=[^>]*http-equiv="Content-Security-Policy")[^>]*>',
        "",
        page,
        flags=re.IGNORECASE,
    )
    page = replace_once(
        page,
        r"<head>",
        '<head>\n    <meta http-equiv="x-dns-prefetch-control" content="off">'
        f'\n    <meta http-equiv="Content-Security-Policy" content="{policy}">',
    )
    page = re.sub(r"(?m)^ +$", "", page)
    page = replace_once(page, r"</body>", "\n".join(blocks) + "\n  </body>")
    (ROOT / "DoseTrace.html").write_bytes(page.encode("utf-8"))


if __name__ == "__main__":
    build()
