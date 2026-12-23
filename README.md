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
- [x] 已推送仓库 `nenghuadianyuan888/nhpwr-nbdy`（main）；Pages 来源 GitHub Actions，自定义域名 `nbdy.nhpwr.com`；deploy 工作流运行成功。
- [x] **DNS**：西部数码 `nhpwr.com` 已加子域 `nbdy` CNAME → `nenghuadianyuan888.github.io`（TTL 600）；GitHub Pages DNS 校验成功。
- [x] **HTTPS**：Enforce HTTPS 已开启；`http://nbdy.nhpwr.com/` 301 跳转 `https://`；首页 /en /products /news /contact /sitemap /llms.txt 均 200。
- [x] **Google Search Console**：域名级资源 `sc-domain:nhpwr.com` 覆盖全部子域；已提交 `https://nbdy.nhpwr.com/sitemap.xml`（状态待 Google 抓取后转成功）。
- [x] **IndexNow**：已全量播种 246 URL（Bing / Yandex / Seznam / Naver），接口返回 200；每日新文由 `--only-new` 实时推送。
- [x] **头条搜索站长平台**：`nbdy.nhpwr.com` 已作为 nhpwr.com 子站添加并自动验证通过；sitemap 已提交（等待抓取）。
- [x] **发布兜底**：`deploy.yml` 除 push main 外，另挂每日 01:20 UTC（北京 09:20）定时重建发布，避免 Actions 内 GITHUB_TOKEN 提交不连锁触发导致新文不上线。

## 待办（需本地登录辅助）
1. **百度站长平台**：账号 nenghua888 下暂无已验证站点；需在站长后台添加 `nbdy.nhpwr.com` 并完成验证（HTML 文件 / meta / DNS 任选），再提交 sitemap。未备案域名主动推送配额可能为 0，以平台实际返回为准。
2. **360 站长平台**（zhanzhang.so.com）：未登录，需用户登录后添加站点、验证并提交 sitemap。
3. **神马站长平台**（zhanzhang.sm.cn）：未登录（含图形验证码），需用户登录后添加站点、验证并提交 sitemap。
4. **搜狗站长平台**：`ziyuan.sogou.com` 当前网络 DNS 解析失败，待网络可达后再添加验证。
5. **Bing Webmaster Tools**：IndexNow 已直推；如需报告/链接数据，可在该账号补充添加 `nbdy.nhpwr.com` 并验证。
6. 旧 URL 形态 `/dlnb1/1213.html` → 新 `productshow-{id}.html` 的 301 映射是否保留，待定。

## 推送纪律
- 本轮真实上传落库对象数为 0 时，不得向 IndexNow 等搜索引擎推送该站 URL。
- `indexnow.py --only-new` 只提交当轮 `new-urls-*.txt` 中的新 URL。
- 密码 / Cookie / token 明文不写入记忆、定时任务 query、正文或公开材料。

## 备注
- 源站为 GB2312；解析时注意编码转码。
- 旧 URL 形态 `/dlnb1/1213.html`；新站用 `productshow-{id}.html`（可在 parse 阶段保留旧路径映射做 301 锚点，待定）。
- 云主机无法直连源站与 web.archive.org；境外站点登录走本地已登录浏览器。
