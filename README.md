# nbdy.nhpwr.com 无人化双语静态站（迁移自 www.nhups.com）

## 目标
- 将源站 `http://www.nhups.com`（GB2312 / 老式 XHTML·ASP）内容 100% 静态化，落到目标站 `https://nbdy.nhpwr.com`。
- 主机：GitHub Pages；域名：西部数码 DNS（子域 `nbdy` 加 CNAME 指向 Pages）。
- 中文根目录 + `/EN` 英文镜像；响应式手机端适配。
- 建立 AI/SEO/GEO 数据索引（sitemap、hreflang、llms.txt、feed、JSON-LD、IndexNow key），推送国内外搜索与 AI 平台。
- 无人化：仓库内 GitHub Actions 定时生成文章（中文 10 篇/天 + 英文 10 篇/天）→ 提交 → Pages 发布 → 实时 IndexNow 推送。

## 锁定公司信息（禁止改动）
- 名称：济南能华机电设备有限公司
- 地址：济南市高新区联合财富广场1号楼1506（英文：Room 1506, Building 1, Lianhe Caifu Plaza, High-tech Zone, Jinan, Shandong, China；邮编 250101；lat 36.6786 lng 117.1298）
- 电话：0531-68684888
- 手机/微信：18766446695
- WhatsApp：+8618766446695
- 邮箱：18766446695@163.com
- 二维码：`site/assets/wechat-qr.jpg`（微信）、`site/assets/whatsapp-qr.jpg`（WhatsApp）

## 仓库目录结构
```
nbdy-site/
├── generator/
│   ├── build.py        # 静态站生成：中文根 + /en；含每日发文合成、缺图兜底、图片精简
│   ├── daily.py        # 每日 AI 发文：选题轮换、归档去重、新 URL 落盘
│   ├── parse.py        # 解析 nhups 源站 HTML → data/content.json（归档留存）
│   ├── gen_seo.py      # robots/sitemap/hreflang/llms.txt/feed/JSON-LD/IndexNow key
│   ├── assets/         # style.css, logo.svg, wechat-qr.jpg, whatsapp-qr.jpg（源资产）
│   ├── pool/           # 既有实拍兜底图库（源，非 AI 生成）
│   ├── data/
│   │   ├── content.json  # 解析产物：产品 89、新闻 17
│   │   └── articles.json  # 每日发文归档（跨天去重）
│   └── site/           # 构建产物（静态化根目录）：中文页 + en/ + images/
├── scripts/
│   ├── indexnow.py     # IndexNow 批量提交（Bing/Yandex/Seznam/Naver），--only-new 只推新 URL
│   └── baidu_push.py   # 百度站长主动推送（需 BAIDU_TOKEN）
└── .github/workflows/
    ├── deploy.yml      # push main → 构建 → Pages 部署（artifact 路径 generator/site；自定义域名在 Pages 设置与产物 CNAME 中）
    └── daily-publish.yml # 定时生成 10 篇/天 → 提交 → 发布 → IndexNow
```

## 已完成
- [x] 源站抓取与解析：产品 89、新闻 17；五类（通信 15 / 逆变 56 / UPS 3 / DC-DC 11 / 高频开关 4）。
- [x] 中文根目录 + `/en` 英文镜像；响应式手机端适配；悬浮客服面板默认收起。
- [x] 公司信息、双二维码（微信 / WhatsApp）、IndexNow key 全站对齐 nbdy。
- [x] SEO/AI/GEO 索引：sitemap(hreflang)、robots 放行 AI/爬虫、llms.txt、RSS feed、Product/Article JSON-LD。
- [x] 每日发文器：`NH_DAILY=1` 时新增 `NH_DAILY_N` 篇，归档去重，新 URL 写 `new-urls-*.txt`；文本字段不留联系方式；缺图用实拍兜底，无破图断链。
- [x] 干净重建验证通过：123 中文页 + 123 英文页，引用图片 0 缺失。
- [x] 已推送仓库 `nenghuadianyuan888/nhpwr-nbdy`（main，363 文件）；Pages 来源已设为 GitHub Actions，自定义域名 `nbdy.nhpwr.com` 已保存；deploy 工作流运行成功，产物 3.06 MB。

## 待办（需本地登录辅助）
1. **西部数码 DNS**：为子域 `nbdy` 加 CNAME 指向 `nenghuadianyuan888.github.io`（登录步骤切本地电脑，先停登录页等用户完成）。DNS 生效后回查自定义域 HTTPS 与证书。
2. **搜索/AI 平台提交与验证**：IndexNow 自动；Google Search Console、百度站长、头条/360/搜狗/神马提交 sitemap 并完成站点验证；llms.txt 供 AI 检索。
3. 百度未备案配额可能为 0；如需核对按站长平台实际返回为准。
4. 旧 URL 形态 `/dlnb1/1213.html` → 新 `productshow-{id}.html` 的 301 映射是否保留，待定。

## 推送纪律
- 本轮真实上传落库对象数为 0 时，不得向 IndexNow 等搜索引擎推送该站 URL。
- `indexnow.py --only-new` 只提交当轮 `new-urls-*.txt` 中的新 URL。
- 密码 / Cookie / token 明文不写入记忆、定时任务 query、正文或公开材料。

## 备注
- 源站为 GB2312；解析时注意编码转码。
- 旧 URL 形态 `/dlnb1/1213.html`；新站用 `productshow-{id}.html`（可在 parse 阶段保留旧路径映射做 301 锚点，待定）。
- 云主机无法直连源站与 web.archive.org；境外站点登录走本地已登录浏览器。
