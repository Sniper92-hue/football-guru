"""python make_site.py <bot_username> [channel_username] [site_url]
Writes the public landing page for GitHub Pages into ./docs : index.html (+ sitemap.xml, robots.txt, .nojekyll). Example:
    python make_site.py FootballGuruBot FootballGuruTips https://yourname.github.io/GuruFootball
Then on GitHub: Settings -> Pages -> Deploy from branch -> main /docs. Submit the site_url in Google Search Console (see SEO.md)."""
import html
import pathlib
import sys

TITLE = "Football Guru - Free Football Predictions & Daily 10-Game Betslip on Telegram"
DESC = "Football Guru is a free Telegram bot with daily football predictions: a 10-game betslip from form, head-to-head and goals models, checked before kick-off, with open results."
FAQ = [("What is Football Guru?", "A Telegram bot that analyses the day's football matches and posts a daily betslip of 10 selections, plus a second slip of the safest goals markets, with every result posted afterwards - wins and losses."),
       ("Is it free?", "Yes. Open the bot in Telegram and tap Start."),
       ("How are the predictions made?", "Each match is rated with a goals model (expected goals, form, home/away strength), then checked against the head-to-head history and the latest team news. Picks that fail the checks are replaced, not posted."),
       ("Which markets does it cover?", "Match result, double chance, draw no bet, over/under goals lines, team goals, both teams to score and Asian handicaps - every market is treated equally and the best-supported one is chosen per game."),
       ("Does it guarantee wins?", "No. Nobody can. Football is uncertain, results are published openly so you can judge the record yourself. 18+ only; bet responsibly."),
       ("Which leagues?", "Leagues across Europe, Africa, the Americas and Asia - every match of the day is read, not only the big ones.")]


def build(bot, channel=None, site=""):
    e = html.escape
    link = f"https://t.me/{bot}"
    faq_html = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)
    import json
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "SoftwareApplication", "name": "Football Guru", "applicationCategory": "SportsApplication", "operatingSystem": "Telegram", "description": DESC,
         "url": link, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]}
    chan = f'<p><a href="https://t.me/{e(channel)}">Follow the daily slips and results on the Telegram channel</a></p>' if channel else ""
    canon = f'<link rel="canonical" href="{e(site)}/">' if site else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(TITLE)}</title><meta name="description" content="{e(DESC)}">{canon}
<link rel="icon" type="image/png" sizes="192x192" href="favicon.png"><link rel="icon" href="favicon.ico" sizes="any"><link rel="apple-touch-icon" href="favicon.png"><meta property="og:image" content="{e(site)}/favicon.png"><meta name="application-name" content="Football Guru"><meta property="og:site_name" content="Football Guru">
<meta name="keywords" content="football predictions bot, telegram football tips, daily betslip, football betting tips telegram, over 0.5 goals tips, double chance tips, football prediction bot free">
<meta property="og:title" content="{e(TITLE)}"><meta property="og:description" content="{e(DESC)}"><meta property="og:type" content="website"><meta property="og:url" content="{e(site or link)}">
<script type="application/ld+json">{json.dumps(ld)}</script>
<style>body{{font:16px/1.6 system-ui,sans-serif;max-width:720px;margin:0 auto;padding:24px 16px;color:#1b1b1b}}a.btn{{display:inline-block;background:#229ed9;color:#fff;padding:14px 26px;border-radius:10px;text-decoration:none;font-weight:600}}details{{border-top:1px solid #ddd;padding:10px 0}}small{{color:#666}}</style></head>
<body><header><h1>Football Guru - free football predictions on Telegram</h1>
<p>A Telegram bot that reads <b>every match of the day</b>, rates each one with a goals model, checks form, head-to-head and team news, and posts a <b>daily 10-game betslip</b> - then publishes the results, wins and losses.</p>
<p><a class="btn" href="{e(link)}">Open the bot in Telegram</a></p>{chan}</header>
<main><h2>What you get</h2><ul><li>A daily 10-selection football betslip, checked again before kick-off</li><li>A second slip built from the safest goals markets</li>
<li>Many markets: match result, double chance, draw no bet, over/under goals, team goals, both teams to score, Asian handicap</li><li>Open record: every result posted, nothing deleted</li></ul>
<h2>How the predictions are made</h2><p>Each match gets expected-goals ratings from recent form and home/away strength. The pick must then pass a check against the teams' head-to-head history and the latest team news. A selection that does not pass is replaced - never posted on a hunch.</p>
<h2>Questions</h2>{faq_html}
<p><small>18+ only. Football predictions are not guarantees and betting carries risk - never stake money you cannot afford to lose. If gambling stops being fun, seek help from your local support service.</small></p></main></body></html>
"""


def icon(path="docs/favicon.png", ico="docs/favicon.ico", logo="icon.png"):
    """The little picture Google shows beside the result: your own icon.png if you put one next to this file (square, 192x192 or bigger), else a plain green 'FG' badge."""
    from PIL import Image, ImageDraw, ImageFont
    if pathlib.Path(logo).exists():
        im = Image.open(logo).convert("RGBA").resize((192, 192), Image.LANCZOS)
    else:
        im = Image.new("RGBA", (192, 192), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dr.ellipse((0, 0, 191, 191), fill=(18, 128, 60, 255))
        try:
            f = ImageFont.truetype("DejaVuSans-Bold.ttf", 96)
        except Exception:
            f = ImageFont.load_default()
        dr.text((96, 96), "FG", font=f, fill="white", anchor="mm")
    im.save(path)
    im.save(ico, sizes=[(48, 48), (96, 96), (192, 192)])


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    bot, channel, site = argv[1].lstrip("@"), (argv[2].lstrip("@") if len(argv) > 2 else None), (argv[3].rstrip("/") if len(argv) > 3 else "")
    d = pathlib.Path("docs")
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(build(bot, channel, site), encoding="utf-8")
    (d / ".nojekyll").write_text("")
    try:
        icon()
    except Exception as ex:
        print("icon not made:", ex)
    (d / "robots.txt").write_text("User-agent: *\nAllow: /\n" + (f"Sitemap: {site}/sitemap.xml\n" if site else ""))
    if site:
        (d / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{site}/</loc></url></urlset>\n')
    print("written to ./docs:", ", ".join(sorted(p.name for p in d.iterdir())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
