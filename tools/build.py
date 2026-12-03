"""Build index.html from PRD.md. Run from the repo root: uv run --with markdown python3 tools/build.py"""
import re, html, markdown
src = open('PRD.md', encoding='utf-8').read()
title = re.search(r'^# (.+)$', src, re.M).group(1).replace('PRD: ', '')
body = re.sub(r'^# .+\n', '', src, count=1, flags=re.M)
body = re.sub(r'^  - ', '    - ', body, flags=re.M)
parts = re.split(r'^## (\d+)\. (.+)$', body, flags=re.M)
pre, secs = parts[0], [(parts[i], parts[i+1], parts[i+2]) for i in range(1, len(parts), 3)]
md = lambda t: markdown.markdown(t, extensions=['tables'])
def slug(n, t): return n + '-' + re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')
def post(h):
    h = re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" /></p>', lambda m: f'<figure><figcaption>{m.group(1)}</figcaption><img src="{m.group(2)}" alt="{m.group(1)}" loading="lazy"></figure>', h)
    h = h.replace('<table>', '<div class="tbl-wrap"><table>').replace('</table>', '</table></div>')
    h = re.sub(r'<h3>(.+?)</h3>', r'<h3 class="sub-h">\1</h3>', h)
    return h
toc = '\n'.join(f'<a class="toc-l2" href="#{slug(n,t)}"><span class="toc-num">{n}</span>{html.escape(t)}</a>' for n, t, _ in secs)
out = [open('tools/head.html', encoding='utf-8').read(),
       '<body>\n<div class="progress-rail"></div>\n<div class="shell">\n  <nav class="sidebar">\n    <p class="sidebar-title">Contents</p>\n', toc, '\n  </nav>\n  <main class="main">\n',
       f'<header class="doc-header"><p class="eyebrow">Product Requirements Document</p><h1>PRD – {html.escape(title)}</h1></header>\n', post(md(pre))]
for n, t, c in secs:
    out.append(f'<section id="{slug(n,t)}" class="sec"><div class="sec-head"><span class="sec-num">{n}</span><h2>{html.escape(t)}</h2></div>\n{post(md(c))}\n</section>\n')
out.append(open('tools/tail.html', encoding='utf-8').read())
open('index.html', 'w', encoding='utf-8').write(''.join(out))
