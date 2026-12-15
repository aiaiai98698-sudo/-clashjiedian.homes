<script setup lang="ts">
import identity from '../../../../PROJECT_IDENTITY.json'
</script>

<template>
  <footer class="sa-footer">
    <div class="sa-container">
      <div class="sa-footer-cols">
        <div class="sa-footer-col">
          <div class="sa-footer-brand">
            <img src="/brand/logo-dark.svg" width="168" height="36" alt="clash节点 品牌标志" />
          </div>
          <p class="sa-footer-slogan">{{ identity.slogan }}</p>
          <p class="sa-footer-desc">
            独立中文 Clash 节点、机场订阅、Mihomo 技术百科与网络性能研究门户。本站并非 Clash 或 Mihomo 官方项目，亦不提供私人订阅链接或未授权节点凭据。
          </p>
        </div>

        <div class="sa-footer-col">
          <h4>核心导航</h4>
          <ul class="sa-footer-links">
            <li><a href="/nodes/">节点图鉴</a></li>
            <li><a href="/subscriptions/">Clash 订阅</a></li>
            <li><a href="/recommend/">机场推荐</a></li>
            <li><a href="/clients/">客户端中心</a></li>
            <li><a href="/network/">技术百科</a></li>
            <li><a href="/benchmark/">性能研究</a></li>
            <li><a href="/pricing/">套餐与工具</a></li>
            <li><a href="/diagnostics/">故障与风险</a></li>
            <li><a href="/ai/">AI 与资源</a></li>
          </ul>
        </div>

        <div class="sa-footer-col">
          <h4>知识与服务</h4>
          <ul class="sa-footer-links sa-footer-links-stack">
            <li><a href="/methodology/">测试方法与统计口径</a></li>
            <li><a href="/evidence/">测速与解锁事实证据库</a></li>
            <li><a href="/editorial-policy/">编辑原则与数据分类</a></li>
            <li><a href="/disclosure/">商业推广披露说明</a></li>
            <li><a href="/corrections/">内容纠错与冲突登记</a></li>
            <li>
              联系方式：Telegram
              <a :href="identity.telegramUrl" target="_blank" rel="noopener noreferrer">{{ identity.telegramHandle }}</a>
            </li>
          </ul>
        </div>
      </div>

      <div class="sa-footer-bottom">
        <div class="sa-footer-legal-links">
          <a href="/about/">关于我们</a>
          <span aria-hidden="true">｜</span>
          <a href="/privacy/">隐私政策</a>
          <span aria-hidden="true">｜</span>
          <a href="/terms/">服务条款</a>
          <span aria-hidden="true">｜</span>
          <a href="/disclaimer/">免责声明</a>
          <span aria-hidden="true">｜</span>
          <a href="/corrections/">内容纠错</a>
          <span aria-hidden="true">｜</span>
          <a href="/changelog/">更新记录</a>
          <span aria-hidden="true">｜</span>
          <a href="/sitemap/">Sitemap</a>
        </div>
        <div class="sa-footer-copy">
          © 2026 {{ identity.brandNameZh }}（{{ identity.hostname }}）
        </div>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.sa-footer {
  background: #101827;
  color: #B3C0D1;
  border-top: 1px solid #334155;
  padding: 44px 0 28px;
  margin-top: 48px;
}

.sa-footer-cols {
  display: grid;
  grid-template-columns: 1.3fr 1fr 1fr;
  gap: 28px;
  padding-bottom: 28px;
  border-bottom: 1px solid #29374B;
}

.sa-footer-slogan {
  color: #8BDFD5;
  font-weight: 700;
  font-size: 15px;
  margin: 12px 0 8px;
}

.sa-footer-desc {
  font-size: 13px;
  line-height: 1.65;
  color: #94A3B8;
  margin: 0;
}

.sa-footer h4 {
  color: #F1F5F9;
  font-size: 15px;
  font-weight: 700;
  margin: 0 0 12px;
}

.sa-footer-links {
  list-style: none;
  padding: 0;
  margin: 0;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px 14px;
  font-size: 13.5px;
}

.sa-footer-links-stack {
  grid-template-columns: minmax(0, 1fr);
}

.sa-footer a {
  color: #CBD5E1;
  text-decoration: none;
}

.sa-footer a:hover {
  color: #8BDFD5;
  text-decoration: underline;
}

.sa-footer-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  padding-top: 20px;
  font-size: 12.5px;
  color: #94A3B8;
}

.sa-footer-legal-links {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  align-items: center;
}

@media (max-width: 860px) {
  .sa-footer-cols {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
