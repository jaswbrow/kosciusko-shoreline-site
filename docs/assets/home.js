/* CedarTide homepage: seasonal ledger tabs, sticky-index rail, reveals and the seasonal estimator.
   No build step. Types are documented with JSDoc so editors still check them. */
(() => {
  'use strict';

  // ======================= DATA: SAMPLE RATES (edit freely) =======================
  // These are configurable SAMPLE planning rates, not quotes. Independent local providers set real prices.

  /** @typedef {{ id: string, label: string, note: string, factor: number }} Tier */
  /** @type {Tier[]} */
  const TIERS = [
    { id: 'cottage',   label: 'Cottage',   note: 'Up to 2 bed · short pier', factor: 1.0 },
    { id: 'lakehouse', label: 'Lakehouse', note: '3–4 bed · pier + lift',    factor: 1.35 },
    { id: 'estate',    label: 'Estate',    note: '5+ bed · long frontage',    factor: 1.85 }
  ];

  /** @typedef {{ id: string, label: string, note: string, low: number, high: number, visits: number, service: string, season: string }} Scope */
  /** @type {Scope[]} `service` is the lead-router key the request is filed under. */
  const SCOPES = [
    { id: 'dock',   label: 'Dock & Lift Service',      note: 'Spring put-in, fall pull, mid-season check', low: 900, high: 1800, visits: 3, service: 'pier-dock',     season: 'spring' },
    { id: 'craft',  label: 'Boat/Craft Winterization', note: 'Winterize, wrap, spring de-winterize',        low: 450, high: 1100, visits: 2, service: 'winterization', season: 'fall' },
    { id: 'arrive', label: 'Arrival & Departure Prep', note: 'House opening and closing',                   low: 400, high: 900,  visits: 2, service: 'open-close',    season: 'spring' },
    { id: 'storm',  label: 'Storm & Ice Checks',       note: 'After freezes, outages and ice storms',       low: 270, high: 450,  visits: 6, service: 'home-watch',    season: 'winter' }
  ];

  /** @typedef {{ id: string, label: string, note: string, visits: number, low: number, high: number }} Cadence */
  /** @type {Cadence[]} Extra walk-through visits on top of the milestone visits above, priced per visit. */
  const CADENCES = [
    { id: 'milestones', label: 'Seasonal Milestones Only', note: 'Just the milestone visits',            visits: 0,  low: 0,  high: 0 },
    { id: 'biweekly',   label: 'Bi-Weekly Summer',         note: '+7 walk-throughs, June–August',       visits: 7,  low: 45, high: 75 },
    { id: 'weekly',     label: 'Weekly Peak + Off-Season', note: '+13 summer weekly, +13 off-season',   visits: 26, low: 40, high: 70 }
  ];

  /** @typedef {{ id: string, label: string, note: string, low: number, high: number, perVisit?: boolean }} AddOn */
  /** @type {AddOn[]} */
  const ADDONS = [
    { id: 'hvac',     label: 'HVAC/Water Shutoff',       note: 'Lines blown out, heat set back', low: 150, high: 300 },
    { id: 'dossier',  label: 'Photo Inspection Dossier', note: 'Dated photos after every visit',  low: 8,   high: 15, perVisit: true },
    { id: 'dispatch', label: 'Emergency Dispatch',       note: 'Priority call-out retainer',      low: 150, high: 350 }
  ];

  const DEFAULTS = { tier: 'lakehouse', scopes: ['dock', 'arrive', 'storm'], cadence: 'milestones', addons: ['hvac'], view: 'annual' };

  // ======================= ESTIMATOR LOGIC (pure) =======================
  /**
   * @param {{ tier: string, scopes: string[], cadence: string, addons: string[] }} cfg
   * @returns {{ low: number, high: number, visits: number, lines: {label: string, low: number, high: number}[], primaryService: string }}
   */
  function estimate(cfg) {
    const tier = TIERS.find((t) => t.id === cfg.tier) || TIERS[0];
    const cadence = CADENCES.find((c) => c.id === cfg.cadence) || CADENCES[0];
    const lines = [];
    let visits = 0;
    SCOPES.filter((s) => cfg.scopes.includes(s.id)).forEach((s) => {
      lines.push({ label: s.label, low: s.low * tier.factor, high: s.high * tier.factor });
      visits += s.visits;
    });
    if (cadence.visits) {
      lines.push({ label: `${cadence.label} (${cadence.visits} visits)`, low: cadence.low * cadence.visits * tier.factor, high: cadence.high * cadence.visits * tier.factor });
      visits += cadence.visits;
    }
    ADDONS.filter((a) => cfg.addons.includes(a.id)).forEach((a) => {
      const n = a.perVisit ? Math.max(visits, 1) : 1;
      lines.push({ label: a.label + (a.perVisit ? ` (${n} visits)` : ''), low: a.low * n, high: a.high * n });
    });
    const round = (v) => Math.round(v / 25) * 25;
    lines.forEach((l) => { l.low = round(l.low); l.high = round(l.high); });
    const first = SCOPES.find((s) => cfg.scopes.includes(s.id));
    return {
      low: lines.reduce((a, l) => a + l.low, 0),
      high: lines.reduce((a, l) => a + l.high, 0),
      visits, lines,
      primaryService: first ? first.service : 'home-watch'
    };
  }

  /** Recommended start window, from today's month and the scopes picked. */
  function startWindow(scopes, now = new Date()) {
    const m = now.getMonth() + 1;
    if (!scopes.length) return 'Pick a scope to see timing';
    if (m >= 10 || m <= 2) return scopes.includes('storm') ? 'Now (checks) · book spring by Feb 15' : 'Book by Feb 15 for ice-out';
    if (m <= 5) return 'Now through May 15';
    if (m <= 8) return 'Book by Sep 1 for fall pull';
    return 'Now · fall slots fill by mid-Oct';
  }

  const money = (n) => '$' + Math.round(n).toLocaleString('en-US');

  // ======================= DOM HELPERS =======================
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  document.documentElement.classList.remove('no-js');

  // ======================= SEASONAL LEDGER TABS =======================
  function initTabs(root) {
    const tabs = $$('[role="tab"]', root);
    const select = (tab, focus) => {
      tabs.forEach((t) => {
        const on = t === tab;
        t.setAttribute('aria-selected', String(on));
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
      });
      if (focus) tab.focus();
    };
    tabs.forEach((t, i) => {
      t.addEventListener('click', () => select(t));
      t.addEventListener('keydown', (e) => {
        const k = e.key;
        let j = null;
        if (k === 'ArrowRight' || k === 'ArrowDown') j = (i + 1) % tabs.length;
        if (k === 'ArrowLeft' || k === 'ArrowUp') j = (i - 1 + tabs.length) % tabs.length;
        if (k === 'Home') j = 0;
        if (k === 'End') j = tabs.length - 1;
        if (j !== null) { e.preventDefault(); select(tabs[j], true); }
      });
    });
    // Open on the current season.
    const m = new Date().getMonth() + 1;
    const idx = m >= 3 && m <= 5 ? 0 : m <= 8 ? 1 : m <= 11 ? 2 : 3;
    select(tabs[m === 12 || m <= 2 ? 3 : idx]);
  }

  // ======================= STICKY INDEX RAIL =======================
  function initRail() {
    const links = $$('.rail a');
    if (!links.length || !('IntersectionObserver' in window)) return;
    const byId = new Map(links.map((a) => [a.getAttribute('href').slice(1), a]));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        links.forEach((a) => a.removeAttribute('aria-current'));
        const a = byId.get(en.target.id);
        if (a) a.setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    byId.forEach((_, id) => { const s = document.getElementById(id); if (s) io.observe(s); });
  }

  // ======================= REVEALS =======================
  function initReveals() {
    const els = $$('.reveal');
    if (reduced || !('IntersectionObserver' in window)) { els.forEach((e) => e.classList.add('in')); return; }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    els.forEach((e) => io.observe(e));
  }

  // ======================= ESTIMATOR UI =======================
  function initEstimator() {
    const root = $('#estimator-form');
    if (!root) return;
    let view = DEFAULTS.view;

    const optHTML = (type, name, item, extra = '') =>
      `<label class="opt"><input type="${type}" name="${name}" value="${item.id}"${extra}><span class="face"><b>${item.label}</b><small>${item.note}</small></span></label>`;
    $('#opt-tier').innerHTML = TIERS.map((t) => optHTML('radio', 'tier', t)).join('');
    $('#opt-scope').innerHTML = SCOPES.map((s) => optHTML('checkbox', 'scope', s)).join('');
    $('#opt-cadence').innerHTML = CADENCES.map((c) => optHTML('radio', 'cadence', c)).join('');
    $('#opt-addons').innerHTML = ADDONS.map((a) => optHTML('checkbox', 'addon', a)).join('');

    const read = () => ({
      tier: (root.querySelector('input[name="tier"]:checked') || {}).value || DEFAULTS.tier,
      scopes: $$('input[name="scope"]:checked', root).map((i) => i.value),
      cadence: (root.querySelector('input[name="cadence"]:checked') || {}).value || DEFAULTS.cadence,
      addons: $$('input[name="addon"]:checked', root).map((i) => i.value)
    });
    const apply = (cfg) => {
      $$('input', root).forEach((i) => {
        if (i.name === 'tier') i.checked = i.value === cfg.tier;
        if (i.name === 'cadence') i.checked = i.value === cfg.cadence;
        if (i.name === 'scope') i.checked = cfg.scopes.includes(i.value);
        if (i.name === 'addon') i.checked = cfg.addons.includes(i.value);
      });
    };

    const summaryText = (cfg, r) => {
      const tier = TIERS.find((t) => t.id === cfg.tier).label;
      const cad = CADENCES.find((c) => c.id === cfg.cadence).label;
      const scopes = SCOPES.filter((s) => cfg.scopes.includes(s.id)).map((s) => s.label).join(', ') || 'none';
      const adds = ADDONS.filter((a) => cfg.addons.includes(a.id)).map((a) => a.label).join(', ') || 'none';
      return [
        'CedarTide seasonal scope',
        `Property: ${tier}`,
        `Scope: ${scopes}`,
        `Cadence: ${cad}`,
        `Add-ons: ${adds}`,
        `Sample range: ${money(r.low)}–${money(r.high)} per year, about ${r.visits} visits`,
        `Start window: ${startWindow(cfg.scopes)}`
      ].join('\n');
    };

    const render = () => {
      const cfg = read();
      const r = estimate(cfg);
      const div = view === 'season' ? 4 : 1;
      const empty = !cfg.scopes.length && cfg.cadence === 'milestones' && !cfg.addons.length;
      $('#out-range').textContent = empty ? '—' : `${money(r.low / div)}–${money(r.high / div)}`;
      $('#out-unit').textContent = view === 'season' ? 'Average per season (annual ÷ 4), sample rates' : 'Per year, sample rates';
      $('#out-lines').innerHTML = r.lines.length
        ? r.lines.map((l) => `<li><span>${l.label}</span><span>${money(l.low / div)}–${money(l.high / div)}</span></li>`).join('')
        : '<li><span>Choose at least one scope</span><span>—</span></li>';
      $('#out-visits').textContent = String(r.visits);
      $('#out-window').textContent = startWindow(cfg.scopes);
      root.dataset.summary = summaryText(cfg, r);
      root.dataset.service = r.primaryService;
    };

    root.addEventListener('change', render);
    $$('[data-view]').forEach((b) => b.addEventListener('click', () => {
      view = b.dataset.view;
      $$('[data-view]').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      render();
    }));
    $('#est-reset').addEventListener('click', () => {
      apply(DEFAULTS); view = DEFAULTS.view;
      $$('[data-view]').forEach((x) => x.setAttribute('aria-pressed', String(x.dataset.view === view)));
      render();
      $('#copy-status').textContent = 'Reset to defaults.';
    });
    $('#est-copy').addEventListener('click', async () => {
      const text = root.dataset.summary || '';
      let ok = false;
      try { await navigator.clipboard.writeText(text); ok = true; } catch (_) {
        const ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly', '');
        ta.style.position = 'absolute'; ta.style.left = '-9999px'; document.body.appendChild(ta); ta.select();
        try { ok = document.execCommand('copy'); } catch (__) { ok = false; }
        ta.remove();
      }
      $('#copy-status').textContent = ok ? 'Scope summary copied.' : 'Copy failed. Select the breakdown and copy it by hand.';
    });
    $('#est-request').addEventListener('click', () => {
      const form = $('#lead-form');
      const svc = form.querySelector('[name="service"]');
      if (svc && [...svc.options].some((o) => o.value === root.dataset.service)) svc.value = root.dataset.service;
      const notes = form.querySelector('[name="notes"]');
      if (notes) notes.value = root.dataset.summary + (notes.value && !notes.value.startsWith('CedarTide seasonal scope') ? '\n\n' + notes.value : '');
      const chip = $('#scope-attached'); if (chip) chip.hidden = false;
      $('#request').scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' });
      setTimeout(() => form.querySelector('[name="name"]').focus({ preventScroll: true }), reduced ? 0 : 500);
    });

    apply(DEFAULTS);
    render();
  }


  // ======================= KINETIC HEADLINE, SCROLL SCRUB, MAGNETIC CTA =======================
  function initKinetic() {
    $$('.kinetic').forEach((h) => {
      let i = 0;
      const walk = (node) => {
        [...node.childNodes].forEach((c) => {
          if (c.nodeType === 3) {
            const frag = document.createDocumentFragment();
            c.textContent.split(/(\s+)/).forEach((part) => {
              if (!part) return;
              if (/^\s+$/.test(part)) { frag.append(part); return; }
              const s = document.createElement('span'); s.className = 'w'; s.style.setProperty('--i', String(i++)); s.textContent = part; frag.append(s);
            });
            c.replaceWith(frag);
          } else if (c.nodeType === 1) walk(c);
        });
      };
      walk(h);
      requestAnimationFrame(() => requestAnimationFrame(() => h.classList.add('in')));
    });
  }

  function initScrub() {
    const slot = $('.media-slot');
    if (!slot || reduced) return;
    let ticking = false;
    const update = () => {
      const r = slot.getBoundingClientRect();
      const p = Math.min(1, Math.max(0, 1 - (r.bottom / (innerHeight + r.height))));
      slot.style.setProperty('--scrub', p.toFixed(3));
      ticking = false;
    };
    addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  }

  function initMagnetic() {
    if (reduced || !matchMedia('(pointer: fine)').matches) return;
    $$('.magnetic').forEach((el) => {
      el.addEventListener('pointermove', (e) => {
        const r = el.getBoundingClientRect();
        const x = (e.clientX - r.left - r.width / 2) * 0.18, y = (e.clientY - r.top - r.height / 2) * 0.28;
        el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      });
      el.addEventListener('pointerleave', () => { el.style.transform = ''; });
    });
  }

  // Lake/service shortcuts (?lake=...&service=...) are handled by site.js. Year in colophon:
  document.addEventListener('DOMContentLoaded', () => {
    const ledger = $('#seasons'); if (ledger) initTabs(ledger);
    initRail(); initReveals(); initEstimator(); initKinetic(); initScrub(); initMagnetic();
  });

  // Expose the pure functions for quick console checks.
  window.CedarTideEstimator = { estimate, startWindow, TIERS, SCOPES, CADENCES, ADDONS };
})();
