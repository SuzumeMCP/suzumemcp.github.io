/* SuzumeMCP の雲背景。<script src="suzume-bg.js"></script> を読み込み、
   要素に data-suzume-bg を付けるか、SuzumeBg(要素, 設定) を呼びます。 */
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

  const auto = () => document.querySelectorAll('[data-suzume-bg]').forEach(el => SuzumeBg(el));
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', auto) : auto();
})();
