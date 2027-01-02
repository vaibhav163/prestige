/* ============================================================
   Prestige Guide NCR — Homepage Interactive Engine
   Links directly to real standalone /projects/<slug>/ & /blogs/<slug>/ pages
   ============================================================ */

(function () {
  'use strict';

  const ICON = {
    pin: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',
    layers: '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    tag: '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12M6 8h12M6 13l8.5 8M6 13h3a4.5 4.5 0 0 0 0-9"/></svg>',
    area: '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/></svg>',
    calendar: '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
    shieldOk: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>',
    clock: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    compass: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg>',
    building: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M12 6h.01M12 10h.01M16 10h.01M8 10h.01M12 14h.01M16 14h.01M8 14h.01"/></svg>',
    award: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/></svg>'
  };

  const state = {
    heroIndex: 0,
    heroTimer: null,
    corridor: 'all',
    status: 'all',
    type: 'all',
    search: '',
    compareIds: ['prestige-bougainvillea-gardens', 'oakwood-prestige-city', 'mayflower-prestige-city'],
    popupSubmitted: false,
    recurringTimer: null
  };

  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const $$ = (sel, ctx = document) => Array.from(ctx.querySelectorAll(sel));

  function esc(str) {
    return String(str ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function showToast(msg) {
    const t = $('#toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => t.classList.remove('show'), 2600);
  }

  function statusBadgeClass(type) {
    if (type === 'registered') return 'badge-registered';
    if (type === 'prelaunch') return 'badge-prelaunch';
    return 'badge-neutral';
  }

  function buildWaLink(text) {
    return CONTACT.whatsappBase + encodeURIComponent(text);
  }

  // Configure Formspree / Google Apps Script webhook URL here to persist 100% of callback form leads
  const LEAD_WEBHOOK_URL = window.LEAD_WEBHOOK_URL || '';

  function trackEvent(eventName, params = {}) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({ event: eventName, ...params });
  }

  function sendLeadWebhook(payload) {
    if (!LEAD_WEBHOOK_URL) return;
    fetch(LEAD_WEBHOOK_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify(payload)
    }).catch(() => {});
  }

  function projectPageUrl(id) {
    return `/projects/${id}/`;
  }

  /* ---------- Hero Carousel (Strictly 1 H1 on Slide 0) ---------- */
  function renderHero() {
    const slidesEl = $('#heroSlides');
    const dotsEl = $('#heroDots');
    if (!slidesEl || !dotsEl) return;

    slidesEl.innerHTML = HERO_SLIDES.map((s, idx) => {
      const headingTag = idx === 0 ? 'h1' : 'h2';
      const imgLoading = idx === 0 ? 'fetchpriority="high"' : 'loading="lazy" decoding="async"';
      const secondaryBtn = s.secondaryAction.projectId
        ? `<a class="btn btn-ghost-light" href="${esc(projectPageUrl(s.secondaryAction.projectId))}">Explore Project Page</a>`
        : `<a class="btn btn-ghost-light" href="${esc(s.secondaryAction.scrollTo)}">${esc(s.secondaryAction.label)}</a>`;

      return `
      <div class="hero-slide ${idx === 0 ? 'active' : ''}" data-slide="${idx}">
        <img class="hero-bg" src="${esc(s.image)}" width="1344" height="756" ${imgLoading} alt="${esc(s.caption)} — luxury residential development" />
        <div class="hero-scrim"></div>
        <div class="container hero-slide-container">
          <div class="hero-content">
            <div class="hero-eyebrow">${esc(s.eyebrow)}</div>
            <${headingTag} class="hero-title">${esc(s.title)}</${headingTag}>
            <p class="hero-subtitle">${esc(s.subtitle)}</p>
            <div class="hero-meta-row">
              <span class="hero-chip status-${esc(s.statusType)}">${esc(s.status)}</span>
              ${s.meta.map(m => `<span class="hero-chip">${esc(m)}</span>`).join('')}
            </div>
            <div class="hero-cta-row">
              <button class="btn btn-bronze" type="button" data-open-enquiry data-enquiry-project="${esc(s.primaryAction.projectId)}" data-enquiry-intent="${esc(s.primaryAction.intent)}">
                ${esc(s.primaryAction.label)}
              </button>
              ${secondaryBtn}
            </div>
          </div>
        </div>
      </div>
    `;
    }).join('');

    dotsEl.innerHTML = HERO_SLIDES.map((s, idx) => `
      <button class="hero-dot ${idx === 0 ? 'active' : ''}" type="button" data-go-slide="${idx}" aria-label="Show slide ${idx + 1}: ${esc(s.caption)}"></button>
    `).join('');

    $('#heroPrev')?.addEventListener('click', () => goToSlide(state.heroIndex - 1));
    $('#heroNext')?.addEventListener('click', () => goToSlide(state.heroIndex + 1));
    dotsEl.addEventListener('click', (e) => {
      const btn = e.target.closest('[data-go-slide]');
      if (btn) goToSlide(Number(btn.dataset.goSlide));
    });

    startHeroAutoplay();
  }

  function goToSlide(next) {
    const total = HERO_SLIDES.length;
    state.heroIndex = (next + total) % total;
    $$('.hero-slide').forEach((el, idx) => el.classList.toggle('active', idx === state.heroIndex));
    $$('.hero-dot').forEach((el, idx) => el.classList.toggle('active', idx === state.heroIndex));
    startHeroAutoplay();
  }

  function startHeroAutoplay() {
    clearInterval(state.heroTimer);
    state.heroTimer = setInterval(() => goToSlide(state.heroIndex + 1), 6500);
  }

  /* ---------- Project Card Markup (Real Page Links + SVG Icons) ---------- */
  function projectCardHTML(p, { isLead = false, showCompare = true } = {}) {
    const isCompared = state.compareIds.includes(p.id);
    const canCompare = Boolean(p.compareData);
    const url = projectPageUrl(p.id);
    const reraIcon = p.reraVerified ? ICON.shieldOk : ICON.clock;
    const reraCls = p.reraVerified ? 'verified' : 'pending';

    return `
      <article class="project-card ${isLead ? 'lead-card' : ''}" data-project-id="${esc(p.id)}">
        <a class="project-media" href="${esc(url)}" aria-label="Open ${esc(p.name)} page">
          <img src="${esc(p.image)}" width="756" height="567" alt="${esc(p.name)} — ${esc(p.microLocation)}" loading="lazy" decoding="async" />
          <div class="media-badge-row">
            <span class="badge ${statusBadgeClass(p.statusType)}">${esc(p.statusLabel)}</span>
            ${p.regionGroup === 'ncr' && p.trending ? `<span class="badge badge-priority">Featured</span>` : ''}
          </div>
        </a>
        <div class="project-body">
          <div class="project-corridor">${esc(p.corridorLabel)}</div>
          <h3 class="project-title"><a href="${esc(url)}">${esc(p.name)}</a></h3>
          <p class="project-loc-row">${ICON.pin}<span>${esc(p.microLocation)}</span></p>
          <p class="project-tagline">${esc(p.tagline)}</p>

          <div class="project-specs">
            <div>
              <div class="spec-label spec-head">${ICON.layers}<span>Config</span></div>
              <div class="spec-val">${esc(p.configs.join(', '))}</div>
            </div>
            <div>
              <div class="spec-label spec-head">${ICON.tag}<span>Indicative</span></div>
              <div class="spec-val">${esc(p.priceDisplay)}</div>
            </div>
            <div>
              <div class="spec-label spec-head">${ICON.area}<span>Land / Scale</span></div>
              <div class="spec-val">${esc(p.landArea)}</div>
            </div>
            <div>
              <div class="spec-label spec-head">${ICON.calendar}<span>Stage</span></div>
              <div class="spec-val">${esc(p.possession)}</div>
            </div>
          </div>

          <div class="rera-row">
            <span class="rera-left ${reraCls}">${reraIcon}<span class="rera-code" title="${esc(p.reraNumber)}">RERA: ${esc(p.reraNumber)}</span></span>
            ${p.reraVerified
              ? `<button class="copy-rera-btn" type="button" data-copy-rera="${esc(p.reraNumber)}">Copy</button>`
              : `<span style="font-size:11px; color:var(--ink-subtle); font-weight:600; flex-shrink:0;">Verify Portal</span>`}
          </div>

          ${showCompare && canCompare ? `
            <label class="compare-toggle">
              <input type="checkbox" data-compare-id="${esc(p.id)}" ${isCompared ? 'checked' : ''} />
              <span>Add to NCR Compare</span>
            </label>
          ` : ''}

          <div class="project-actions">
            <a class="btn btn-outline btn-sm" href="${esc(url)}">Project Page</a>
            <button class="btn btn-primary btn-sm" type="button" data-open-enquiry data-enquiry-project="${esc(p.id)}" data-enquiry-intent="Get Price Sheet & Floor Plan">Get Price Sheet</button>
          </div>
        </div>
      </article>
    `;
  }

  function renderTrending() {
    const trendingProjects = PROJECTS.filter(p => p.trending).sort((a, b) => a.priorityRank - b.priorityRank);
    $('#trendingGrid').innerHTML = trendingProjects.map((p, idx) => projectCardHTML(p, { isLead: idx === 0, showCompare: true })).join('');
  }

  function renderCorridors() {
    const iconOrder = [ICON.compass, ICON.building, ICON.clock, ICON.pin];
    $('#corridorGrid').innerHTML = CORRIDOR_NODES.map((c, idx) => `
      <div class="corridor-card">
        <div class="corridor-icon-box">${iconOrder[idx % iconOrder.length]}</div>
        <span class="corridor-card-badge">${esc(c.badge)}</span>
        <h4>${esc(c.title)}</h4>
        <span class="corridor-card-drive">${esc(c.drive)}</span>
        <p>${esc(c.desc)}</p>
        ${c.projectId === 'expressway-alert'
          ? `<button class="corridor-card-link" type="button" data-open-enquiry data-enquiry-project="expressway-alert" data-enquiry-intent="Get Latest Launch Updates">${esc(c.actionLabel)}</button>`
          : `<a class="corridor-card-link" href="${esc(projectPageUrl(c.projectId))}">${esc(c.actionLabel)}</a>`}
      </div>
    `).join('');
  }

  function renderCompare() {
    const box = $('#compareBox');
    const selected = state.compareIds.map(id => PROJECTS.find(p => p.id === id)).filter(Boolean);
    if (!selected.length) {
      box.innerHTML = `<div class="compare-empty">No NCR projects selected yet. Check “Add to NCR Compare” on up to 3 NCR project cards to compare them side-by-side.</div>`;
      return;
    }
    const rows = [
      { key: 'corridor', label: 'Corridor' },
      { key: 'land', label: 'Land / Township' },
      { key: 'rera', label: 'RERA Status' },
      { key: 'configs', label: 'Configurations' },
      { key: 'price', label: 'Indicative Price' },
      { key: 'possession', label: 'Timeline / Stage' },
      { key: 'airportLink', label: 'Expressway / Airport' }
    ];
    box.innerHTML = `
      <div class="compare-toolbar">
        <div class="compare-chips">
          ${selected.map(p => `
            <span class="compare-chip">
              ${esc(p.shortName)}
              <button type="button" data-remove-compare="${esc(p.id)}" aria-label="Remove ${esc(p.shortName)}">&times;</button>
            </span>
          `).join('')}
        </div>
        <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
          <span style="font-size:12px; color:var(--ink-subtle); font-weight:600;">${selected.length} / 3 Selected</span>
          <button class="btn btn-bronze btn-sm" type="button" data-open-enquiry data-enquiry-project="${esc(selected[0].id)}" data-enquiry-intent="Send Comparison Sheet (${selected.map(s => s.shortName).join(' vs ')})">
            Get Sheet on WhatsApp
          </button>
        </div>
      </div>
      <div class="compare-scroll">
        <table class="compare-table">
          <thead>
            <tr>
              <th>Specification</th>
              ${selected.map(p => `<th><a href="${esc(projectPageUrl(p.id))}" style="text-decoration:underline; text-decoration-color:var(--bronze); text-underline-offset:4px;">${esc(p.shortName)}</a></th>`).join('')}
            </tr>
          </thead>
          <tbody>
            ${rows.map(r => `<tr><td class="metric-label">${esc(r.label)}</td>${selected.map(p => `<td>${esc(p.compareData[r.key])}</td>`).join('')}</tr>`).join('')}
          </tbody>
        </table>
      </div>
      <div class="compare-cards-mobile">
        ${rows.map(r => `
          <div class="compare-attr-card">
            <div class="compare-attr-title">${esc(r.label)}</div>
            ${selected.map(p => `
              <div class="compare-attr-row">
                <a class="compare-attr-name" href="${esc(projectPageUrl(p.id))}">${esc(p.shortName)}</a>
                <span class="compare-attr-val">${esc(p.compareData[r.key])}</span>
              </div>
            `).join('')}
          </div>
        `).join('')}
      </div>
    `;
  }

  function getFilteredCatalog() {
    const q = state.search.trim().toLowerCase();
    return PROJECTS
      .filter(p => {
        if (state.corridor !== 'all' && p.corridor !== state.corridor) return false;
        if (state.status !== 'all' && p.statusType !== state.status) return false;
        if (state.type !== 'all' && p.type !== state.type) return false;
        if (q) {
          const hay = [p.name, p.microLocation, p.city, p.corridorLabel, p.configs.join(' '), p.reraNumber, p.tagline].join(' ').toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      })
      .sort((a, b) => a.priorityRank - b.priorityRank);
  }

  function renderCatalog() {
    const list = getFilteredCatalog();
    const grid = $('#catalogGrid');
    const countEl = $('#catalogCount');
    const ncrList = list.filter(p => p.regionGroup === 'ncr');
    const indiaList = list.filter(p => p.regionGroup === 'panindia');

    countEl.textContent = `Showing ${list.length} of ${PROJECTS.length} projects`;
    if (!list.length) {
      grid.innerHTML = `<div class="compare-empty" style="grid-column:1/-1; background:var(--surface); border-radius:var(--radius-md); border:1px solid var(--line);">No projects match those filters. <button class="btn btn-outline btn-sm" id="resetFiltersBtn" style="margin-left:10px;">Reset Filters</button></div>`;
      $('#resetFiltersBtn')?.addEventListener('click', resetFilters);
      return;
    }

    let html = '';
    if (ncrList.length && indiaList.length) {
      html += `<div class="catalog-divider" style="margin-top:0;"><span class="catalog-divider-line"></span><span class="catalog-divider-label">North India &amp; NCR (${ncrList.length})</span><span class="catalog-divider-line"></span></div>`;
    }
    html += ncrList.map(p => projectCardHTML(p, { showCompare: true })).join('');
    if (indiaList.length) {
      if (ncrList.length) {
        html += `<div class="catalog-divider"><span class="catalog-divider-line"></span><span class="catalog-divider-label">West &amp; South India (${indiaList.length})</span><span class="catalog-divider-line"></span></div>`;
      }
      html += indiaList.map(p => projectCardHTML(p, { showCompare: false })).join('');
    }
    grid.innerHTML = html;
  }

  function resetFilters() {
    state.corridor = 'all';
    state.status = 'all';
    state.type = 'all';
    state.search = '';
    $('#finderSearch').value = '';
    $('#finderCorridor').value = 'all';
    $('#finderStatus').value = 'all';
    $('#finderType').value = 'all';
    syncCorridorPills();
    renderCatalog();
  }

  function syncCorridorPills() {
    $$('#corridorPills .filter-pill').forEach(btn => {
      const active = btn.dataset.corridor === state.corridor;
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-pressed', String(active));
    });
  }

  function renderStats() {
    const statIcons = [ICON.calendar, ICON.building, ICON.area, ICON.pin, ICON.award];
    $('#statsGrid').innerHTML = LEGACY_STATS.map((s, idx) => `
      <div class="stat-card">
        <div class="stat-icon-box">${statIcons[idx % statIcons.length]}</div>
        <div class="stat-value">${esc(s.value)}</div>
        <div class="stat-label">${esc(s.label)}</div>
        <div class="stat-sub">${esc(s.sub)}</div>
      </div>
    `).join('');
  }

  function renderFaqs() {
    const el = $('#faqList');
    if (!el || typeof FAQS === 'undefined') return;
    el.innerHTML = FAQS.map((f, idx) => `
      <div class="faq-item ${idx === 0 ? 'open' : ''}">
        <h3 style="margin:0;">
          <button class="faq-trigger" type="button" aria-expanded="${idx === 0 ? 'true' : 'false'}" aria-controls="faq-panel-${idx}">
            <span>${esc(f.q)}</span>
            <span class="faq-icon" aria-hidden="true">+</span>
          </button>
        </h3>
        <div class="faq-panel" id="faq-panel-${idx}" ${idx === 0 ? 'style="max-height:260px;"' : ''}>
          <p>${esc(f.a)}</p>
        </div>
      </div>
    `).join('');

    el.addEventListener('click', (e) => {
      const btn = e.target.closest('.faq-trigger');
      if (!btn) return;
      const item = btn.closest('.faq-item');
      const panel = item.querySelector('.faq-panel');
      const isOpen = item.classList.toggle('open');
      btn.setAttribute('aria-expanded', String(isOpen));
      panel.style.maxHeight = isOpen ? `${panel.scrollHeight}px` : '0px';
    });
  }

  /* ---------- Modals & WhatsApp Mini-Popup ---------- */
  function openModal(id) {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.add('open');
    el.setAttribute('aria-hidden', 'false');
    document.documentElement.style.overflow = 'hidden';
    document.body.style.overflow = 'hidden';
  }

  function closeModal(id) {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.remove('open');
    el.setAttribute('aria-hidden', 'true');
    if (!$$('.modal-backdrop.open').length) {
      document.documentElement.style.overflow = '';
      document.body.style.overflow = '';
    }
  }

  const originalEnquiryFormHTML = $('#enquiryBody')?.innerHTML || '';

  function openEnquiry(projectId = 'prestige-bougainvillea-gardens', intent = 'Get Price Sheet') {
    const bodyEl = $('#enquiryBody');
    if (!$('#enquiryForm') && originalEnquiryFormHTML) {
      bodyEl.innerHTML = originalEnquiryFormHTML;
      bindEnquirySubmit();
    }
    const titleEl = $('#enquiryTitle');
    if (titleEl) titleEl.textContent = intent || 'Get Price Sheet';
    const ctxVal = projectId || document.body.dataset.projectName || '';
    const project = PROJECTS.find(p => p.id === ctxVal || p.name === ctxVal);
    const pillEl = $('#enquiryContextPill');
    const hiddenProj = $('#inqProject');
    const cityGroup = $('#inqCityGroup');
    if (project) {
      if (hiddenProj) hiddenProj.value = project.id;
      if (pillEl) pillEl.textContent = `${project.shortName} · ${project.city}`;
      if (cityGroup) cityGroup.style.display = 'none';
    } else if (ctxVal === 'expressway-alert') {
      if (hiddenProj) hiddenProj.value = 'expressway-alert';
      if (pillEl) pillEl.textContent = 'Upcoming Launch Updates';
      if (cityGroup) cityGroup.style.display = '';
    } else {
      if (hiddenProj) hiddenProj.value = '';
      if (pillEl) pillEl.textContent = 'Prestige Group';
      if (cityGroup) cityGroup.style.display = '';
    }
    openModal('enquiryModal');
  }

  function bindEnquirySubmit() {
    const form = $('#enquiryForm');
    if (!form) return;
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const name = $('#inqName').value.trim();
      const phone = $('#inqPhone').value.trim();
      if (!name || phone.replace(/\D/g, '').length < 10) {
        showToast('Please enter your name and a valid 10-digit mobile number.');
        return;
      }
      state.popupSubmitted = true;
      clearInterval(state.recurringTimer);

      const projectVal = $('#inqProject')?.value || '';
      const project = PROJECTS.find(p => p.id === projectVal);
      const cityVal = $('#inqCity')?.value || 'NCR';
      const projLabel = project ? `${project.name} (${project.city})` : `Prestige Projects — ${cityVal}`;
      const config = $('#inqConfig')?.value || '3 BHK';
      const waText = [
        `Hi, I'm ${name} (${phone}).`,
        `Project: ${projLabel}`,
        `Preference: ${config}`
      ].join('\n');

      trackEvent('lead_form_submit', {
        project_id: projectVal || 'general',
        city: cityVal,
        configuration: config,
        page_path: location.pathname
      });
      sendLeadWebhook({ name, phone, project: projLabel, config, city: cityVal, page: location.href, ts: new Date().toISOString() });

      $('#enquiryBody').innerHTML = `
        <div class="form-success">
          <div class="form-success-icon">&#10003;</div>
          <h4>Request Ready</h4>
          <p>Tap below to send directly to <strong>${esc(CONTACT.phoneDisplay)}</strong> on WhatsApp or call now.</p>
          <div style="display:flex; gap:8px; justify-content:center; flex-wrap:wrap;">
            <a class="btn btn-whatsapp btn-sm" href="${esc(buildWaLink(waText))}" target="_blank" rel="noopener noreferrer">Send on WhatsApp</a>
            <a class="btn btn-primary btn-sm" href="${esc(CONTACT.phoneHref)}">Call Now</a>
          </div>
        </div>
      `;
    });
  }

  function isWaOpen() {
    return $('#waPopup')?.classList.contains('open');
  }

  function toggleWaPopup(force) {
    const popup = $('#waPopup');
    const fab = $('#waFab');
    if (!popup || !fab) return;
    const next = typeof force === 'boolean' ? force : !popup.classList.contains('open');
    popup.classList.toggle('open', next);
    popup.setAttribute('aria-hidden', String(!next));
    fab.setAttribute('aria-expanded', String(next));
  }

  function initWaWidget() {
    const fab = $('#waFab');
    if (!fab) return;
    fab.addEventListener('click', (e) => {
      e.stopPropagation();
      toggleWaPopup();
    });
    $('#waPopupClose')?.addEventListener('click', () => toggleWaPopup(false));
    document.addEventListener('click', (e) => {
      if (isWaOpen() && !e.target.closest('#waWidgetWrap')) toggleWaPopup(false);
    });
    document.addEventListener('click', (e) => {
      const chip = e.target.closest('[data-wa-chip]');
      if (!chip) return;
      const input = $('#waMessageInput');
      if (input) {
        input.value = chip.dataset.waChip;
        input.focus();
      }
    });
    $('#waQuickForm')?.addEventListener('submit', (e) => {
      e.preventDefault();
      const msg = ($('#waMessageInput')?.value || '').trim();
      const pageProj = document.body.dataset.projectName;
      const prefix = pageProj ? `Hi, I'm enquiring about ${pageProj}.\n` : 'Hi, I would like Prestige project details.\n';
      window.open(buildWaLink(prefix + (msg || 'Please share floor plans, price sheet & RERA details.')), '_blank', 'noopener,noreferrer');
      trackEvent('whatsapp_click', { source: 'wa_widget', page_path: location.pathname });
      toggleWaPopup(false);
      showToast('Opening WhatsApp chat...');
    });
  }

  function bindEvents() {
    document.addEventListener('click', (e) => {
      const telLink = e.target.closest('a[href^="tel:"]');
      if (telLink) {
        trackEvent('phone_click', { page_path: location.pathname });
      }
      const waLink = e.target.closest('a[href^="https://wa.me/"]');
      if (waLink) {
        trackEvent('whatsapp_click', { source: 'link', page_path: location.pathname });
      }
      const chipBtn = e.target.closest('.popup-chip');
      if (chipBtn) {
        const group = chipBtn.closest('[data-chip-target]');
        if (group) {
          $$('.popup-chip', group).forEach(b => b.classList.toggle('active', b === chipBtn));
          const targetInput = document.getElementById(group.dataset.chipTarget);
          if (targetInput) targetInput.value = chipBtn.dataset.chipVal;
        }
        return;
      }
      const enqBtn = e.target.closest('[data-open-enquiry]');
      if (enqBtn) {
        openEnquiry(enqBtn.dataset.enquiryProject, enqBtn.dataset.enquiryIntent);
        return;
      }
      const closeBtn = e.target.closest('[data-close-modal]');
      if (closeBtn) {
        closeModal(closeBtn.dataset.closeModal);
        return;
      }
      const copyBtn = e.target.closest('[data-copy-rera]');
      if (copyBtn) {
        const val = copyBtn.dataset.copyRera;
        if (navigator.clipboard?.writeText) {
          navigator.clipboard.writeText(val).then(() => showToast(`Copied ${val}`)).catch(() => showToast(val));
        } else {
          showToast(val);
        }
        return;
      }
      const remBtn = e.target.closest('[data-remove-compare]');
      if (remBtn) {
        state.compareIds = state.compareIds.filter(id => id !== remBtn.dataset.removeCompare);
        syncCompareCheckboxes();
        renderCompare();
        return;
      }
      if (e.target.classList.contains('modal-backdrop')) closeModal(e.target.id);
    });

    document.addEventListener('change', (e) => {
      const cb = e.target.closest('[data-compare-id]');
      if (!cb) return;
      const id = cb.dataset.compareId;
      if (cb.checked) {
        if (state.compareIds.length >= 3 && !state.compareIds.includes(id)) {
          cb.checked = false;
          showToast('You can compare up to 3 NCR projects at a time.');
          return;
        }
        if (!state.compareIds.includes(id)) state.compareIds.push(id);
      } else {
        state.compareIds = state.compareIds.filter(x => x !== id);
      }
      syncCompareCheckboxes();
      renderCompare();
    });

    $('#corridorPills').addEventListener('click', (e) => {
      const pill = e.target.closest('.filter-pill');
      if (!pill) return;
      state.corridor = pill.dataset.corridor;
      $('#finderCorridor').value = state.corridor;
      syncCorridorPills();
      renderCatalog();
    });

    $('#finderForm').addEventListener('submit', (e) => {
      e.preventDefault();
      state.search = $('#finderSearch').value;
      state.corridor = $('#finderCorridor').value;
      state.status = $('#finderStatus').value;
      state.type = $('#finderType').value;
      syncCorridorPills();
      renderCatalog();
      $('#catalog').scrollIntoView({ behavior: 'smooth', block: 'start' });
    });

    $('#finderSearch').addEventListener('input', (e) => {
      state.search = e.target.value;
      renderCatalog();
    });

    window.addEventListener('scroll', () => {
      $('#siteHeader').classList.toggle('scrolled', window.scrollY > 12);
    }, { passive: true });

    const menuBtn = $('#menuToggle');
    const nav = $('#mainNav');
    menuBtn.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', String(open));
    });
    nav.addEventListener('click', (e) => {
      if (e.target.closest('a')) {
        nav.classList.remove('open');
        menuBtn.setAttribute('aria-expanded', 'false');
      }
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        $$('.modal-backdrop.open').forEach(m => closeModal(m.id));
        toggleWaPopup(false);
      }
    });
  }

  function syncCompareCheckboxes() {
    $$('[data-compare-id]').forEach(cb => {
      cb.checked = state.compareIds.includes(cb.dataset.compareId);
    });
  }

  function triggerScheduledEnquiryPopup() {
    if (state.popupSubmitted || $$('.modal-backdrop.open').length || isWaOpen()) return;
    try {
      if (sessionStorage.getItem('prestige_popup_seen') === '1') return;
      sessionStorage.setItem('prestige_popup_seen', '1');
    } catch (_) {}
    openEnquiry('', 'Get Price Sheet');
  }

  function scheduleEnquiryPopups() {
    setTimeout(triggerScheduledEnquiryPopup, 40000);
  }

  function initReveal() {
    const items = $$('.reveal');
    if (!('IntersectionObserver' in window)) {
      items.forEach(el => el.classList.add('visible'));
      return;
    }
    const io = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.02, rootMargin: '0px 0px -20px 0px' });
    items.forEach(el => io.observe(el));
  }

  renderHero();
  renderTrending();
  renderCorridors();
  renderCompare();
  renderCatalog();
  renderStats();
  renderFaqs();
  initWaWidget();
  bindEnquirySubmit();
  bindEvents();
  initReveal();
  scheduleEnquiryPopups();
})();
