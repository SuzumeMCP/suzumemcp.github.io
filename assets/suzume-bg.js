/* SuzumeMCP 共通スクリプト
   1) 雲背景: `<script src="…/suzume-bg.js"></script>` を読み込み、要素に data-suzume-bg を付けるか
      SuzumeBg(要素, 設定) を呼びます。
   2) キラキラ演出（.fx）: 全ページ共通で自動生成。背景・カード枠より手前、文字・画像より奥（CSS の z-index で制御）。
      prefers-reduced-motion: reduce では表示しません。
   3) ライト / ダーク手動切替: [data-theme-toggle] ボタンで data-theme を切り替え、localStorage に保存。 */
(() => {
  const CSS = `
.suzume-bg{position:relative;isolation:isolate;
  background:linear-gradient(135deg,#FFD3E6,#E3D2FF 50%,#C4E8FF)}
.suzume-bg__layer{position:absolute;inset:0;overflow:hidden;pointer-events:none;z-index:-1}
.suzume-cloud{position:absolute;width:380px;height:185px;transform-origin:0 0;
  filter:drop-shadow(0 8px 0 rgba(183,149,232,.22))}
.suzume-cloud::before,.suzume-cloud::after{content:"";position:absolute;height:100px;border-radius:50px}
.suzume-cloud::before{left:0;top:0;width:305px;
  background:linear-gradient(#fff,var(--mid) 100%)}
.suzume-cloud::after{left:115px;top:85px;width:265px;
  background:linear-gradient(var(--mid),var(--end))}
.suzume-cloud.flip::before{left:75px}
.suzume-cloud.flip::after{left:0}`;

  const COLORS = [['#FFE1EC', '#FFB0D0'], ['#ECE5FF', '#C9B8FF'], ['#E2F5FF', '#AEE3FF']];

  // 同じ場所にはいつも同じ値が出る乱数(リサイズしても雲がちらつかない)
  const rand = (x, y, k, seed) => {
    let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(k + seed * 31, 2147483647);
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  };

  window.SuzumeBg = (el, { seed = 1, density = 1, scale = 1 } = {}) => {
    if (!document.getElementById('suzume-bg-style')) {
      const st = document.createElement('style');
      st.id = 'suzume-bg-style';
      st.textContent = CSS;
      document.head.append(st);
    }
    el.classList.add('suzume-bg');
    const layer = document.createElement('div');
    layer.className = 'suzume-bg__layer';
    layer.setAttribute('aria-hidden', 'true');
    el.prepend(layer);
    let last = '';

    const draw = () => {
      const w = layer.clientWidth, h = layer.clientHeight;
      if (!w || !h) return;
      // 狭い画面では雲を小さくする
      const s = Math.min(1, Math.max(0.5, w / 1200)) * scale;
      const cw = 560 * s / Math.sqrt(density), ch = 320 * s / Math.sqrt(density);
      const cols = Math.ceil(w / cw) + 1, rows = Math.ceil(h / ch) + 1;
      const key = [s.toFixed(2), cols, rows].join();
      if (key === last) return;
      last = key;
      const frag = document.createDocumentFragment();
      for (let y = 0; y < rows; y++) {
        for (let x = 0; x < cols; x++) {
          const r = k => rand(x, y, k, seed);
          const size = s * (0.35 + r(0) * 0.5);
          const [mid, end] = COLORS[Math.floor(r(1) * COLORS.length)];
          const c = document.createElement('div');
          c.className = 'suzume-cloud' + (r(2) > 0.5 ? ' flip' : '');
          // 1段おきに半マスずらす
          c.style.left = (x - (y % 2) * 0.5) * cw + r(3) * Math.max(0, cw - 380 * size) + 'px';
          c.style.top = y * ch + r(4) * Math.max(0, ch - 185 * size) - 20 * s + 'px';
          c.style.transform = `scale(${size})`;
          c.style.setProperty('--mid', mid);
          c.style.setProperty('--end', end);
          frag.append(c);
        }
      }
      layer.replaceChildren(frag);
    };

    const ro = new ResizeObserver(draw);
    ro.observe(layer);
    draw();
    return () => { ro.disconnect(); layer.remove(); el.classList.remove('suzume-bg'); };
  };

  /* ---------- 2) sparkles (全ページ共通) ---------- */
  const SPARKS = ['✦', '♡', '✿', '★'];
  const reduceMotion = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;

  const removeSparkles = () => {
    document.querySelectorAll('.fx[data-suzume-fx]').forEach(n => n.remove());
  };

  const initSparkles = () => {
    if (!document.body || document.querySelector('.fx[data-suzume-fx]')) return;
    if (reduceMotion && reduceMotion.matches) return;
    for (let i = 0; i < 18; i++) {
      const s = document.createElement('span');
      s.className = 'fx';
      s.dataset.suzumeFx = '1';
      s.setAttribute('aria-hidden', 'true');
      s.textContent = SPARKS[i % 4];
      s.style.cssText = `left:${Math.random() * 96}vw;font-size:${14 + Math.random() * 18}px;animation-duration:${8 + Math.random() * 9}s;animation-delay:-${Math.random() * 15}s`;
      document.body.append(s);
    }
  };

  const syncSparkles = () => {
    if (reduceMotion && reduceMotion.matches) removeSparkles();
    else initSparkles();
  };
  if (reduceMotion) {
    if (reduceMotion.addEventListener) reduceMotion.addEventListener('change', syncSparkles);
    else if (reduceMotion.addListener) reduceMotion.addListener(syncSparkles);
  }

  /* ---------- 3) light / dark toggle ---------- */
  const THEME_KEY = 'suzume-theme';
  const darkMq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;

  const effectiveTheme = () => {
    const attr = document.documentElement.getAttribute('data-theme');
    if (attr === 'light' || attr === 'dark') return attr;
    return darkMq && darkMq.matches ? 'dark' : 'light';
  };

  const syncThemeButtons = () => {
    const cur = effectiveTheme();
    document.querySelectorAll('[data-theme-toggle]').forEach(b => {
      b.textContent = cur === 'dark' ? '☀️' : '🌙';
      const label = cur === 'dark'
        ? (b.dataset.labelToLight || 'ライトテーマに切り替え')
        : (b.dataset.labelToDark || 'ダークテーマに切り替え');
      b.setAttribute('aria-label', label);
      b.setAttribute('title', label);
      b.setAttribute('aria-pressed', cur === 'dark' ? 'true' : 'false');
    });
  };

  const applyTheme = (theme) => {
    document.documentElement.setAttribute('data-theme', theme);
    try { localStorage.setItem(THEME_KEY, theme); } catch (e) { /* ignore */ }
    syncThemeButtons();
  };

  document.addEventListener('click', (e) => {
    const btn = e.target && e.target.closest ? e.target.closest('[data-theme-toggle]') : null;
    if (!btn) return;
    applyTheme(effectiveTheme() === 'dark' ? 'light' : 'dark');
  });

  if (darkMq) {
    if (darkMq.addEventListener) darkMq.addEventListener('change', syncThemeButtons);
    else if (darkMq.addListener) darkMq.addListener(syncThemeButtons);
  }

  const boot = () => {
    document.querySelectorAll('[data-suzume-bg]').forEach(el => window.SuzumeBg(el));
    initSparkles();
    syncThemeButtons();
  };
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', boot) : boot();
})();
