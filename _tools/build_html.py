#!/usr/bin/env python3
"""Build index.html from the master practice-plans Markdown file.

Usage: python3 _tools/build_html.py "<path to Practice Plans - All Weeks.md>" index.html
Needs the `markdown` package (pip install markdown).
"""
import re
import sys

import markdown

src, dst = sys.argv[1], sys.argv[2]
md_text = open(src, encoding="utf-8").read()
# Python-Markdown needs a blank line before a list that follows a paragraph line
md_text = re.sub(r"(?m)^((?![-*] |\d+\. |\s).+)\n(?=(?:[-*] |\d+\. ))", r"\1\n\n", md_text)

body = markdown.Markdown(extensions=["toc", "sane_lists"]).convert(md_text)
# External links open in a new tab
body = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', body)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Practice Plans</title>
<style>
:root {{
  --bg: #fbfaf7; --fg: #1f1d1a; --muted: #6b665e; --rule: #e4e0d8;
  --accent: #8a4b1c; --card: #ffffff; --refl: #f4f0e8;
}}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg: #17161a; --fg: #e8e6e1; --muted: #a29d94; --rule: #2e2c31;
          --accent: #e0a46e; --card: #1e1d22; --refl: #24222a; }}
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{ margin: 0; background: var(--bg); color: var(--fg);
  font: 16px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
main {{ max-width: 46rem; margin: 0 auto; padding: 1.5rem 1rem 4rem; }}
h1 {{ font-size: 1.9rem; margin: .5rem 0; }}
h2 {{ font-size: 1.1rem; margin: 1rem 0 2rem; color: var(--muted); letter-spacing: .08em; }}
h3 {{ font-size: 1.35rem; margin: 0 0 .5rem; color: var(--accent); }}
h4 {{ font-size: 1.05rem; margin: 1.6rem 0 .4rem; text-transform: uppercase;
  letter-spacing: .04em; color: var(--muted); }}
hr {{ border: 0; border-top: 1px solid var(--rule); margin: 3rem 0; }}
a {{ color: var(--accent); }}
ol, ul {{ padding-left: 1.4rem; }}
li {{ margin: .2rem 0; }}
code {{ font-size: .9em; background: var(--refl); padding: .05rem .3rem; border-radius: 4px; }}
del {{ color: var(--muted); }}
.refl {{ background: var(--refl); border-radius: 8px; padding: .2rem 1rem .6rem; margin-top: 1.6rem; }}
.refl h4 {{ margin-top: 1rem; border: 0; padding: 0; }}
</style>
</head>
<body>
<main>
{body}
</main>
</body>
</html>
"""

# Wrap each Reflections block (h4 through the next <hr> or end) in a panel
page = re.sub(r'(<h4 id="reflections[^"]*">.*?)(?=<hr />|</main>)',
              r'<section class="refl">\1</section>\n', page, flags=re.S)
open(dst, "w", encoding="utf-8").write(page)
print("weeks:", len(re.findall(r'<h3 id="week-of', page)),
      "| reflections panels:", page.count('class="refl"'),
      "| devonthink links:", page.count("x-devonthink"))
