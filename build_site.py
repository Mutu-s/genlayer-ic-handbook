#!/usr/bin/env python3
"""Render the handbook chapters into one self-contained static site at
site/index.html. Standard library only — a small, deliberate Markdown subset
(headings, fenced code, inline code/bold/links, lists, tables, blockquotes,
rules, paragraphs) that covers what the chapters use. No network, no deps.

    python3 build_site.py
"""
import html
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(HERE, "chapters")
OUT = os.path.join(HERE, "site")

CHAPTERS = [
    "01-mental-model.md", "02-first-contract.md", "03-nondeterminism.md",
    "04-security.md", "05-testing.md", "06-deploying.md", "07-gotchas.md",
]


def inline(s: str) -> str:
    """Inline markdown on an already-escaped string."""
    s = html.escape(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    # links [text](url) — strip .md anchors so in-page links resolve
    def link(m):
        text, url = m.group(1), m.group(2)
        url = re.sub(r"^\d\d-[\w-]+\.md", lambda mm: "#" + mm.group(0)[:-3], url)
        url = re.sub(r"^chapters/(\d\d-[\w-]+)\.md", r"#\1", url)
        return f'<a href="{url}">{text}</a>'
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, s)
    return s


def render(md: str) -> str:
    lines = md.split("\n")
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        # fenced code
        if ln.startswith("```"):
            buf, i = [], i + 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            out.append("<pre><code>" + html.escape("\n".join(buf)) + "</code></pre>")
            continue
        # heading
        m = re.match(r"(#{1,4})\s+(.*)", ln)
        if m:
            lvl = len(m.group(1)); out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>"); i += 1; continue
        # hr
        if ln.strip() in ("---", "***", "___"):
            out.append("<hr>"); i += 1; continue
        # table
        if "|" in ln and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]+$", lines[i + 1]):
            head = [c.strip() for c in ln.strip().strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            t = ["<table><thead><tr>"] + [f"<th>{inline(c)}</th>" for c in head] + ["</tr></thead><tbody>"]
            for r in rows:
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table>")
            out.append("".join(t)); continue
        # blockquote
        if ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i][1:].strip()); i += 1
            out.append("<blockquote>" + inline(" ".join(buf)) + "</blockquote>"); continue
        # lists
        if re.match(r"^\s*[-*]\s+", ln):
            buf = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                buf.append(re.sub(r"^\s*[-*]\s+", "", lines[i])); i += 1
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in buf) + "</ul>"); continue
        if re.match(r"^\s*\d+\.\s+", ln):
            buf = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                buf.append(re.sub(r"^\s*\d+\.\s+", "", lines[i])); i += 1
            out.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in buf) + "</ol>"); continue
        # blank
        if not ln.strip():
            i += 1; continue
        # paragraph (gather until blank)
        buf = [ln]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,4}\s|```|>|\s*[-*]\s|\s*\d+\.\s)", lines[i]) and "|" not in lines[i]:
            buf.append(lines[i]); i += 1
        out.append("<p>" + inline(" ".join(buf)) + "</p>")
    return "\n".join(out)


CSS = """
:root { color-scheme: light dark; --fg:#1a1a1a; --bg:#fff; --muted:#666; --line:#e2e2e2; --code:#f5f5f5; --accent:#3b5bdb; }
@media (prefers-color-scheme: dark){ :root{ --fg:#e8e8e8; --bg:#16181c; --muted:#9aa0a6; --line:#2a2d33; --code:#22252b; --accent:#7f9bff; } }
*{box-sizing:border-box} body{margin:0;font:16px/1.65 -apple-system,Segoe UI,Roboto,sans-serif;color:var(--fg);background:var(--bg)}
.wrap{display:grid;grid-template-columns:260px 1fr;max-width:1100px;margin:0 auto;gap:2rem}
nav{position:sticky;top:0;align-self:start;height:100vh;overflow:auto;padding:1.5rem 1rem;border-right:1px solid var(--line)}
nav h2{font-size:.8rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}
nav a{display:block;color:var(--fg);text-decoration:none;padding:.3rem 0;font-size:.92rem}
nav a:hover{color:var(--accent)}
main{padding:2rem 1.5rem 6rem;min-width:0}
h1{font-size:1.9rem;line-height:1.2;margin-top:2.5rem} h2{font-size:1.35rem;margin-top:2.2rem;border-top:1px solid var(--line);padding-top:1.5rem} h3{font-size:1.08rem;margin-top:1.6rem}
section:first-child h1{margin-top:0}
code{background:var(--code);padding:.12em .35em;border-radius:4px;font:14px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace}
pre{background:var(--code);padding:1rem;border-radius:8px;overflow:auto;border:1px solid var(--line)} pre code{background:none;padding:0}
table{border-collapse:collapse;width:100%;margin:1rem 0;font-size:.92rem} th,td{border:1px solid var(--line);padding:.45rem .6rem;text-align:left} th{background:var(--code)}
blockquote{margin:1.2rem 0;padding:.6rem 1rem;border-left:3px solid var(--accent);background:var(--code);border-radius:0 6px 6px 0}
a{color:var(--accent)} hr{border:none;border-top:1px solid var(--line);margin:2rem 0}
.sub{color:var(--muted)}
@media(max-width:800px){.wrap{grid-template-columns:1fr}nav{position:static;height:auto;border-right:none;border-bottom:1px solid var(--line)}}
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    toc, body = [], []
    for fn in CHAPTERS:
        anchor = fn[:-3]
        md = open(os.path.join(CH, fn), encoding="utf-8").read()
        title = re.search(r"#\s+(.*)", md).group(1)
        toc.append(f'<a href="#{anchor}">{html.escape(title)}</a>')
        body.append(f'<section id="{anchor}">{render(md)}</section>')
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>The GenLayer Intelligent Contracts Handbook</title><style>{CSS}</style></head>
<body><div class="wrap">
<nav><h2>Handbook</h2>{''.join(toc)}<p class="sub" style="margin-top:1.5rem;font-size:.8rem">Security-first guide to writing Intelligent Contracts.</p></nav>
<main>{''.join(body)}</main></div></body></html>"""
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    print("wrote", os.path.join(OUT, "index.html"), f"({len(page)} bytes, {len(CHAPTERS)} chapters)")


if __name__ == "__main__":
    main()
