/* ============================================================
   Prestige Guide NCR — Shared Interactive Engine (All Subpages)
   Handles: Header/Mobile Menu · Raised WhatsApp Mini-Popup ·
            Global 5s + 90s Enquiry Popup · Inline Forms ·
            FAQ Accordions · Copy RERA ID · Projects Filter
   ============================================================ */

(function () {
  'use strict';

  const PHONE_DISPLAY = '+91 87997 56026';
  const PHONE_HREF = 'tel:+918799756026';
  const WA_BASE = 'https://wa.me/918799756026?text=';
  // Configure Formspree / Google Apps Script webhook URL here to persist 100% of form leads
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

  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const $$ = (sel, ctx = document) => Array.from(ctx.querySelectorAll(sel));

  let popupSubmitted = false;
  let recurringTimer = null;

  function showToast(msg) {
    const t = $('#toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => t.classList.remove('show'), 2600);
  }

  function buildWaLink(text) {
    return WA_BASE + encodeURIComponent(text);
  }

  /* ---------- Sticky Header Shadow & Mobile Menu ---------- */
  const header = $('#siteHeader');
  if (header) {
    window.addEventListener('scroll', () => {
      header.classList.toggle('scrolled', window.scrollY > 12);
    }, { passive: true });
  }

  const menuBtn = $('#menuToggle');
  const nav = $('#mainNav');
  if (menuBtn && nav) {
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
  }

  /* ---------- Modals ---------- */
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

  const enquiryBody = $('#enquiryBody');
  const originalFormHTML = enquiryBody ? enquiryBody.innerHTML : '';

  function openEnquiry(projectLabel, intent) {
    if (!enquiryBody) return;
    if (!$('#enquiryForm') && originalFormHTML) {
      enquiryBody.innerHTML = originalFormHTML;
      bindForm($('#enquiryForm'), '#enquiryBody');
    }
    const titleEl = $('#enquiryTitle');
    const pillEl = $('#enquiryContextPill');
    const hiddenProj = $('#inqProject');
    const cityGroup = $('#inqCityGroup');
    if (titleEl) titleEl.textContent = intent || 'Get Price Sheet';
    const ctxName = projectLabel || document.body.dataset.projectName || '';
    if (ctxName && ctxName !== 'Prestige Group') {
      if (hiddenProj) hiddenProj.value = ctxName;
      if (pillEl) pillEl.textContent = ctxName;
      if (cityGroup) cityGroup.style.display = 'none';
    } else {
      if (hiddenProj) hiddenProj.value = '';
      if (pillEl) pillEl.textContent = 'Prestige Group';
      if (cityGroup) cityGroup.style.display = '';
    }
    openModal('enquiryModal');
  }

  /* ---------- Shared Enquiry Form Handler ---------- */
  function bindForm(form, resultContainerSel) {
    if (!form) return;
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const nameInput = form.querySelector('[name="name"]');
      const phoneInput = form.querySelector('[name="phone"]');
      const projInput = form.querySelector('[name="project"]');
      const cfgInput = form.querySelector('[name="config"]');
      const noteInput = form.querySelector('[name="note"]');

      const name = (nameInput?.value || '').trim();
      const phone = (phoneInput?.value || '').trim();
      if (!name || phone.replace(/\D/g, '').length < 10) {
        showToast('Please enter your name and a valid 10-digit mobile number.');
        return;
      }

      popupSubmitted = true;
      clearInterval(recurringTimer);

      const cityInput = form.querySelector('[name="city"]');
      const projText = projInput?.selectedOptions?.[0]?.textContent || projInput?.value || document.body.dataset.projectName || (`Prestige Projects — ${cityInput?.value || 'NCR'}`);
      const cfgText = cfgInput?.value || 'Property Enquiry';
      const noteText = (noteInput?.value || '').trim();
      const waText = [
        `Hi, I'm ${name} (${phone}).`,
        `Project: ${projText}`,
        `Requirement: ${cfgText}`,
        noteText ? `Note: ${noteText}` : ''
      ].filter(Boolean).join('\n');

      trackEvent('lead_form_submit', {
        project_name: projText,
        configuration: cfgText,
        page_path: location.pathname
      });
      sendLeadWebhook({ name, phone, project: projText, config: cfgText, note: noteText, page: location.href, ts: new Date().toISOString() });

      const box = resultContainerSel ? $(resultContainerSel) : form.parentElement;
      if (box) {
        box.innerHTML = `
          <div class="form-success">
            <div class="form-success-icon">&#10003;</div>
            <h4>Request Prepared</h4>
            <p>Tap below to send your pre-filled enquiry directly on WhatsApp or call <strong>${PHONE_DISPLAY}</strong>.</p>
            <div style="display:flex; gap:10px; justify-content:center; flex-wrap:wrap;">
              <a class="btn btn-whatsapp" href="${buildWaLink(waText)}" target="_blank" rel="noopener noreferrer">Send on WhatsApp</a>
              <a class="btn btn-primary" href="${PHONE_HREF}">Call ${PHONE_DISPLAY}</a>
            </div>
            <p class="form-note" style="margin-top:14px;">For instant priority response, tap Send on WhatsApp or call ${PHONE_DISPLAY}.</p>
          </div>
        `;
      }
    });
  }

  bindForm($('#enquiryForm'), '#enquiryBody');
  bindForm($('#inlineProjectForm'), '#inlineFormWrap');

  /* ---------- Raised Floating WhatsApp Mini-Popup ---------- */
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

  const waFab = $('#waFab');
  if (waFab) {
    waFab.addEventListener('click', (e) => {
      e.stopPropagation();
      toggleWaPopup();
    });
  }
  $('#waPopupClose')?.addEventListener('click', () => toggleWaPopup(false));
  document.addEventListener('click', (e) => {
    if (isWaOpen() && !e.target.closest('#waWidgetWrap')) toggleWaPopup(false);
  });

  document.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-wa-chip]');
    if (chip) {
      const input = $('#waMessageInput');
      if (input) {
        input.value = chip.dataset.waChip;
        input.focus();
      }
    }
  });

  const waForm = $('#waQuickForm');
  if (waForm) {
    waForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const pageProj = document.body.dataset.projectName;
      const msg = ($('#waMessageInput')?.value || '').trim();
      const prefix = pageProj ? `Hi, I'm enquiring about ${pageProj}.\n` : 'Hi, I would like Prestige project details.\n';
      window.open(buildWaLink(prefix + (msg || 'Please share floor plans, price sheet & RERA details.')), '_blank', 'noopener,noreferrer');
      trackEvent('whatsapp_click', { source: 'wa_widget', page_path: location.pathname });
      toggleWaPopup(false);
      showToast('Opening WhatsApp chat...');
    });
  }

  /* ---------- Fullscreen Project Gallery Lightbox ---------- */
  const lb = $('#galleryLightbox');
  const lbImg = $('#lbImg');
  const lbCaption = $('#lbCaption');
  const lbCounter = $('#lbCounter');
  let lbItems = [];
  let lbIdx = 0;

  function renderLb() {
    if (!lbItems.length || !lbImg) return;
    const item = lbItems[lbIdx];
    lbImg.src = item.src;
    lbImg.alt = item.cap;
    if (lbCaption) lbCaption.textContent = item.cap;
    if (lbCounter) lbCounter.textContent = `${lbIdx + 1} / ${lbItems.length}`;
  }

  function openLb(btn) {
    const group = btn.closest('[data-gallery-group]');
    if (!group || !lb) return;
    lbItems = $$('.gallery-tile', group).map(tile => ({
      src: tile.querySelector('img')?.currentSrc || tile.querySelector('img')?.src || tile.dataset.gallerySrc,
      cap: tile.dataset.galleryCap || ''
    }));
    lbIdx = Number(btn.dataset.galleryIdx || 0);
    renderLb();
    lb.classList.add('open');
    lb.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  }

  function closeLb() {
    if (!lb) return;
    lb.classList.remove('open');
    lb.setAttribute('aria-hidden', 'true');
    if (!$$('.modal-backdrop.open').length) document.body.style.overflow = '';
  }

  function stepLb(delta) {
    if (!lbItems.length) return;
    lbIdx = (lbIdx + delta + lbItems.length) % lbItems.length;
    renderLb();
  }

  $('#lbClose')?.addEventListener('click', closeLb);
  $('#lbPrev')?.addEventListener('click', () => stepLb(-1));
  $('#lbNext')?.addEventListener('click', () => stepLb(1));
  lb?.addEventListener('click', (e) => { if (e.target === lb) closeLb(); });

  /* ---------- FAQ Accordion ---------- */
  document.addEventListener('click', (e) => {
    const telLink = e.target.closest('a[href^="tel:"]');
    if (telLink) {
      trackEvent('phone_click', { page_path: location.pathname });
    }
    const waLink = e.target.closest('a[href^="https://wa.me/"]');
    if (waLink) {
      trackEvent('whatsapp_click', { source: 'link', page_path: location.pathname });
    }
    const gTile = e.target.closest('.gallery-tile');
    if (gTile) {
      openLb(gTile);
      return;
    }

    const faqBtn = e.target.closest('.faq-trigger');
    if (faqBtn) {
      const item = faqBtn.closest('.faq-item');
      const panel = item?.querySelector('.faq-panel');
      if (!item || !panel) return;
      const isOpen = item.classList.toggle('open');
      faqBtn.setAttribute('aria-expanded', String(isOpen));
      panel.style.maxHeight = isOpen ? `${panel.scrollHeight}px` : '0px';
      return;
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
      openEnquiry(enqBtn.dataset.enquiryProject || document.body.dataset.projectName, enqBtn.dataset.enquiryIntent);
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

    if (e.target.classList.contains('modal-backdrop')) {
      closeModal(e.target.id);
    }
  });

  document.addEventListener('keydown', (e) => {
    if (lb?.classList.contains('open')) {
      if (e.key === 'Escape') closeLb();
      if (e.key === 'ArrowRight') stepLb(1);
      if (e.key === 'ArrowLeft') stepLb(-1);
      return;
    }
    if (e.key === 'Escape') {
      $$('.modal-backdrop.open').forEach(m => closeModal(m.id));
      toggleWaPopup(false);
    }
  });

  /* ---------- Projects Index Static Filter (for /projects/index.html) ---------- */
  const staticPills = $('#staticCorridorPills');
  if (staticPills) {
    staticPills.addEventListener('click', (e) => {
      const pill = e.target.closest('.filter-pill');
      if (!pill) return;
      const target = pill.dataset.corridor;
      $$('#staticCorridorPills .filter-pill').forEach(b => {
        const active = b === pill;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      });
      let visible = 0;
      $$('[data-card-corridor]').forEach(card => {
        const show = target === 'all' || card.dataset.cardCorridor === target;
        card.style.display = show ? '' : 'none';
        if (show) visible++;
      });
      const count = $('#staticCatalogCount');
      if (count) count.textContent = `Showing ${visible} projects`;
    });
  }

  /* ---------- Popup Cadence: 40s Once Per Session ---------- */
  function triggerPopup() {
    if (popupSubmitted || $$('.modal-backdrop.open').length || isWaOpen()) return;
    try {
      if (sessionStorage.getItem('prestige_popup_seen') === '1') return;
      sessionStorage.setItem('prestige_popup_seen', '1');
    } catch (_) {}
    openEnquiry(document.body.dataset.projectName || '', 'Get Price Sheet');
  }

  setTimeout(triggerPopup, 40000);

  /* ---------- Scroll Reveal ---------- */
  const reveals = $$('.reveal');
  if (reveals.length && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.02, rootMargin: '0px 0px -20px 0px' });
    reveals.forEach(el => io.observe(el));
  } else {
    reveals.forEach(el => el.classList.add('visible'));
  }
})();
