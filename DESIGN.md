# Prestige NCR & Expressway Property Guide — Preview Design Spec

## Intent & Why
Build an upgraded, original, copyright-safe **interactive website preview** inspired by the structural polish and editorial rhythm of luxury real estate developer portals like `prestigeconstructions.com`, tailored as an **independent property guide** (same model as `eldecogrp.com`). The preview leads with **Delhi NCR — specifically Noida, Noida–Greater Noida Expressway, Yamuna Expressway / Eastern Peripheral connectivity, and NH-24 / Indirapuram** — before showcasing Prestige Group's broader Pan-India portfolio.

## Goals
- Lead homepage & Projects catalog with **Noida Expressway / Indirapuram (NH-24) / Delhi NCR** projects first, followed by Gurugram and Pan-India flagships (Bengaluru, Mumbai, Hyderabad, Chennai, Goa, Kochi).
- Deliver a **redesigned, upgraded UI/UX** (original code, layout, palette, typography, and bespoke generated architectural imagery — zero verbatim copying of `prestigeconstructions.com` source, copy, or copyrighted images).
- Improve real UX weaknesses of typical corporate developer sites: faster corridor-first discovery, visible UP-RERA verification badges, clear pre-launch vs registered status labels, side-by-side NCR project comparison, and instant popup lead capture pre-filled with the selected project.
- Include **only** `+91 87997 56026` as the contact point (Call, WhatsApp, popup form).

## Non-Goals & Anti-Goals
- No verbatim cloning of `prestigeconstructions.com` code, copyrighted photography, or official corporate identity.
- No email address anywhere on the site.
- No office/street address anywhere on the site.
- No mention of "Ninewall Realty" anywhere on the site.
- No hallucinated project names, unverified RERA IDs, or fake launches on Yamuna Expressway / Greater Noida.
- No backend server, CMS, or multi-page build step required for this preview (runs as a standalone HTML/CSS/JS preview).

## Constraints & Compliance
- **Independent Guide Disclaimer:** Clearly display (in footer, popup form, and slim top/info note) that this is an **independent property guide**, not the official corporate website of Prestige Estates Projects Ltd.
- **RERA Honesty:** Exact UP-RERA numbers shown only for verified registered phases (`Oakwood`, `Mulberry`, `Mayflower` @ The Prestige City Indirapuram). Upcoming/pre-launch parcels (`Sector 150 Noida`, `Sector 92`, `Sector 109`) explicitly show `Pre-Launch / RERA Pending — Verify on UP-RERA / HARERA`.
- **Single Contact Channel:** `+91 87997 56026` (tel + WhatsApp links). No email, no address, no "Ninewall Realty" brand string.

## Approaches Considered
1. **Standalone HTML/CSS/JS Interactive Preview (Chosen):** Single folder (`/Users/amanmishra/.gemini/antigravity/scratch/prestige-showcase-preview/`) with `index.html`, `styles.css`, `app.js`, and local bespoke architectural visuals in `assets/`. Zero setup, opens directly in any browser, easy to share and iterate step-by-step.
2. **React + Vite Multi-Page App:** Modular routes per project (`/projects/sector-150`), ideal for later production SEO rollout, but heavier for rapid preview iteration.

## Redesigned Visual System (Step-1 Theme Change)
- **Palette (distinct from Prestige's classic navy/gold):**
  - Primary Surface: Warm Alabaster Ivory `#FAF8F4`
  - Secondary Surface: Soft Stone `#F1EDE5`
  - Anchor / Dark Editorial Bands: Deep Botanical Obsidian `#121A17`
  - Accent: Brushed Antique Bronze `#B08D57` (hover `#947340`)
  - Body Ink: Charcoal `#1E2421` / Muted `#5C6560`
  - Status Pills: Registered `#1F5E43` (emerald) · Pre-Launch `#8A5A1A` (amber)
- **Typography:**
  - Display Serif: `Cormorant Garamond` (luxury architectural editorial voice)
  - UI & Body Sans: `Plus Jakarta Sans` (clean readability, crisp tabular numbers for prices/areas/RERA IDs)

## Homepage & UX Structure (Inspired Flow + Upgrades)
1. **Sticky Minimal Header:** Monogram + "Prestige Guide NCR" · Nav (`Expressway`, `Projects`, `Corridors`, `Legacy`, `Insights`) · Compact `+91 87997 56026` Call pill + `Enquire` button (opens popup).
2. **Full-Bleed Editorial Hero Carousel:** Spotlight on **Prestige Bougainvillea Gardens (Sector 150, Noida Expressway)**, **The Prestige City Indirapuram (NH-24)**, and **Delhi NCR Expressway Expansion**.
3. **Floating Smart Property Finder Bar:** Filter instantly by Corridor (`All`, `Noida / Expressway`, `NH-24 / Indirapuram`, `Gurugram`, `Pan-India`), Type (`Residential`, `Township`, `Commercial / Retail`), Status (`Registered`, `Pre-Launch`), and Config (`2 BHK`, `3 BHK`, `4+ BHK`).
4. **Top Trending — Noida, Expressway & NCR First:** Elevated showcase cards strictly ordered so **Sector 150 Noida**, **Indirapuram (Oakwood, Mulberry, Mayflower, Forum Mall)**, and **Gurugram (Sector 92, Sector 109)** appear FIRST. Each card shows status badge, indicative price/on-request tag, RERA status, config, `View Details` (opens rich modal with floor-plan placeholder request, highlights & connectivity), and `Get Price Sheet` (opens pre-filled popup).
5. **Expressway Corridor Intelligence Section:** Clean visual corridor strip showing drive connectivity across **Noida–Greater Noida Expressway → Sector 150 → Aqua Line (Sec 148) → Yamuna Expressway / Jewar Airport → Eastern Peripheral Expressway (NH-24 link)** — plus an honest **Early Launch Alert** signup for upcoming Greater Noida & Yamuna Expressway parcels (no fake projects).
6. **NCR Side-by-Side Comparison Tool (Upgrade over official site):** Interactive checkbox comparison of up to 3 NCR projects (Land area, RERA status, Configs, Indicative price, Possession/Status, Expressway link).
7. **Complete Portfolio Explorer (NCR First → Pan-India Below):** Filterable catalog displaying NCR projects first, followed by **Bengaluru** (`Raintree Park`, `Evergreen`, `Lavender Fields`), **Mumbai** (`The Prestige City Mulund`, `Ocean Towers`), **Hyderabad** (`The Prestige City Hyderabad`, `Clairemont`), and **Vertical Highlights** (Commercial Tech Parks, Forum Retail, Hospitality).
8. **Corporate Legacy & Track Record Band (Dark Obsidian):** `1986` Heritage · `320+` Completed Projects · `220M+` Sq. Ft. Delivered · `13+` Cities · `CRISIL DA1+` Rated (verified facts only).
9. **Buyer Guides / Insights (Interactive Drawer):** Practical articles (Sector 150 Sports City & Expressway Outlook, Checking UP-RERA Before Booking, Indirapuram NH-24 Township Breakdown).
10. **Clean Minimal Footer:** Quick project links, Call/WhatsApp `+91 87997 56026`, zero email, zero office address, zero "Ninewall Realty", and clear **Independent Property Guide Disclaimer**.
11. **Persistent Conversion UX:**
    - Floating mobile/desktop Call + WhatsApp dock (`+91 87997 56026`).
    - **Global Popup Inquiry Modal** (auto-contextualized with clicked project + optional auto-open toggle once after scrolling/delay, respectful close button, client-side validation, instant confirmation + one-tap WhatsApp message builder containing the user's selected project & requirements).

## Left to the Builder
- Bespoke generated architectural hero/project visuals saved under `assets/` (no hotlinked/copied images from `prestigeconstructions.com`).
- Smooth scroll-reveal motion, accessible keyboard focus/ESC handling on all modals, and responsive mobile QA.
