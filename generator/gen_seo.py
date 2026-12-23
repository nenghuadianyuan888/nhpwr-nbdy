# -*- coding: utf-8 -*-
"""生成 SEO/AI/GEO 索引：robots.txt、sitemap.xml(hreflang)、llms.txt、feed.xml、
IndexNow key 文件，并向详情页注入 Product/Article JSON-LD。"""
import os, re, json, glob, html, datetime, hashlib
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, "site")
HOST = "https://nbdy.nhpwr.com"
KEY = "490b80cffdc52e3f7adfef6e15676a6c"
TODAY = datetime.date.today().isoformat()
CN_CO = {
    "name": "济南能华机电设备有限公司",
    "addr": "济南市高新区联合财富广场1号楼1506",
    "tel": "0531-68684888",
    "mobile": "18766446695",
    "whatsapp": "+8618766446695",
    "email": "18766446695@163.com",
}

data = json.load(open(os.path.join(ROOT, "data", "content.json"), encoding="utf-8"))
PRODUCTS = {p["id"]: p for p in data["products"]}
NEWS = {n["id"]: n for n in data["news"]}
# 合并每日发文归档文章（feed / llms.txt / Article JSON-LD 一并收录）
_arch = os.path.join(ROOT, "data", "articles.json")
if os.path.isfile(_arch):
    for _a in json.load(open(_arch, encoding="utf-8")):
        NEWS.setdefault(str(_a["id"]), _a)


def rel(path):
    return os.path.relpath(path, SITE).replace(os.sep, "/")


def url_of(rpath):
    if rpath.startswith("en/"):
        return HOST + "/en/" + rpath[3:]
    return HOST + "/" + rpath


# 收集所有 HTML
zh_files = [rel(f) for f in glob.glob(os.path.join(SITE, "**", "*.html"), recursive=True)
            if not rel(f).startswith("en/")]
en_files = [rel(f) for f in glob.glob(os.path.join(SITE, "en", "**", "*.html"), recursive=True)]

# 1) robots.txt
robots = f"""User-agent: *
Allow: /

# AI / GEO 爬虫友好
User-agent: GPTBot
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Bingbot
Allow: /
User-agent: Bytespider
Allow: /
User-agent: Sogou web spider
Allow: /
User-agent: 360Spider
Allow: /

Sitemap: {HOST}/sitemap.xml
"""
open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8").write(robots)

# 2) sitemap.xml（含 hreflang 中英对）
en_set = {f[3:] for f in en_files}
url_entries = []
for f in sorted(zh_files):
    loc = url_of(f)
    alt = f"en/{f}" if f"en/{f}" in en_set else None
    link = ""
    if alt:
        link += f"\n      <xhtml:link rel=\"alternate\" hreflang=\"zh-CN\" href=\"{loc}\"/>"
        link += f"\n      <xhtml:link rel=\"alternate\" hreflang=\"en\" href=\"{url_of(alt)}\"/>"
    url_entries.append(
        f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{TODAY}</lastmod>\n"
        f"    <changefreq>weekly</changefreq>{link}\n  </url>")
for f in sorted(en_files):
    loc = url_of(f)
    url_entries.append(
        f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{TODAY}</lastmod>\n"
        f"    <changefreq>weekly</changefreq>\n  </url>")

sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
           + "\n".join(url_entries) + "\n</urlset>\n")
open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8").write(sitemap)

# 3) llms.txt（AI 可读索引）
def clean(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t or "")).strip()

cat_cn = {"comm": "通信系统电源", "inv": "逆变电源", "ups": "电力专用UPS", "conv": "DC/DC直流变换电源", "rect": "高频开关电源模块"}
lines = [
    "# 济南能华机电设备有限公司（Nenghua Power）",
    "",
    f"> 电力专用逆变电源、通信系统电源、高频开关电源模块、DC/DC 变换电源、铁路机车逆变与电力专用 UPS 成套供应商。",
    f"> 地址：{CN_CO['addr']}；电话：{CN_CO['tel']}；手机/微信：{CN_CO['mobile']}；WhatsApp：{CN_CO['whatsapp']}；邮箱：{CN_CO['email']}",
    "",
    "## 站点导航",
    f"- [首页]({HOST}/)",
    f"- [产品中心]({HOST}/products.html)",
    f"- [新闻资讯]({HOST}/news.html)",
    f"- [关于我们]({HOST}/about.html)",
    f"- [联系我们]({HOST}/contact.html)",
    f"- [English site]({HOST}/en/)",
    "",
    "## 产品目录",
]
for c, label in cat_cn.items():
    plist = [p for p in PRODUCTS.values() if p["cat"] == c]
    lines.append(f"### {label}（{len(plist)}）")
    for p in plist[:30]:
        desc = clean(p["summary"])[:80]
        lines.append(f"- [{clean(p['title'])}]({HOST}/productshow-{p['id']}.html)：{desc}")
    lines.append("")
lines += ["## 资讯动态（最新 30）", ""]
for n in sorted(NEWS.values(), key=lambda x: x.get("date", ""), reverse=True)[:30]:
    lines.append(f"- [{clean(n['title'])}]({HOST}/newshow-{n['id']}.html)：{clean(n['summary'])[:80]}")
open(os.path.join(SITE, "llms.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")

# 4) RSS feed.xml（最新资讯）
rss_items = []
for n in sorted(NEWS.values(), key=lambda x: x.get("date", ""), reverse=True)[:50]:
    loc = f"{HOST}/newshow-{n['id']}.html"
    rss_items.append(
        f"    <item><title>{html.escape(clean(n['title']))}</title>\n"
        f"      <link>{loc}</link>\n      <guid>{loc}</guid>\n"
        f"      <pubDate>{n.get('date', TODAY)}</pubDate>\n"
        f"      <description>{html.escape(clean(n['summary'])[:200])}</description></item>")
rss = ('<?xml version="1.0" encoding="UTF-8"?>\n'
       '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">'
       '<channel><title>济南能华机电设备有限公司 - 资讯动态</title>'
       f'<link>{HOST}/</link><description>电力逆变电源 / 通信电源 / 高频开关模块 / DC-DC 变换器最新动态</description>'
       f'<atom:link href="{HOST}/feed.xml" rel="self" type="application/rss+xml"/>'
       + "\n".join(rss_items) + "</channel></rss>")
open(os.path.join(SITE, "feed.xml"), "w", encoding="utf-8").write(rss)

# 5) IndexNow key 文件
open(os.path.join(SITE, KEY + ".txt"), "w", encoding="utf-8").write(KEY)

# 6) 详情页 JSON-LD 注入
def inject_jsonld(html_text, ld):
    blob = json.dumps(ld, ensure_ascii=False)
    tag = f'<script type="application/ld+json">{blob}</script>'
    if 'application/ld+json' in html_text:
        # 已有则替换首页 Org 之外不重复：详情页无既有 ld，直接插入
        pass
    return html_text.replace("</head>", tag + "\n</head>", 1)

for pid, p in PRODUCTS.items():
    for path in (os.path.join(SITE, f"productshow-{pid}.html"),
                 os.path.join(SITE, "en", f"productshow-{pid}.html")):
        if not os.path.exists(path):
            continue
        img = f"{HOST}/images/{p['images'][0]}" if p.get("images") else None
        ld = {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": clean(p["title"]),
            "category": cat_cn.get(p["cat"], ""),
            "description": clean(p["summary"])[:300],
            "brand": {"@type": "Organization", "name": CN_CO["name"]},
            "offers": {"@type": "Offer", "availability": "https://schema.org/InStock",
                       "priceCurrency": "CNY"},
        }
        if img:
            ld["image"] = img
        t = open(path, encoding="utf-8").read()
        open(path, "w", encoding="utf-8").write(inject_jsonld(t, ld))

for nid, n in NEWS.items():
    for path in (os.path.join(SITE, f"newshow-{nid}.html"),
                 os.path.join(SITE, "en", f"newshow-{nid}.html")):
        if not os.path.exists(path):
            continue
        ld = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": clean(n["title"])[:120],
            "datePublished": n.get("date", TODAY),
            "description": clean(n["summary"])[:300],
            "publisher": {"@type": "Organization", "name": CN_CO["name"]},
        }
        t = open(path, encoding="utf-8").read()
        open(path, "w", encoding="utf-8").write(inject_jsonld(t, ld))

print("SEO/AI 索引生成完成")
print("  sitemap URLs:", len(zh_files) + len(en_files))
print("  files:", [os.path.basename(x) for x in ("robots.txt", "sitemap.xml", "llms.txt", "feed.xml", KEY + ".txt")])
