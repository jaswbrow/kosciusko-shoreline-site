/* Kosciusko Shoreline Pros — shared site script (no build step). */
(() => {
  // ====== CONFIG: paste your Apps Script Web App URL (ends in /exec) ======
  const APPS_SCRIPT_URL = 'https://script.google.com/macros/s/AKfycbwSbd7Tmp2YQKzGo_84AFdu_MRRFbO1x6HT5lU46lIs1y4NjlQoOM4MQvbUlDOzrT2C9g/exec';
  const PHONE_DISPLAY = '(574) 555-0199';

  const month = new Date().getMonth() + 1;
  const season = (month >= 3 && month <= 9) ? 'summer' : 'winter';
  window.KSP = { season, PHONE_DISPLAY };

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-year]').forEach((n) => { n.textContent = new Date().getFullYear(); });
    // Show/hide season-specific blocks
    document.querySelectorAll('[data-season-only]').forEach((n) => { n.hidden = n.dataset.seasonOnly !== season; });
    // Put the in-season optgroup first in any service dropdown
    document.querySelectorAll('select[data-season-sort]').forEach((sel) => {
      const first = sel.querySelector(`optgroup[data-season="${season}"]`);
      const placeholder = sel.querySelector('option[value=""]');
      if (first && placeholder) placeholder.after(first);
    });
    document.querySelectorAll('form[data-lead-form]').forEach(initForm);
  });

  function initForm(form) {
    const params = new URLSearchParams(location.search);
    const sel = (name) => form.querySelector(`[name="${name}"]`);
    ['service', 'lake'].forEach((k) => {
      const el = sel(k);
      if (!el || el.tagName !== 'SELECT') return;
      const v = params.get(k) || form.dataset[k];
      if (v && [...el.options].some((o) => o.value === v)) el.value = v;
    });

    const startedAt = Date.now();
    const status = form.querySelector('[data-status]');
    const btn = form.querySelector('button[type="submit"]');
    const btnLabel = btn && btn.querySelector('[data-label]');
    const spinner = btn && btn.querySelector('[data-spinner]');
    const thankYou = form.parentElement.querySelector('[data-thank-you]');
    let photo = null;

    const setStatus = (msg, isError) => {
      if (!status) return;
      status.textContent = msg;
      status.className = 'mt-3 text-sm ' + (isError ? 'text-red-700' : 'text-muted');
    };
    const setLoading = (on) => {
      if (!btn) return;
      btn.disabled = on;
      if (spinner) spinner.classList.toggle('hidden', !on);
      if (btnLabel) btnLabel.textContent = on ? 'Sending…' : (btn.dataset.idle || 'Send my request');
    };

    const photoInput = form.querySelector('input[type="file"][data-photo]');
    if (photoInput) {
      const wrap = form.querySelector('[data-photo-preview]');
      photoInput.addEventListener('change', async () => {
        const file = photoInput.files && photoInput.files[0];
        photo = null;
        if (wrap) wrap.classList.add('hidden');
        if (!file) return;
        try {
          const data = await resizeToBase64(file, 1600, 0.78);
          photo = { name: file.name.replace(/[^\w.\-]/g, '_').slice(0, 80), data };
          if (wrap) {
            wrap.querySelector('img').src = data;
            wrap.querySelector('span').textContent = 'Photo ready (' + Math.round(data.length * 0.75 / 1024) + ' KB)';
            wrap.classList.remove('hidden');
            wrap.classList.add('flex');
          }
        } catch (_) {
          setStatus('That photo could not be read. Try a JPG or PNG, or skip it.', true);
        }
      });
    }

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const fd = new FormData(form);
      const kind = form.dataset.leadForm || 'lead';
      const digits = String(fd.get('phone') || '').replace(/\D/g, '').replace(/^1(?=\d{10}$)/, '');
      if (!String(fd.get('name') || '').trim()) return setStatus('Please add your name.', true);
      if (digits.length !== 10) return setStatus('Please enter a 10-digit phone number.', true);
      if (kind === 'lead') {
        if (!fd.get('lake')) return setStatus('Please choose your lake.', true);
        if (!fd.get('service')) return setStatus('Please choose a service.', true);
      }
      const consent = form.querySelector('[name="consent"]');
      if (consent && !consent.checked) return setStatus('Please check the box so we can contact you.', true);

      const payload = Object.fromEntries([...fd.entries()].filter(([, v]) => typeof v === 'string'));
      Object.assign(payload, {
        form: kind, consent: true, photo, source: location.href,
        viewed_season: document.documentElement.dataset.season || season,
        elapsed_ms: Date.now() - startedAt
      });

      setLoading(true);
      setStatus('');
      try {
        // No Content-Type header on purpose: the browser sends text/plain,
        // which avoids the CORS preflight that Apps Script cannot answer.
        const res = await fetch(APPS_SCRIPT_URL, { method: 'POST', body: JSON.stringify(payload) });
        const out = await res.json();
        if (out.status !== 'success') throw new Error(out.message || '');
        if (thankYou) {
          const lakeSel = sel('lake');
          const lakeSlot = thankYou.querySelector('[data-ty-lake]');
          if (lakeSlot && lakeSel && lakeSel.selectedIndex > 0) lakeSlot.textContent = lakeSel.options[lakeSel.selectedIndex].text;
          form.classList.add('hidden');
          thankYou.classList.remove('hidden');
          thankYou.focus();
        } else {
          setStatus('Thanks! We got it.');
        }
        if (typeof window.gtag === 'function') gtag('event', kind === 'lead' ? 'generate_lead' : 'partner_application', { service: payload.service, lake: payload.lake });
      } catch (err) {
        setLoading(false);
        const msg = err && err.message && !/fetch|json|network|unexpected/i.test(err.message) ? err.message + ' ' : '';
        setStatus(msg + 'We could not send that. Please try again or call ' + PHONE_DISPLAY + '.', true);
      }
    });
  }

  function resizeToBase64(file, max, quality) {
    return new Promise((resolve, reject) => {
      const url = URL.createObjectURL(file);
      const img = new Image();
      img.onload = () => {
        const scale = Math.min(1, max / Math.max(img.naturalWidth, img.naturalHeight));
        const c = document.createElement('canvas');
        c.width = Math.round(img.naturalWidth * scale);
        c.height = Math.round(img.naturalHeight * scale);
        c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
        URL.revokeObjectURL(url);
        resolve(c.toDataURL('image/jpeg', quality));
      };
      img.onerror = () => { URL.revokeObjectURL(url); reject(new Error('read')); };
      img.src = url;
    });
  }
})();
