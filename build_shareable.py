#!/usr/bin/env python3
"""
Bundles the entire 23-page Prestige Group preview website into ONE single,
self-contained, offline-ready HTML file with base64-embedded assets and
in-file client-side routing across all pages (Home, Projects, 16 project pages,
Corridors, Blogs, and 3 blog articles).
"""
import base64
import glob
import io
import json
import os
import posixpath
import re
from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_FILE = os.path.join(os.path.dirname(ROOT), "Prestige-Preview-Shareable.html")

MIME_MAP = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
}

def encode_asset(rel_path):
    abs_path = os.path.join(ROOT, rel_path)
    ext = os.path.splitext(abs_path)[1].lower()
    mime = MIME_MAP.get(ext, "application/octet-stream")
    if ext in (".jpg", ".jpeg"):
        im = Image.open(abs_path).convert("RGB")
        max_w = 1280 if ("hero-" in rel_path or "corridor-" in rel_path) else 900
        if im.width > max_w:
            im = im.resize((max_w, int(im.height * (max_w / im.width))), Image.LANCZOS)
        im = ImageEnhance.Sharpness(im).enhance(1.06)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=80, optimize=True)
        raw = buf.getvalue()
    else:
        with open(abs_path, "rb") as f:
            raw = f.read()
    return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")

def safe_json(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")

def normalize_local_href(href, page_dir):
    if not href or href.startswith(("http://", "https://", "tel:", "mailto:", "data:", "javascript:", "#")):
        return None
    parts = href.split("#", 1)
    path_part = parts[0]
    hash_part = parts[1] if len(parts) > 1 else ""
    joined = posixpath.normpath(posixpath.join(page_dir or ".", path_part))
    if joined == ".":
        joined = "index.html"
    if joined.endswith("/"):
        joined += "index.html"
    if not joined.endswith(".html"):
        return None
    return joined, hash_part

def transform_fragment(html_frag, page_rel, assets_keys):
    page_dir = posixpath.dirname(page_rel)

    # Convert relative asset src paths -> data-asset="assets/..." so images aren't duplicated
    def repl_img_src(m):
        raw_src = m.group(2)
        if raw_src.startswith(("data:", "http://", "https://")):
            return m.group(0)
        norm = posixpath.normpath(posixpath.join(page_dir or ".", raw_src))
        if norm in assets_keys:
            return f'data-asset="{norm}"'
        return m.group(0)

    frag = re.sub(r'(\bsrc=")([^"]+)(")', lambda m: repl_img_src(m) if not m.group(2).startswith(("data:", "http")) else m.group(0), html_frag)

    # Convert internal .html links -> data-route="..." with safe href="#/..."
    def repl_href(m):
        raw_href = m.group(1)
        norm = normalize_local_href(raw_href, page_dir)
        if not norm:
            return m.group(0)
        route, anchor = norm
        if route == "index.html" and anchor:
            return f'href="#{anchor}" data-route="index.html" data-anchor="{anchor}"'
        return f'href="#/{route}" data-route="{route}"'

    frag = re.sub(r'href="([^"]+)"', repl_href, frag)
    return frag

def extract_main_and_meta(page_rel):
    full = os.path.join(ROOT, page_rel)
    txt = open(full, encoding="utf-8").read()
    m_main = re.search(r'<main id="main-content">(.*?)</main>', txt, re.S)
    if not m_main:
        raise RuntimeError(f"Missing <main> in {page_rel}")
    m_title = re.search(r"<title>(.*?)</title>", txt, re.S)
    m_proj = re.search(r'data-project-name="([^"]*)"', txt)
    title = m_title.group(1).strip() if m_title else "Prestige Group"
    proj_name = m_proj.group(1).strip() if m_proj else ""
    return m_main.group(1), title, proj_name

def main():
    # 1. Encode all assets once
    asset_files = sorted(glob.glob(os.path.join(ROOT, "assets", "*")))
    assets_map = {}
    for af in asset_files:
        if not os.path.isfile(af):
            continue
        rel = "assets/" + os.path.basename(af)
        assets_map[rel] = encode_asset(rel)
    assets_keys = set(assets_map.keys())
    print(f"Encoded {len(assets_map)} unique assets")

    # 2. Load styles and scripts
    styles_css = open(os.path.join(ROOT, "styles.css"), encoding="utf-8").read()
    data_js = open(os.path.join(ROOT, "data.js"), encoding="utf-8").read()
    app_js = open(os.path.join(ROOT, "app.js"), encoding="utf-8").read()

    # 3. Extract all 23 page main contents
    page_files = sorted(
        p.replace(os.sep, "/")
        for p in glob.glob("**/*.html", root_dir=ROOT, recursive=True)
    )
    pages_payload = {}
    for rel in page_files:
        raw_main, title, proj_name = extract_main_and_meta(rel)
        pages_payload[rel] = {
            "title": title,
            "project": proj_name,
            "html": transform_fragment(raw_main, rel, assets_keys),
        }
    print(f"Packaged {len(pages_payload)} routed views into single HTML")

    # 4. Build shell from home index.html (header, footer, modals, WhatsApp widget)
    home_txt = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    m_head = re.search(r"<head>(.*?)</head>", home_txt, re.S)
    head_inner = m_head.group(1)
    # Remove external stylesheet link and replace with inline <style>
    head_inner = re.sub(r'<link rel="stylesheet" href="styles\.css(?:\?[^"]*)?"\s*/>', '', head_inner)
    # Replace OG/Twitter image relative path with empty/comment note
    head_inner = re.sub(r'<meta property="og:image"[^>]*>', '', head_inner)
    head_inner = re.sub(r'<meta name="twitter:image"[^>]*>', '', head_inner)

    body_match = re.search(r'<body>(.*?)<script src="data\.js(?:\?[^"]*)?" defer></script>', home_txt, re.S)
    body_shell = body_match.group(1)
    # Replace home <main> contents with placeholder that router hydrates instantly
    body_shell = re.sub(
        r'<main id="main-content">.*?</main>',
        '<main id="main-content"></main>',
        body_shell,
        flags=re.S,
    )
    # Transform shell links & asset paths (embed logos directly in header/footer too!)
    body_shell = transform_fragment(body_shell, "index.html", assets_keys)
    # Put real SVG data URI directly on header/footer logos for instant zero-flash render
    body_shell = body_shell.replace(
        'data-asset="assets/prestige-logo.svg"',
        f'src="{assets_map["assets/prestige-logo.svg"]}"',
    )
    body_shell = body_shell.replace(
        'data-asset="assets/prestige-logo-light.svg"',
        f'src="{assets_map["assets/prestige-logo-light.svg"]}"',
    )

    # 5. Make app.js re-initializable when returning to Home view & wire routes cleanly
    # Move home-scoped listeners (#corridorPills, #finderForm, #finderSearch) out of bindEvents()
    home_bindings = """    $('#corridorPills').addEventListener('click', (e) => {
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
    });"""

    assert home_bindings in app_js, "Expected home_bindings block in app.js"
    app_patched = app_js.replace(home_bindings, "    /* home bindings moved to initHomeSections() for SPA navigation */")

    trailing = """  renderHero();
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
})();"""
    assert trailing in app_patched, "Expected trailing init block in app.js"
    app_patched = app_patched.replace(
        trailing,
        """  function initHomeSections() {
    clearInterval(state.heroTimer);
    renderHero();
    renderTrending();
    renderCorridors();
    renderCompare();
    renderCatalog();
    renderStats();
    renderFaqs();
    initReveal();
    const pills = $('#corridorPills');
    if (pills) pills.addEventListener('click', (e) => {
      const pill = e.target.closest('.filter-pill');
      if (!pill) return;
      state.corridor = pill.dataset.corridor;
      $('#finderCorridor').value = state.corridor;
      syncCorridorPills();
      renderCatalog();
    });
    const ff = $('#finderForm');
    if (ff) ff.addEventListener('submit', (e) => {
      e.preventDefault();
      state.search = $('#finderSearch').value;
      state.corridor = $('#finderCorridor').value;
      state.status = $('#finderStatus').value;
      state.type = $('#finderType').value;
      syncCorridorPills();
      renderCatalog();
      $('#catalog').scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    const fs = $('#finderSearch');
    if (fs) fs.addEventListener('input', (e) => {
      state.search = e.target.value;
      renderCatalog();
    });
    if (window.__hydrateAssets) window.__hydrateAssets(document.getElementById('main-content'));
  }
  window.__initPrestigeHome = initHomeSections;
  window.__stopHeroTimer = () => clearInterval(state.heroTimer);
  initWaWidget();
  bindEnquirySubmit();
  bindEvents();
  scheduleEnquiryPopups();
})();""",
    )

    router_js = """
(function () {
  const ASSETS = window.__ASSETS__ || {};
  const PAGES = window.__PAGES__ || {};
  const PHONE_DISPLAY = '+91 87997 56026';
  const PHONE_HREF = 'tel:+918799756026';
  const WA_BASE = 'https://wa.me/918799756026?text=';

  // Replace data.js image paths in-place with base64 data URIs
  if (typeof HERO_SLIDES !== 'undefined') {
    HERO_SLIDES.forEach(s => { if (ASSETS[s.image]) s.image = ASSETS[s.image]; });
  }
  if (typeof PROJECTS !== 'undefined') {
    PROJECTS.forEach(p => { if (ASSETS[p.image]) p.image = ASSETS[p.image]; });
  }

  function hydrateAssets(root) {
    (root || document).querySelectorAll('img[data-asset]').forEach(img => {
      const key = img.getAttribute('data-asset');
      if (ASSETS[key]) img.src = ASSETS[key];
    });
  }

  function rewriteLinks(root) {
    (root || document).querySelectorAll('a[href]').forEach(a => {
      if (a.dataset.route) return;
      const href = a.getAttribute('href') || '';
      if (/^(projects|corridors|blogs)\\//.test(href)) {
        const clean = href.split('#')[0];
        a.dataset.route = clean.endsWith('/') ? clean + 'index.html' : clean;
        a.setAttribute('href', '#/' + a.dataset.route);
      }
    });
  }

  window.__hydrateAssets = hydrateAssets;
  window.__rewriteLinks = rewriteLinks;

  function showToast(msg) {
    const t = document.getElementById('toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => t.classList.remove('show'), 2600);
  }

  function bindSubpageWidgets(main) {
    // Smooth jump links inside subpage (e.g. "Gallery (6)" -> #gallery)
    main.querySelectorAll('a[href^="#"]').forEach(a => {
      if (a.dataset.route) return;
      a.addEventListener('click', e => {
        const id = a.getAttribute('href').slice(1);
        const target = id ? document.getElementById(id) : null;
        if (target) {
          e.preventDefault();
          target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      });
    });

    // Inline project enquiry form
    const inlineForm = main.querySelector('#inlineProjectForm');
    if (inlineForm) {
      inlineForm.addEventListener('submit', e => {
        e.preventDefault();
        const name = (inlineForm.querySelector('[name="name"]')?.value || '').trim();
        const phone = (inlineForm.querySelector('[name="phone"]')?.value || '').trim();
        if (!name || phone.replace(/\\D/g, '').length < 10) {
          showToast('Please enter your name and a valid 10-digit mobile number.');
          return;
        }
        const proj = inlineForm.querySelector('[name="project"]')?.value || document.body.dataset.projectName || 'Prestige Group';
        const cfg = inlineForm.querySelector('[name="config"]')?.value || 'Property Enquiry';
        const note = (inlineForm.querySelector('[name="note"]')?.value || '').trim();
        const waText = ["Hi, I'm " + name + " (" + phone + ").", "Project: " + proj, "Requirement: " + cfg, note ? "Note: " + note : ""].filter(Boolean).join("\\n");
        const box = main.querySelector('#inlineFormWrap');
        if (box) {
          box.innerHTML = '<div class="form-success"><div class="form-success-icon">&#10003;</div><h4>Request Prepared</h4><p>Tap below to send your pre-filled enquiry on WhatsApp or call <strong>' + PHONE_DISPLAY + '</strong>.</p><div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;"><a class="btn btn-whatsapp" href="' + WA_BASE + encodeURIComponent(waText) + '" target="_blank" rel="noopener noreferrer">Send on WhatsApp</a><a class="btn btn-primary" href="' + PHONE_HREF + '">Call ' + PHONE_DISPLAY + '</a></div></div>';
        }
      });
    }

    // Static corridor pills on projects/index.html
    const staticPills = main.querySelector('#staticCorridorPills');
    if (staticPills) {
      staticPills.addEventListener('click', e => {
        const pill = e.target.closest('.filter-pill');
        if (!pill) return;
        const target = pill.dataset.corridor;
        staticPills.querySelectorAll('.filter-pill').forEach(b => {
          const active = b === pill;
          b.classList.toggle('active', active);
          b.setAttribute('aria-pressed', String(active));
        });
        let visible = 0;
        main.querySelectorAll('[data-card-corridor]').forEach(card => {
          const show = target === 'all' || card.dataset.cardCorridor === target;
          card.style.display = show ? '' : 'none';
          if (show) visible++;
        });
        const count = main.querySelector('#staticCatalogCount');
        if (count) count.textContent = 'Showing ' + visible + ' projects';
      });
    }

    // FAQ accordions on subpages
    main.querySelectorAll('.faq-trigger').forEach(btn => {
      btn.addEventListener('click', () => {
        const item = btn.closest('.faq-item');
        const panel = item?.querySelector('.faq-panel');
        if (!item || !panel) return;
        const isOpen = item.classList.toggle('open');
        btn.setAttribute('aria-expanded', String(isOpen));
        panel.style.maxHeight = isOpen ? panel.scrollHeight + 'px' : '0px';
      });
    });

    // Reveal animations on subpage
    const reveals = main.querySelectorAll('.reveal');
    reveals.forEach(el => el.classList.add('visible'));
  }

  function updateNavHighlight(route) {
    document.querySelectorAll('#mainNav a[data-route]').forEach(a => {
      const r = a.dataset.route;
      const anc = a.dataset.anchor || '';
      const active =
        (route === 'index.html' && r === 'index.html' && !anc) ||
        (route.startsWith('projects/') && r === 'projects/index.html') ||
        (route.startsWith('corridors/') && r === 'corridors/index.html') ||
        (route.startsWith('blogs/') && r === 'blogs/index.html');
      a.classList.toggle('active', active);
      a.style.color = '';
      a.style.fontWeight = '';
    });
  }

  let currentRoute = '';
  function navigate(route, anchor) {
    const key = PAGES[route] ? route : 'index.html';
    const page = PAGES[key];
    const main = document.getElementById('main-content');
    if (!main || !page) return;

    const sameHome = key === 'index.html' && currentRoute === 'index.html';
    if (!sameHome) {
      main.innerHTML = page.html;
      document.title = page.title;
      if (page.project) document.body.dataset.projectName = page.project;
      else delete document.body.dataset.projectName;

      hydrateAssets(main);
      rewriteLinks(main);

      if (key === 'index.html' && window.__initPrestigeHome) {
        window.__initPrestigeHome();
      } else {
        if (window.__stopHeroTimer) window.__stopHeroTimer();
        bindSubpageWidgets(main);
      }
      currentRoute = key;
    }

    updateNavHighlight(key);

    // Close mobile menu if open
    const nav = document.getElementById('mainNav');
    const toggle = document.getElementById('menuToggle');
    if (nav) nav.classList.remove('open');
    if (toggle) toggle.setAttribute('aria-expanded', 'false');

    if (anchor) {
      setTimeout(() => {
        const target = document.getElementById(anchor);
        if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        else window.scrollTo(0, 0);
      }, 60);
    } else {
      window.scrollTo({ top: 0, behavior: 'auto' });
    }
  }

  // Fullscreen Project Gallery Lightbox (single-file bundle)
  const lb = document.getElementById('galleryLightbox');
  const lbImg = document.getElementById('lbImg');
  const lbCaption = document.getElementById('lbCaption');
  const lbCounter = document.getElementById('lbCounter');
  let lbItems = [];
  let lbIdx = 0;

  function renderLb() {
    if (!lbItems.length || !lbImg) return;
    lbImg.src = lbItems[lbIdx].src;
    lbImg.alt = lbItems[lbIdx].cap;
    if (lbCaption) lbCaption.textContent = lbItems[lbIdx].cap;
    if (lbCounter) lbCounter.textContent = (lbIdx + 1) + ' / ' + lbItems.length;
  }

  function closeLb() {
    if (!lb) return;
    lb.classList.remove('open');
    lb.setAttribute('aria-hidden', 'true');
    if (!document.querySelectorAll('.modal-backdrop.open').length) document.body.style.overflow = '';
  }

  function stepLb(delta) {
    if (!lbItems.length) return;
    lbIdx = (lbIdx + delta + lbItems.length) % lbItems.length;
    renderLb();
  }

  document.getElementById('lbClose')?.addEventListener('click', closeLb);
  document.getElementById('lbPrev')?.addEventListener('click', () => stepLb(-1));
  document.getElementById('lbNext')?.addEventListener('click', () => stepLb(1));
  lb?.addEventListener('click', e => { if (e.target === lb) closeLb(); });

  document.addEventListener('keydown', e => {
    if (lb?.classList.contains('open')) {
      if (e.key === 'Escape') closeLb();
      if (e.key === 'ArrowRight') stepLb(1);
      if (e.key === 'ArrowLeft') stepLb(-1);
    }
  });

  // Intercept gallery tiles & ALL internal routed clicks cleanly
  document.addEventListener('click', e => {
    const gTile = e.target.closest('.gallery-tile');
    if (gTile && lb) {
      const group = gTile.closest('[data-gallery-group]');
      if (group) {
        lbItems = Array.from(group.querySelectorAll('.gallery-tile')).map(t => ({
          src: t.querySelector('img')?.currentSrc || t.querySelector('img')?.src || '',
          cap: t.dataset.galleryCap || ''
        }));
        lbIdx = Number(gTile.dataset.galleryIdx || 0);
        renderLb();
        lb.classList.add('open');
        lb.setAttribute('aria-hidden', 'false');
        document.body.style.overflow = 'hidden';
      }
      return;
    }

    const link = e.target.closest('a[href]');
    if (!link) return;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (link.dataset.route) {
      e.preventDefault();
      navigate(link.dataset.route, link.dataset.anchor || '');
      return;
    }
    const rawHref = link.getAttribute('href') || '';
    if (/^(projects|corridors|blogs)\\//.test(rawHref) || rawHref === 'index.html' || rawHref.startsWith('index.html#')) {
      e.preventDefault();
      const parts = rawHref.split('#');
      const clean = parts[0].endsWith('/') ? parts[0] + 'index.html' : (parts[0] || 'index.html');
      navigate(clean, parts[1] || '');
    }
  });

  // Initial hydrate for header/footer and boot Home
  hydrateAssets(document);
  rewriteLinks(document);
  navigate('index.html', '');
})();
"""

    final_html = f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
{head_inner}
  <style>
{styles_css}
  </style>
</head>
<body>
{body_shell}
  <script>
window.__ASSETS__ = {safe_json(assets_map)};
window.__PAGES__ = {safe_json(pages_payload)};
  </script>
  <script>
{data_js}
  </script>
  <script>
{app_patched}
  </script>
  <script>
{router_js}
  </script>
</body>
</html>
"""

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write(final_html)

    size_mb = os.path.getsize(OUT_FILE) / (1024 * 1024)
    print(f"DONE -> {OUT_FILE} ({size_mb:.2f} MB)")

if __name__ == "__main__":
    main()
