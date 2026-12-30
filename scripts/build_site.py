"""Builds this site's pages from content/*.html fragments and content/site.json (2026 design, shared with
apps.scsoftwarehq.com: assets/sc.css is the shared design system, assets/site.css holds this site's own look).

    python scripts/build_site.py

Edit the fragments or site.json, then run this again. Never hand-edit the generated pages.
"""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "content", "site.json"), encoding="utf-8"))
E = html.escape
FAMILY = [("home", "https://scsoftwarehq.com/", "SC Software"), ("apps", "https://apps.scsoftwarehq.com/", "Apps"),
          ("games", "https://games.scsoftwarehq.com/", "Games"), ("jira", "https://suite.scsoftwarehq.com/", "Jira apps"), ("novaterra", "https://novaterra.scsoftwarehq.com/", "Novaterra")]
FIELD = open(os.path.join(ROOT, "content", "field.html"), encoding="utf-8").read().strip()
FAMILY_CSS = open(os.path.join(ROOT, "content", "family.css"), encoding="utf-8").read().strip()

# Copied from apps.scsoftwarehq.com (sc-utility-suite-dist, scripts/sc_shell.py OS_DETECT): the one device detector
# for all SC sites. Tags <html data-os="android|ios|mac|windows|linux"> before paint; sc.css shows the tester
# callout from it. Keep the copies the same.
OS_DETECT = """<script>(function(){var n=navigator,u=n.userAgent||"",p=((n.userAgentData&&n.userAgentData.platform)||"").toLowerCase(),o="";
if(/android/.test(p)||/Android/i.test(u))o="android";
else if(/iPhone|iPad|iPod/i.test(u)||(/Macintosh/.test(u)&&n.maxTouchPoints>1))o="ios";
else if(/mac/.test(p)||/Macintosh|Mac OS X/.test(u))o="mac";
else if(/windows/.test(p)||/Windows/.test(u))o="windows";
else if(/linux|chrome os|chromeos/.test(p)||/Linux|X11|CrOS/.test(u))o="linux";
if(o)document.documentElement.setAttribute("data-os",o);})();</script>"""


# Browser security settings. GitHub Pages cannot send HTTP headers, so these go in as meta tags on every page.
# The policy lists every outside address the pages load from: the other SC sites (icons, and the design files the
# Quibbo page takes from this site), Cloudflare Web Analytics, and YouTube for the click-to-play videos in sc.js.
# If a page starts loading from somewhere new, add that address here or the browser will block it.
CSP = "; ".join([
    "default-src 'self'",
    "script-src 'self' 'unsafe-inline' https://scsoftwarehq.com https://static.cloudflareinsights.com",
    "style-src 'self' 'unsafe-inline' https://scsoftwarehq.com",
    "img-src 'self' data: https://scsoftwarehq.com https://apps.scsoftwarehq.com https://games.scsoftwarehq.com https://suite.scsoftwarehq.com",
    "connect-src 'self' https://cloudflareinsights.com https://static.cloudflareinsights.com",
    "frame-src https://www.youtube-nocookie.com",
    "font-src 'self' data:",
    "media-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
])
SECURITY_META = (f'<meta name="referrer" content="strict-origin-when-cross-origin">\n'
                 f'<meta http-equiv="Content-Security-Policy" content="{CSP}">')


def family_bar():
    links = []
    for key, url, label in FAMILY:
        cur = ' aria-current="page"' if key == CFG["family"] else ""
        if key == "home":
            links.append(f'<a href="{url}" class="sc-family__home"{cur}><span class="sc-family__dot" aria-hidden="true"></span>{label}</a>')
        else:
            links.append(f'<a href="{url}"{cur}>{label}</a>')
    return f'<style id="sc-family-css">{FAMILY_CSS}</style>\n<nav class="sc-family" aria-label="SC Software sites"><div class="sc-family__in">{"".join(links)}</div></nav>'


def page(p):
    if p["kind"] == "redirect":
        to = E(p["to"])
        return (f'<!DOCTYPE html>\n<html lang="en-GB">\n<head>\n<meta charset="utf-8">\n<meta name="referrer" content="strict-origin-when-cross-origin">\n<meta http-equiv="Content-Security-Policy" content="default-src 'none'; base-uri 'none'; form-action 'none'">\n<title>{E(p["title"])}</title>\n'
                f'<meta name="robots" content="noindex">\n<link rel="canonical" href="{to}">\n'
                f'<meta http-equiv="refresh" content="0; url={to}">\n</head>\n<body><p><a href="{to}">{to}</a></p></body>\n</html>\n')
    b = p.get("base", "")
    body = open(os.path.join(ROOT, "content", p["content"]), encoding="utf-8").read() if p.get("content") else ""
    body = body.replace("{base}", b)
    if p["kind"] == "doc":
        toc = '<nav class="doc-toc" aria-label="On this page"></nav>' if p.get("toc") else ""
        layout = "doc-layout" if toc else "doc-single"
        body = (f'<section class="page-hero"><div class="wrap"><p class="eyebrow">{E(p["eyebrow"])}</p><h1>{p["h1"]}</h1>'
                f'<p class="lead">{p["lead"]}</p></div></section>\n'
                f'<section class="section doc-section"><div class="wrap {layout}">{toc}<div class="doc">{body}</div></div></section>')
    elif p["kind"] == "404":
        ctas = "".join('<a class="btn%s" href="%s">%s</a>' % (" btn--primary" if i == 0 else "", E(u), E(t)) for i, (t, u) in enumerate(CFG["not_found_links"]))
        body = ('<section class="page-hero page-hero--404"><div class="wrap"><p class="eyebrow">404</p><h1>Page not found</h1>'
                '<p class="lead">That page has moved or never existed. Try one of these instead.</p>'
                '<div class="hero-ctas">' + ctas + '</div></div></section>')
    def link(t, u):
        u = u.replace("{base}", b)
        ext = ' target="_blank" rel="noopener"' if u.startswith("http") else ""
        return '<a href="%s"%s>%s</a>' % (E(u), ext, E(t))
    nav = "".join(link(t, u) for t, u in CFG["nav"])
    foot = "".join('<div><h4>%s</h4><ul>%s</ul></div>' % (E(col["title"]), "".join("<li>%s</li>" % link(t, u) for t, u in col["links"])) for col in CFG["footer"])
    small = " <small>%s</small>" % E(CFG["name_small"]) if CFG.get("name_small") else ""
    home = b or "./"
    extra_head = "\n".join(CFG.get("head_extra", [])) if p.get("home") else ""
    # A page built for its own site (quibbo.scsoftwarehq.com) has its own address and icon; the design files stay here.
    url = p.get("url", CFG["url"] + p["path"])
    icons = (f'<link rel="icon" href="{b}{CFG["favicon_svg"]}" type="image/svg+xml">\n'
             f'<link rel="icon" href="{b}{CFG["favicon_png"]}" sizes="32x32" type="image/png">\n'
             f'<link rel="apple-touch-icon" href="{b}apple-touch-icon.png">') if "icon" not in p else (
             f'<link rel="icon" href="{p["icon"]}favicon-32.png" sizes="32x32" type="image/png">\n'
             f'<link rel="icon" href="{p["icon"]}favicon.ico" sizes="any">\n'
             f'<link rel="apple-touch-icon" href="{p["icon"]}apple-touch-icon.png">')
    field_attr = f' data-field="{E(p["field"])}"' if p.get("field") else ""
    return f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
{SECURITY_META}
{OS_DETECT}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(p["title"])}</title>
<meta name="description" content="{E(p["desc"])}">
<meta name="robots" content="{p.get("robots", "index, follow")}">
<meta name="theme-color" content="#07090f" media="(prefers-color-scheme: dark)">
<meta name="theme-color" content="#f6f8fc" media="(prefers-color-scheme: light)">
<link rel="canonical" href="{url}">
{icons}
<meta property="og:type" content="website">
<meta property="og:title" content="{E(p["title"])}">
<meta property="og:description" content="{E(p["desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{p.get("og_image", CFG["og_image"])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{b}assets/sc.css?v={CFG["v"]}">
<link rel="stylesheet" href="{b}assets/site.css?v={CFG["v"]}">
{extra_head}
<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "d86223512b7c4da28629d92f74abe2d7"}}'></script>
</head>
<body class="{CFG["body_class"]} {p.get("body_class", "")}"{field_attr}>
{family_bar()}
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="wrap">
    <a class="logo" href="{home}"><img src="{b}{CFG["logo"]}" alt="" width="32" height="32">{E(CFG["name"])}{small}</a>
    <nav class="nav" aria-label="Main">{nav}</nav>
    <details class="menu"><summary>Menu <span aria-hidden="true">&#9776;</span></summary><nav class="menu-panel" aria-label="Main">{nav}</nav></details>
  </div>
</header>
<main id="main">
{body}
</main>
{FIELD}
<footer class="site-foot">
  <div class="wrap">
    <div class="foot-grid">
      <div><a class="logo" href="{home}"><img src="{b}{CFG["logo"]}" alt="" width="32" height="32">{E(CFG["name"])}</a><p>{E(CFG["foot_text"])}</p></div>
      {foot}
    </div>
    <p class="legal-line">{CFG["legal"]}</p>
  </div>
</footer>
<script src="{b}assets/sc.js?v={CFG["v"]}"></script>
</body>
</html>
'''


for p in CFG["pages"]:
    out = os.path.join(ROOT, p.get("site_root", ""), p["out"])
    os.makedirs(os.path.dirname(out) or ROOT, exist_ok=True)
    open(out, "w", encoding="utf-8", newline="\n").write(page(p))
    print("built", p["out"])
