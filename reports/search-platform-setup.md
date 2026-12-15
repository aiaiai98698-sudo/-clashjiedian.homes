# 搜索引擎平台接入与手动上线操作手册（`search-platform-setup.md`）

> 本文件仅列出真实、可验证的人工平台步骤与环境变量钩子（**绝不虚构站长验证码或私密 API Token**）。

---

## 一、环境变量与零占位验证钩子（构建期生效）

本项目在 [docs/.vitepress/config.ts](../docs/.vitepress/config.ts) 中已预留无占位验证 Meta 注入逻辑（未设环境变量时保持干净无输出）：

```bash
# 生产上线构建命令示例（仓库默认已开启 INDEXABLE !== 'false'，按实际需要追加站长验证码）：
SITE_VERIFY_GOOGLE="你的Google验证码" \
SITE_VERIFY_BING="你的Bing验证码" \
SITE_VERIFY_BAIDU="你的百度验证码" \
SITE_VERIFY_SHENMA="你的神马验证码" \
npm run build
```

---

## 二、四大平台官方人工操作清单

1. **Google Search Console**（`https://search.google.com/search-console`）
   - 选择 **「网址前缀」** 添加 `https://clashjiedian.homes/`（或使用 **DNS TXT 域资源验证**）；
   - 通过 DNS TXT 或配置 `SITE_VERIFY_GOOGLE` 构建部署后点击验证所有权；
   - 进入「站点地图（Sitemaps）」提交：`https://clashjiedian.homes/sitemap.xml`；
   - 使用「网址检查」抽检 `/`、`/nodes/hong-kong/`、`/brands/guangsuyun/`、`/ai/short-drama/`，确认实际抓取状态。
2. **Bing Webmaster Tools & IndexNow**（`https://www.bing.com/webmasters`）
   - 支持直接从 Google Search Console 导入或填写 `SITE_VERIFY_BING` / `BingSiteAuth.xml` 验证；
   - 提交 Sitemap：`https://clashjiedian.homes/sitemap.xml`；
   - 如需触发 IndexNow（确认已部署生产产物后再跑）：
     - 先运行预演查看队列：`node scripts/indexnow-ping.mjs --dry-run`
     - 放行线上通知：`INDEXNOW_KEY=<你的公开Key> node scripts/indexnow-ping.mjs --execute`（并确认 `https://clashjiedian.homes/<你的公开Key>.txt` 已置于 `docs/public/`）。
3. **百度搜索资源平台**（`https://ziyuan.baidu.com/`）
   - 依账号当前实际权限添加 `https://clashjiedian.homes`（HTTPS 校验），可选设置 `SITE_VERIFY_BAIDU`；
   - 按实际可用提交入口提交 `https://clashjiedian.homes/sitemap.xml`（能力与配额以平台当时公告为准）。
4. **神马站长平台 / UC 与夸克生态**
   - 官方验证接口请按神马平台当时公开可用入口核验（如官方明确给出 meta verification token，可写入 `SITE_VERIFY_SHENMA`）；不预设未开放配额，亦不承诺收录周期。

---

## 三、双平台托管上线校验命令（上线后执行）

```bash
# 验证生产域名规范头、Allow:/、XML Sitemap、404 与 Pagefind
curl -sI https://clashjiedian.homes/ | head -n 15
curl -s https://clashjiedian.homes/robots.txt
curl -sI https://clashjiedian.homes/sitemap.xml | head -n 10
curl -sI https://clashjiedian.homes/nonexistent-check-url/ | head -n 5
```
