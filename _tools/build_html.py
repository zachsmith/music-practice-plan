#!/usr/bin/env python3
"""Build index.html from the master practice-plans Markdown file.

Usage: python3 _tools/build_html.py "<path to Practice Plans - All Weeks.md>" index.html
Needs the `markdown` package (pip install markdown).
"""
import base64
import json
import os
import re
import sys

import markdown

src, dst = sys.argv[1], sys.argv[2]
md_text = open(src, encoding="utf-8").read()
# Python-Markdown needs a blank line before a list that follows a paragraph line
md_text = re.sub(r"(?m)^((?![-*] |\d+\. |\s).+)\n(?=(?:[-*] |\d+\. ))", r"\1\n\n", md_text)

md_text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", md_text)  # GFM strikethrough
body = markdown.Markdown(extensions=["toc", "sane_lists"]).convert(md_text)
# Give each day heading a date id (d-YYYY-MM-DD) and collect dates for the calendar
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
dates = {}
year = week_month = None
def permalink(anchor):
    return f'<a class="anchor" href="#{anchor}" aria-label="Link to this section">#</a>'
def tag_heading(m):
    global year, week_month
    level, hid, text = m.group(1), m.group(2), m.group(3)
    if level == "2" and re.fullmatch(r"\d{4}", text.strip()):
        year = int(text.strip())
        return f'<h2 id="{year}">{text}{permalink(str(year))}</h2>'
    elif level == "3":
        w = re.match(r"Week of (\w{3}) (\d{1,2})", text)
        if w and year:
            week_month = MONTHS.index(w.group(1)) + 1
            iso = f"{year}-{week_month:02d}-{int(w.group(2)):02d}"
            dates.setdefault(iso, "w-" + iso)
            return f'<h3 id="w-{iso}">{text}{permalink("w-" + iso)}</h3>'
    elif level == "4" and year:
        d = re.match(r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\w{3}) (\d{1,2})\b", text)
        if d and d.group(1) in MONTHS:
            mo = MONTHS.index(d.group(1)) + 1
            y = year + 1 if week_month and mo < week_month else year
            iso = f"{y}-{mo:02d}-{int(d.group(2)):02d}"
            dates[iso] = "d-" + iso
            return f'<h4 id="d-{iso}">{text}{permalink("d-" + iso)}</h4>'
    return m.group(0)
body = re.sub(r'<h([234]) id="([^"]*)">(.*?)</h\1>', tag_heading, body)
cal = '<nav class="cal" id="cal" aria-label="Calendar"></nav>'
body = body.replace("<h2", cal + "\n<h2", 1)

# External links open in a new tab
body = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', body)

_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_fav = base64.b64encode(open(os.path.join(_root, "favicon.svg"), "rb").read()).decode()
# The SVG icon is embedded so the page shows it wherever the HTML is opened;
# favicon.ico and apple-touch-icon.png are served from the repo root.
icons = (f'<link rel="icon" href="favicon.ico" sizes="32x32">\n'
         f'<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{_fav}">\n'
         '<link rel="apple-touch-icon" href="apple-touch-icon.png">')

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Practice Plans</title>
{icons}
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
h2, h3, h4 {{ scroll-margin-top: 1rem; }}
.anchor {{ margin-left: .4rem; color: var(--muted); text-decoration: none; font-weight: 400;
  opacity: .45; cursor: pointer; }}
.anchor:hover, .anchor:focus {{ opacity: 1; color: var(--accent); }}
.toast {{ position: fixed; left: 50%; bottom: 1.5rem; transform: translateX(-50%); background: var(--fg);
  color: var(--bg); padding: .45rem .9rem; border-radius: 6px; font-size: .85rem; opacity: 0;
  transition: opacity .2s; pointer-events: none; }}
.toast.show {{ opacity: .92; }}
.cal {{ width: 15.5rem; margin: 1.2rem 0 .5rem; padding: .6rem .7rem; border: 1px solid var(--rule);
  border-radius: 8px; font-size: .85rem; background: var(--card); min-height: 16.1rem; }}
.cal-head {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: .4rem; }}
.cal-head span {{ font-weight: 600; }}
.cal button {{ background: none; border: 0; color: var(--muted); cursor: pointer; font: inherit;
  padding: .1rem .35rem; border-radius: 4px; }}
.cal button:hover {{ color: var(--accent); background: var(--refl); }}
.cal-grid {{ display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px; text-align: center; }}
.cal-grid .dow {{ color: var(--muted); font-size: .72rem; padding-bottom: .15rem; }}
.cal-grid span, .cal-grid a {{ display: block; padding: .2rem 0; border-radius: 4px; }}
.cal-grid span.day {{ color: var(--muted); opacity: .5; }}
.cal-grid a {{ color: var(--fg); text-decoration: none; font-weight: 600; background: var(--refl); }}
.cal-grid a:hover {{ color: var(--accent); outline: 1px solid var(--accent); }}
.cal-grid .today {{ box-shadow: inset 0 0 0 1px var(--accent); }}
</style>
</head>
<body>
<main>
{body}
</main>
<script>
(() => {{
  const DATES = {json.dumps(dates, sort_keys=True)};
  const MONTHS = ["January","February","March","April","May","June","July",
                  "August","September","October","November","December"];
  const el = document.getElementById("cal");
  if (!el) return;
  const now = new Date();
  let y = now.getFullYear(), m = now.getMonth();
  const pad = n => String(n).padStart(2, "0");
  const todayIso = `${{now.getFullYear()}}-${{pad(now.getMonth() + 1)}}-${{pad(now.getDate())}}`;
  function render() {{
    const first = new Date(y, m, 1);
    const lead = (first.getDay() + 6) % 7;            // Monday-first
    const days = new Date(y, m + 1, 0).getDate();
    let h = `<div class="cal-head">
      <button data-d="-12" title="Previous year">&laquo;</button>
      <button data-d="-1" title="Previous month">&lsaquo;</button>
      <span>${{MONTHS[m]}} ${{y}}</span>
      <button data-d="1" title="Next month">&rsaquo;</button>
      <button data-d="12" title="Next year">&raquo;</button></div><div class="cal-grid">`;
    for (const d of ["M","T","W","T","F","S","S"]) h += `<span class="dow">${{d}}</span>`;
    for (let i = 0; i < lead; i++) h += "<span></span>";
    for (let d = 1; d <= days; d++) {{
      const iso = `${{y}}-${{pad(m + 1)}}-${{pad(d)}}`;
      const cls = iso === todayIso ? " today" : "";
      h += DATES[iso] ? `<a href="#${{DATES[iso]}}" class="${{cls.trim()}}">${{d}}</a>`
                      : `<span class="day${{cls}}">${{d}}</span>`;
    }}
    for (let i = lead + days; i < 42; i++) h += "<span>&nbsp;</span>";  // always 6 rows: fixed height
    el.innerHTML = h + "</div>";
  }}
  el.addEventListener("click", e => {{
    const b = e.target.closest("button");
    if (!b) return;
    const t = new Date(y, m + Number(b.dataset.d), 1);
    y = t.getFullYear(); m = t.getMonth(); render();
  }});
  render();
}})();
</script>
<script>
// "#" permalinks: copy the full URL and update the address bar instead of only jumping
(() => {{
  const toast = document.createElement("div");
  toast.className = "toast"; toast.setAttribute("role", "status");
  document.body.appendChild(toast);
  let timer;
  const show = msg => {{
    toast.textContent = msg; toast.classList.add("show");
    clearTimeout(timer); timer = setTimeout(() => toast.classList.remove("show"), 1600);
  }};
  document.addEventListener("click", async e => {{
    const a = e.target.closest("a.anchor");
    if (!a) return;
    e.preventDefault();
    const url = location.origin + location.pathname + a.getAttribute("href");
    history.replaceState(null, "", a.getAttribute("href"));
    a.parentElement.scrollIntoView({{ behavior: "smooth" }});
    try {{ await navigator.clipboard.writeText(url); show("Link copied"); }}
    catch {{ show("Link: " + url); }}
  }});
  // Re-jump to a #target once layout is final (Firefox may scroll before scripts run)
  const jump = () => {{
    const id = decodeURIComponent(location.hash.slice(1));
    const t = id && document.getElementById(id);
    if (t) t.scrollIntoView({{ behavior: "instant", block: "start" }});
  }};
  if (location.hash) {{
    if (document.readyState === "complete") jump(); else window.addEventListener("load", jump);
  }}
}})();
</script>
</body>
</html>
"""

# Wrap each Reflections block (h4 through the next <hr> or end) in a panel
page = re.sub(r'(<h4 id="reflections[^"]*">.*?)(?=<hr />|</main>)',
              r'<section class="refl">\1</section>\n', page, flags=re.S)
open(dst, "w", encoding="utf-8").write(page)
print("weeks:", len(re.findall(r'<h3 id="w-', page)),
      "| reflections panels:", page.count('class="refl"'),
      "| devonthink links:", page.count("x-devonthink"),
      "| calendar dates:", len(dates))
