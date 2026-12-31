/* SuzumeMCP エラーコード検索ページ（/errors/ と /en/errors/ 共通）
   assets/errors-data.json を読み込み、即時検索・名前空間フィルタ・URL クエリ（?code= / ?q=）に対応。 */
(() => {
  const root = document.querySelector('[data-errors-data]');
  if (!root) return;
  const lang = root.dataset.errorsLang === 'en' ? 'en' : 'ja';
  const dataUrl = root.dataset.errorsData;

  const T = {
    ja: {
      placeholder: 'コード・名前・HTTP・キーワードで検索（例: SV_REQ402 / 412 / PRECONDITION）',
      label: 'エラーを検索',
      all: 'ALL',
      count: (n, total) => `${n} / ${total} 件を表示`,
      cause: '原因',
      solution: '対処ヒント',
      layer: 'layer',
      http: 'HTTP',
      yes: '再試行可（retryable=true）',
      no: '再試行不可（retryable=false）',
      empty: '一致するエラーコードがありません。検索語や名前空間を変えてみてください。',
      legendSummary: '百の位ルール（案 A）と凡例を見る',
      hundredsHeader: ['百の位', '意味', '対応 HTTP', '状態'],
      nsHeader: '名前空間',
      npNote: 'NP 55 件は Suzume Node Protocol v0.2.0 の契約カテゴリ（TRN / AUT / CRP / ENC / JOB / DAT / OPS / SYS）で分類されます（百の位ルールの対象外）。6xx〜8xx は将来用の予約帯で、現行のエラーに該当コードはありません。',
      layerNote: 'NP_AUT205 は disabled → stop → sign → guardrail → grant の優先順位で layer が一意に決まります。',
      loadError: 'エラーデータの読み込みに失敗しました。',
      groupLabel: '名前空間で絞り込み',
    },
    en: {
      placeholder: 'Search by code, name, HTTP status or keyword (e.g. SV_REQ402 / 412 / PRECONDITION)',
      label: 'Search errors',
      all: 'ALL',
      count: (n, total) => `Showing ${n} / ${total}`,
      cause: 'Cause',
      solution: 'Hint',
      layer: 'layer',
      http: 'HTTP',
      yes: 'retryable=true',
      no: 'retryable=false',
      empty: 'No error codes match. Try a different keyword or namespace.',
      legendSummary: 'Hundreds-digit rule (Plan A) and legend',
      hundredsHeader: ['Digit', 'Meaning', 'HTTP', 'Status'],
      nsHeader: 'Namespaces',
      npNote: 'The 55 NP codes are classified by Suzume Node Protocol v0.2.0 contract category (TRN / AUT / CRP / ENC / JOB / DAT / OPS / SYS) and are outside the hundreds-digit rule. 6xx–8xx are reserved for future use and no current code uses them.',
      layerNote: 'For NP_AUT205 the layer is decided uniquely in priority order: disabled → stop → sign → guardrail → grant.',
      loadError: 'Failed to load the error data.',
      groupLabel: 'Filter by namespace',
    },
  }[lang];

  const $ = (sel) => root.querySelector(sel);
  const input = $('#err-q');
  const chipsEl = $('#err-chips');
  const listEl = $('#err-list');
  const countEl = $('#err-count');
  const emptyEl = $('#err-empty');
  const legendEl = $('#err-legend');
  const legendSummary = $('#err-legend-summary');

  if (!input || !listEl) return;
  input.placeholder = T.placeholder;
  input.setAttribute('aria-label', T.label);
  if (chipsEl) chipsEl.setAttribute('aria-label', T.groupLabel);
  if (legendSummary) legendSummary.textContent = T.legendSummary;
  if (emptyEl) emptyEl.textContent = T.empty;

  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const reEsc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const norm = (s) => String(s).toUpperCase().replace(/-/g, '_');

  const state = { q: '', ns: 'ALL', hitCode: null };
  let DATA = null;

  const haystack = (r) => norm([
    r.code, r.name, r.namespace, r.category, r.layer, r.layer_primary || '',
    r.scope || '', String(r.http), r.retryable ? 'true' : 'false',
    r.class_meaning || '', r.class_meaning_en || '', r.cause || '',
    r.solution || '', r.solution_en || '', r.category_meaning || '',
  ].join(' '));

  const tokens = () => state.q.trim().split(/\s+/).map(norm).filter(Boolean);
  const matches = (r, tks) => {
    if (state.ns !== 'ALL' && r.namespace !== state.ns) return false;
    if (!tks.length) return true;
    const h = haystack(r);
    return tks.every((t) => h.includes(t));
  };

  // highlight tokens in plain text (escaping first)
  const mark = (text, tks) => {
    let out = esc(text);
    if (!tks.length) return out;
    const sorted = [...tks].sort((a, b) => b.length - a.length);
    const pat = sorted.map((t) => reEsc(t).replace(/_/g, '[-_ ]?')).join('|');
    try {
      const re = new RegExp(`(${pat})`, 'gi');
      return out.replace(re, '<mark>$1</mark>');
    } catch (e) {
      return out;
    }
  };

  const renderChips = () => {
    if (!chipsEl) return;
    const items = [{ id: 'ALL', count: DATA.total }].concat(DATA.namespaces.map((n) => ({ id: n.id, count: n.count })));
    chipsEl.replaceChildren();
    items.forEach((it) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'fchip';
      b.dataset.ns = it.id;
      b.textContent = `${it.id === 'ALL' ? T.all : it.id} (${it.count})`;
      b.setAttribute('aria-pressed', state.ns === it.id ? 'true' : 'false');
      b.addEventListener('click', () => {
        state.ns = it.id;
        state.hitCode = null;
        renderChips();
        render();
        updateUrl();
      });
      chipsEl.appendChild(b);
    });
  };

  const renderLegend = () => {
    if (!legendEl) return;
    const ruleRows = DATA.hundreds_rule.map((r) => `<tr><td><code>${esc(r.range)}</code></td><td>${esc(lang === 'en' ? (r.meaning_en || r.meaning) : r.meaning)}</td><td>${esc(r.http)}</td><td>${esc(lang === 'en' ? (r.status_en || r.status) : r.status)}</td></tr>`).join('');
    const nsRows = DATA.namespaces.map((n) => `<li><code>${esc(n.id)}</code> (${n.count}) — ${esc(lang === 'en' ? n.meaning_en : n.meaning)}</li>`).join('');
    legendEl.innerHTML = `
      <p class="muted" style="margin-top:10px"><strong>${esc(T.nsHeader)}</strong></p>
      <ul class="list">${nsRows}</ul>
      <div class="table-wrap legend-table">
        <table>
          <thead><tr>${T.hundredsHeader.map((h) => `<th>${esc(h)}</th>`).join('')}</tr></thead>
          <tbody>${ruleRows}</tbody>
        </table>
      </div>
      <p class="muted">${esc(T.npNote)}</p>
      <p class="muted">${esc(T.layerNote)}</p>
    `;
  };

  const render = () => {
    if (!DATA) return;
    const tks = tokens();
    const shown = DATA.errors.filter((r) => matches(r, tks));
    if (countEl) countEl.textContent = T.count(shown.length, DATA.total);
    if (emptyEl) emptyEl.hidden = shown.length !== 0;

    const html = shown.map((r) => {
      const hit = state.hitCode && norm(r.code) === norm(state.hitCode);
      const cls = lang === 'en' ? (r.class_meaning_en || r.class_meaning) : r.class_meaning;
      const sol = lang === 'en' ? (r.solution_en || r.solution) : r.solution;
      const rcls = r.retryable ? 'yes' : 'no';
      const rtxt = r.retryable ? T.yes : T.no;
      return `<article class="err-card${hit ? ' hit' : ''}" id="err-${esc(r.code)}" data-code="${esc(r.code)}">
        <h3><code class="err-code">${mark(r.code, tks)}</code><span class="err-name">${mark(r.name, tks)}</span></h3>
        <div class="err-meta">
          <span class="tag">${mark(r.namespace, tks)}</span>
          <span class="tag">${mark(r.category, tks)}</span>
          <span class="tag http">${esc(T.http)} ${mark(String(r.http), tks)}</span>
          <span class="tag layer">${esc(T.layer)}: ${mark(r.layer, tks)}</span>
          <span class="tag ${rcls}">${esc(rtxt)}</span>
        </div>
        <p class="err-class">${mark(cls, tks)}</p>
        <p class="err-cause"><strong>${esc(T.cause)}:</strong> ${mark(r.cause, tks)}</p>
        <p class="err-solution"><strong>${esc(T.solution)}:</strong> ${mark(sol, tks)}</p>
      </article>`;
    }).join('');
    listEl.innerHTML = html;

    if (state.hitCode) {
      const el = document.getElementById(`err-${state.hitCode}`);
      if (el && el.scrollIntoView) {
        try { el.scrollIntoView({ block: 'center', behavior: 'auto' }); } catch (e) { el.scrollIntoView(); }
      }
    }
  };

  const updateUrl = () => {
    const url = new URL(window.location.href);
    url.search = '';
    if (state.hitCode) url.searchParams.set('code', state.hitCode);
    else if (state.q.trim()) url.searchParams.set('q', state.q.trim());
    if (state.ns !== 'ALL') url.searchParams.set('ns', state.ns);
    try { history.replaceState(null, '', url.toString()); } catch (e) { /* ignore */ }
  };

  input.addEventListener('input', () => {
    state.q = input.value;
    state.hitCode = null;
    render();
    updateUrl();
  });

  // initial state from URL (?code=SV_REQ402 / ?q=412 / ?ns=SV)
  const params = new URLSearchParams(window.location.search);
  const pCode = params.get('code');
  const pQ = params.get('q');
  const pNs = params.get('ns');
  if (pCode) { state.q = pCode; state.hitCode = pCode.trim().toUpperCase().replace(/-/g, '_'); }
  else if (pQ) { state.q = pQ; }
  if (pNs && /^[A-Z]{2}$/.test(pNs.toUpperCase())) state.ns = pNs.toUpperCase();
  input.value = state.q;

  fetch(dataUrl)
    .then((res) => { if (!res.ok) throw new Error(String(res.status)); return res.json(); })
    .then((data) => {
      DATA = data;
      if (state.ns !== 'ALL' && !data.namespaces.some((n) => n.id === state.ns)) state.ns = 'ALL';
      renderChips();
      renderLegend();
      render();
    })
    .catch((err) => {
      if (countEl) countEl.textContent = T.loadError;
      if (emptyEl) { emptyEl.hidden = false; emptyEl.textContent = T.loadError; }
      console.error('errors-data load failed:', err);
    });
})();
