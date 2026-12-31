# Developer Handover Guide — Prestige Group Multi-Page Website

This package contains the complete static multi-page production source, single-source-of-truth dataset, assets, generator script, SEO files, and shareable preview build.

---

## 1. Folder Structure

```text
prestige-showcase-preview/
├── index.html                  # Homepage (Hero, Finder, Featured, Corridors, Compare, Catalog, Stats, Blogs, FAQs)
├── projects/
│   ├── index.html              # Filterable all-projects directory
│   └── <slug>/index.html       # 16 standalone project pages (specs, 3-para editorial, 6-photo gallery + lightbox, FAQs, inline form)
├── corridors/
│   └── index.html              # Standalone growth corridors page (Sec 150, NH-24, Gurugram + FAQs)
├── blogs/
│   ├── index.html              # Blog listing page
│   └── <slug>/index.html       # 3 standalone SEO blog articles (BlogPosting JSON-LD)
├── assets/                     # 25 optimized assets (23 JPG photos/renders + 2 SVG logos)
├── styles.css                  # Complete design system, responsive rules, modals, gallery & lightbox
├── data.js                     # Single source of truth for projects, hero slides, corridors, stats & FAQs
├── app.js                      # Homepage interactive engine (hero carousel, filters, compare, popup, WhatsApp)
├── shared.js                   # Subpage engine (header menu, WhatsApp mini-popup, enquiry popup, gallery lightbox, FAQ accordion)
├── build_pages.py              # Rebuilds all 23 HTML pages + sitemap.xml + robots.txt from data.js
├── build_shareable.py          # Bundles entire 23-page site into a single offline HTML preview file
├── sitemap.xml                 # All 23 URLs (update domain before going live)
├── robots.txt                  # Crawler directives + sitemap pointer
├── DESIGN.md                   # Original design tokens & architecture notes
└── DEVELOPER_HANDOFF.md        # This document
```

---

## 2. Quick Rebuild Commands

Requires Python 3 and Node.js (used only to evaluate `data.js` inside `build_pages.py`):

```bash
# 1. Rebuild all 23 static HTML pages, sitemap.xml & robots.txt
python3 build_pages.py

# 2. Optional: rebuild the single offline shareable preview HTML (requires Pillow)
python3 build_shareable.py

# 3. Preview locally
python3 -m http.server 8791 --bind 127.0.0.1
```

> **Tip:** Edit data inside `data.js` (`PROJECTS`, `HERO_SLIDES`, `CORRIDOR_NODES`, `LEGACY_STATS`, `FAQS`) and project editorial write-ups / blog articles inside `build_pages.py` (`PROJECT_EDITORIALS`, `BLOGS`). Never edit generated `.html` files directly if you plan to re-run `build_pages.py`.

---

## 3. Pre-Launch Production Checklist

### A. Domain, SEO & Canonical URLs
1. Open `build_pages.py` and replace `BASE_URL_PLACEHOLDER = "https://prestigeprojectindia.com"` with the live HTTPS domain (without trailing slash).
2. Add `<link rel="canonical" href="..." />` and `<meta property="og:url" content="..." />` inside `head_html()` in `build_pages.py`.
3. Change image paths inside `og:image` / `twitter:image` and JSON-LD `BlogPosting.image` to absolute HTTPS URLs (`https://your-domain.com/assets/...`).
4. Run `python3 build_pages.py` so `sitemap.xml`, `robots.txt`, JSON-LD `BreadcrumbList`/`ItemList`, and all 23 pages update automatically.
5. Submit `https://your-domain.com/sitemap.xml` in Google Search Console and verify structured data with Rich Results Test.

### B. Lead Capture / Backend Integration
- Currently, **all enquiry forms** (`#enquiryForm` vertical-rectangle chip popup and `#inlineProjectForm` project sidebar form) validate name + 10-digit phone client-side and construct a pre-filled WhatsApp link (`+91 87997 56026`).
- Connect form submissions in `app.js` (`bindEnquirySubmit()`) and `shared.js` (`bindForm()`) to your CRM webhook / API endpoint (e.g., LeadSquared, Zoho, Google Sheets webhook, or Node/PHP backend) **with server-side validation, spam protection / rate limiting**, and retain the WhatsApp redirect as a convenient post-submit action.
- **Contact config:** Currently configured exclusively for `+91 87997 56026` (zero email address, zero office address).
- **Popup cadence:** `#enquiryModal` opens at `5000ms` after load and recurs every `90000ms` (90s) until submitted or suppressed by an open modal / WhatsApp popup. Adjust `setTimeout` / `setInterval` in `app.js` (`scheduleEnquiryPopups()`) and `shared.js` (`triggerPopup()`) if needed.

### C. Legal, RERA & Asset Compliance
- Keep the transparent **independent information website** footer disclaimer intact (and add your authorized Channel Partner / RERA Agent Registration ID if applicable).
- Confirm written trademark authorization for `assets/prestige-logo.svg` and `assets/prestige-logo-light.svg` prior to live public launch.
- Real openly licensed photographs (Wikimedia Commons) are included for completed Prestige landmarks and Indian urban corridors; retain the required CC BY-SA attributions below or swap with developer-licensed photography prior to commercial launch.
- Re-verify all active state RERA numbers directly against official portals (`up-rera.in`, HARERA, K-RERA, MahaRERA, TG-RERA, TNRERA, Goa RERA) before launch.

#### Wikimedia Commons Open-License Photography Used
| Local Asset | Wikimedia Commons Source | License |
|---|---|---|
| `hero-sec150.jpg`, `proj-bengaluru.jpg` | `File:Prestige Shantiniketan In Whitefield Main Road.jpg` | CC BY-SA 4.0 |
| `hero-indirapuram.jpg`, `proj-noida-metro.jpg` | `File:Noida Sector 50 75 Skyline.jpg` | CC0 |
| `corridor-aerial.jpg` | `File:Greaternoida expressway Q2.jpg` | CC BY-SA 2.0 |
| `proj-commercial.jpg` | `File:Prestige Trade Tower Bangalore.jpg` | CC BY-SA 4.0 |
| `proj-ubcity.jpg` | `File:Canberra Tower UB City Bangalore.jpg` | CC BY-SA 4.0 |
| `proj-kingfisher.jpg` | `File:Kingfisher Towers Bangalore.jpg` | CC BY-SA 4.0 |
| `proj-forum.jpg` | `File:The-Forum-Mall-BLR-1.jpg` | CC BY-SA 4.0 |
| `proj-mumbai.jpg` | `File:Marine Drive mumbai.jpg` | CC BY-SA 4.0 |
| `proj-hyderabad.jpg` | `File:Kotha Cheruvu (Kokapet Lake) - Aerial View, Hyderabad.jpg` | CC0 |
| `proj-hyderabad-cyber.jpg` | `File:Cyber Towers Madhapur Hyderabad.jpg` | Public domain |
| `proj-chennai.jpg` | `File:New Chennai Skyline.jpg` | CC BY-SA 4.0 |
| `proj-goa.jpg` | `File:Butterflybeach.jpg` | CC BY-SA 4.0 |
| `proj-skyline-aerial.jpg` | `File:Noida Sector 7X Skyline.jpg` | CC0 |

Illustrative architectural renders retained where no matching CC photo exists: `proj-bougainvillea.jpg`, `proj-oakwood.jpg`, `proj-mulberry.jpg`, `proj-mayflower.jpg`, `proj-gurugram.jpg`, `gallery-living.jpg`, `gallery-lobby.jpg`, `gallery-balcony.jpg`.

### D. Performance, Hosting & Cache Busting
- Deploy as static files on Netlify, Vercel, Cloudflare Pages, Nginx, or S3 + CloudFront.
- Enable **HTTPS**, **Brotli/Gzip**, clean directory routing (`/projects/<slug>/` serving `index.html`), and immutable caching for `assets/` (`max-age=31536000`).
- Current cache-bust query tag is `?v=20261231b` on `styles.css`, `data.js`, `app.js`, and `shared.js` — bump it in `build_pages.py` whenever deploying CSS/JS updates.
- Optionally self-host `Cormorant Garamond` and `Plus Jakarta Sans` (`.woff2`) to remove the external Google Fonts round-trip.
- Keep `width`, `height`, `alt`, `fetchpriority="high"` (hero), and `loading="lazy" decoding="async"` (below-fold images) intact for strong Core Web Vitals (LCP/CLS).

---

## 4. Key UI/UX Features Included
- **Header:** Minimal 5-link nav (`Home`, `Projects`, `Corridors`, `Blogs`, `Compare`), borderless phone link, crisp rectangular `Enquire` button, mobile hamburger drawer with direct call button.
- **Hero Carousel:** Crisp full-bleed slides with strictly **1 `<h1>`** on Slide 0 (static HTML pre-render for SEO/LCP).
- **Search & Filters:** Dedicated non-overlapping `.finder-band` + wrapped mobile-friendly filter pills.
- **NCR Compare:** Fixed 4-column table on desktop; zero-clipping stacked attribute cards on mobile/tablet (`<= 980px`).
- **Project Pages (16):** Breadcrumb, hero with `Gallery (6)` jump pill, Snapshot grid with copyable RERA IDs, **3-paragraph editorial write-up**, Highlights, **6-photo Gallery + Fullscreen Lightbox** (`‹/›`, keyboard `ArrowLeft`/`ArrowRight`/`Escape`), Connectivity, **project-specific FAQ accordion**, sticky inline form, and related projects.
- **Blogs (3):** Narrow readable measure (`max-width: 820px`), `Key Takeaways`, structured `<h2>` prose, `BlogPosting` JSON-LD, and related project cards.
- **Floating WhatsApp Mini-Popup:** Raised round green FAB (`bottom: 52px` desktop / `44px + safe-area` mobile) opening a compact `292px` card with 3 quick-reply chips (`Price & Plan`, `RERA Info`, `Site Visit`) and pill input.
- **Vertical Rectangle Enquiry Popup:** `360px` wide, zero scrolling, zero bulky `<select>` dropdown — auto-detects project page context or offers compact `Configuration` and `City` chip selectors.

---

## 5. Design Tokens (`styles.css`)
- **Surfaces:** Warm Ivory `#FAF8F4` · Soft Stone `#F1EDE5` · White `#FFFFFF`
- **Dark Anchors:** Botanical Obsidian `#121A17` · Footer `#0D1311`
- **Accents:** Antique Bronze `#B08D57` · Dark Bronze `#8F6F3F` · Gold Highlight `#E7CCA0`
- **Typography:** `Cormorant Garamond` (Display Headings) · `Plus Jakarta Sans` (UI, Body, Tabular Lining Numerals)
- **Status Pills:** Registered `#184E37` · Pre-Launch `#7A4A10`
