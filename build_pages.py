#!/usr/bin/env python3
"""
Static multi-page SEO generator for Prestige Guide NCR.
Reads single-source data directly from data.js via Node and outputs:
  - index.html
  - projects/index.html
  - projects/<slug>/index.html   (16 individual project pages w/ tailored FAQs)
  - blogs/index.html
  - blogs/<slug>/index.html      (3 individual SEO blog articles)
  - sitemap.xml & robots.txt
"""
import html
import json
import os
import subprocess
import sys
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blog_bougainvillea import BLOG as _BOUGAINVILLEA_BLOG

ROOT = os.path.dirname(os.path.abspath(__file__))
PHONE_DISPLAY = "+91 87997 56026"
PHONE_HREF = "tel:+918799756026"
WA_BASE = "https://wa.me/918799756026?text="
BASE_URL = "https://prestigeprojectindia.com"
BASE_URL_PLACEHOLDER = BASE_URL  # legacy alias used in schema builders
SITE_NAME = "Prestige Project India"
LASTMOD = "2027-01-02"
ASSET_VER = "20270102"
GTM_ID = "GTM-NCK9SJ9H"
GTM_NOSCRIPT = f'  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'

# Load data directly from data.js (single source of truth)
NODE_SCRIPT = r"""
const fs = require('fs');
const vm = require('vm');
const code = fs.readFileSync('data.js', 'utf8');
const sandbox = {};
vm.runInNewContext(code + '\n;__EXPORT = { CONTACT, HERO_SLIDES, PROJECTS, CORRIDOR_NODES, LEGACY_STATS, INSIGHTS, FAQS };', sandbox);
process.stdout.write(JSON.stringify(sandbox.__EXPORT));
"""

raw = subprocess.check_output(["node", "-e", NODE_SCRIPT], cwd=ROOT, text=True)
DATA = json.loads(raw)
PROJECTS = DATA["PROJECTS"]
LEGACY_STATS = DATA["LEGACY_STATS"]
FAQS = DATA["FAQS"]

# Cohesive Lucide-style inline SVG icons (1.8px stroke, zero emojis)
ICONS = {
    "phone": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/></svg>',
    "pin": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',
    "layers": '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "tag": '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12M6 8h12M6 13l8.5 8M6 13h3a4.5 4.5 0 0 0 0-9"/></svg>',
    "area": '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/></svg>',
    "calendar": '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
    "shield_ok": '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>',
    "clock": '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "compass": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg>',
    "building": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M12 6h.01M12 10h.01M16 10h.01M8 10h.01M12 14h.01M16 14h.01M8 14h.01"/></svg>',
    "award": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/></svg>',
    "wa": '<svg width="29" height="29" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.49 0 .14 5.35.14 11.92c0 2.1.55 4.15 1.6 5.96L0 24l6.29-1.65a11.9 11.9 0 0 0 5.77 1.47h.01c6.57 0 11.92-5.35 11.92-11.92 0-3.18-1.24-6.18-3.47-8.42zM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.73.98 1-3.64-.23-.37a9.87 9.87 0 0 1-1.51-5.26c0-5.45 4.44-9.89 9.89-9.89 2.64 0 5.12 1.03 6.99 2.9a9.82 9.82 0 0 1 2.9 7c0 5.45-4.44 9.87-9.91 9.87zm5.42-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.08c.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.12-.27-.2-.57-.35z"/></svg>',
    "wa_sm": '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.49 0 .14 5.35.14 11.92c0 2.1.55 4.15 1.6 5.96L0 24l6.29-1.65a11.9 11.9 0 0 0 5.77 1.47h.01c6.57 0 11.92-5.35 11.92-11.92 0-3.18-1.24-6.18-3.47-8.42zM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.73.98 1-3.64-.23-.37a9.87 9.87 0 0 1-1.51-5.26c0-5.45 4.44-9.89 9.89-9.89 2.64 0 5.12 1.03 6.99 2.9a9.82 9.82 0 0 1 2.9 7c0 5.45-4.44 9.87-9.91 9.87zm5.42-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.08c.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.12-.27-.2-.57-.35z"/></svg>',
    "menu": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>',
    "logo": '<svg width="26" height="26" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M16 3L27 9.5V22.5L16 29L5 22.5V9.5L16 3Z" stroke="#E7CCA0" stroke-width="1.35" stroke-opacity="0.86"/><text x="16" y="17.5" text-anchor="middle" dominant-baseline="middle" font-family="Cormorant Garamond, Georgia, serif" font-size="16" font-weight="700" fill="#E7CCA0">P</text></svg>',
    "image": '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg>',
    "expand": '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/></svg>',
}

def build_project_gallery(p):
    """Returns 6 distinct gallery items blending real CC-licensed Prestige/city photos & staging renders."""
    primary = (p["image"], f"{p['shortName']} — Overview")
    if p["type"] == "commercial":
        pool = [
            ("assets/proj-commercial.jpg", "Commercial tower — illustrative view"),
            ("assets/proj-ubcity.jpg", "UB City, Bengaluru — Prestige commercial landmark"),
            ("assets/proj-forum.jpg", "Forum retail — illustrative view"),
            ("assets/proj-kingfisher.jpg", "Luxury tower elevation — illustrative view"),
            ("assets/proj-noida-metro.jpg", "Metro & urban corridor — illustrative view"),
            ("assets/gallery-lobby.jpg", "Arrival lobby — illustrative view"),
        ]
    elif p["type"] == "township":
        pool = [
            ("assets/proj-bengaluru.jpg", "Township landscaping — illustrative view"),
            ("assets/proj-kingfisher.jpg", "Tower facade — illustrative view"),
            ("assets/proj-forum.jpg", "Retail ecosystem — illustrative view"),
            ("assets/proj-noida-metro.jpg", "High-rise & metro — illustrative view"),
            ("assets/gallery-living.jpg", "Living & dining — illustrative view"),
            ("assets/gallery-balcony.jpg", "Private deck — illustrative view"),
        ]
    else:
        pool = [
            ("assets/proj-bengaluru.jpg", "Township landscaping — illustrative view"),
            ("assets/proj-kingfisher.jpg", "Tower elevation — illustrative view"),
            ("assets/proj-skyline-aerial.jpg", "Evening skyline — illustrative view"),
            ("assets/proj-noida-metro.jpg", "Metro connectivity — illustrative view"),
            ("assets/gallery-living.jpg", "Living & dining — illustrative view"),
            ("assets/gallery-balcony.jpg", "Balcony & green views — illustrative view"),
        ]
    items = [primary]
    seen = {primary[0]}
    for img_path, cap in pool:
        if img_path not in seen:
            items.append((img_path, cap))
            seen.add(img_path)
        if len(items) == 6:
            break
    return items

PROJECT_EDITORIALS = {
    "prestige-bougainvillea-gardens": {
        "paragraphs": [
            "Planned across approximately 15 acres inside Noida's greenest low-density residential belt, Prestige Bougainvillea Gardens marks Prestige Group's signature debut along the Noida–Greater Noida Expressway. Envisioned as a serene urban sanctuary amidst Sector 150's sports-city master plan, the community brings contemporary architectural discipline together with expansive open landscapes, shaded pedestrian promenades, and calm water-court plazas.",
            "Residences are expected to span well-proportioned 2, 3, and 4 BHK formats tailored for families that value cross-ventilation, abundant daylight, and generous private balconies overlooking lush sector greens. Thoughtfully separated vehicular movement keeps podium lawns, children's play zones, and wellness walkways tranquil for everyday living, supported by a signature clubhouse envisioned for fitness, indoor recreation, and social gatherings.",
            "Connectivity defines the long-term appeal of Sector 150: direct access to the Noida–Greater Noida Expressway links smoothly toward Central Noida, the DND Flyway into South Delhi, and the Aqua Line Metro station at Sector 148, while the southward axis connects straight onto the Yamuna Expressway and Noida International Airport (Jewar). As a pre-launch pipeline development, prospective buyers should always verify the active UP-RERA registration number, official floor plans, and unit-wise cost sheets prior to any formal booking."
        ],
        "gallery_intro": "Explore illustrative glimpses of the architectural language, arrival lobbies, residence living suites, private sunset balconies, clubhouse decks, and landscaped podium courts envisaged for Sector 150."
    },
    "oakwood-prestige-city": {
        "paragraphs": [
            "Oakwood forms a cornerstone residential cluster within The Prestige City, Indirapuram — a landmark 62.5+ acre integrated mixed-use township positioned right along the Delhi–Meerut Expressway (NH-24). Designed for multi-generational families seeking full-scale township convenience without sacrificing refined urban calm, Oakwood blends tall, elegantly articulated residential towers with layered green courts and generous sky views.",
            "Homes across 2, 3, and 4 BHK configurations (alongside select villa-inspired layouts) prioritize spacious living-dining volumes, functional utility zones, and wide viewing decks calibrated for natural light and airflow. Master-planned landscape zones by Cracknell complement modern architectural massing, bringing jogging loops, sports lawns, quiet reading pavilions, and dedicated cluster clubhouse spaces steps from every tower lobby.",
            "For daily commuters, NH-24 provides rapid access to Noida Electronic City (Sector 62/63), Vaishali, Anand Vihar, and Central Delhi, while the nearby Eastern Peripheral Expressway simplifies regional NCR travel. Backed by active UP-RERA registration (UPRERAPRJ986134/04/2025) with a proposed completion timeline of November 2029, buyers can independently inspect statutory filings on up-rera.in before finalizing their home."
        ],
        "gallery_intro": "Preview the travertine arrival courts, contemporary high-rise elevations, sunlit living suites, clubhouse pool decks, and expansive landscaped greens reflecting Oakwood's township lifestyle."
    },
    "mulberry-prestige-city": {
        "paragraphs": [
            "Set gracefully within the 62.5+ acre master plan of The Prestige City, Indirapuram, Mulberry is conceived around botanical serenity and resort-inspired podium living. Rather than treating greenery as an afterthought, the cluster organizes its towers around expansive central gardens, serene water mirrors, shaded seating alcoves, and vehicle-free walkways designed for safe family movement.",
            "Offering thoughtfully planned 2, 3, and 4 BHK luxury residences, Mulberry balances functional everyday ergonomics with elevated finish sensibilities. Wide glass apertures frame uninterrupted views of the landscaped heart of the township, while the dedicated clubhouse ecosystem brings swimming decks, wellness lounges, fitness studios, and social banquet spaces into one cohesive community hub.",
            "Positioned along NH-24 near Indirapuram Extension and Siddharth Vihar, Mulberry connects effortlessly with Noida Sector 62 IT corridors, metro links, schools, healthcare, and the planned high-street retail zone inside the township itself. Carrying active UP-RERA registration (UPRERAPRJ470993/04/2025) with proposed completion in November 2029, all project disclosures remain verifiable directly on the official UP-RERA portal."
        ],
        "gallery_intro": "Browse illustrative architectural frames highlighting Mulberry's resort-style pool decks, planted terraces, sunlit living interiors, grand lobbies, and tranquil garden walkways."
    },
    "mayflower-prestige-city": {
        "paragraphs": [
            "Mayflower represents the flagship ultra-luxury tier within The Prestige City, Indirapuram — curated for discerning homeowners stepping up to larger, more private residences inside a gated 62.5+ acre township. Elevated in both scale and finish, the cluster brings generous 3, 4, and 5 BHK apartments alongside exclusive duplexes, penthouses, and boutique sky villaments.",
            "From double-height glazed arrival lobbies accented with warm stone and antique-bronze detailing to expansive wrap-around terraces designed for outdoor entertaining, every architectural gesture reinforces privacy and understated sophistication. Private-feel club lounges, wellness suites, and elevated recreation zones give residents a resort-caliber sanctuary above the city skyline.",
            "With direct frontage access to NH-24 (Delhi–Meerut Expressway), residents reach Noida Electronic City, East Delhi business hubs, and the Eastern Peripheral Expressway smoothly. Mayflower is registered under UP-RERA (UPRERAPRJ430385/07/2025) with proposed completion targeted for November 2029; request the official tower-wise inventory and payment schedule to compare available sky layouts."
        ],
        "gallery_intro": "Step inside Mayflower's ultra-luxury design mood — twilight glass facades, sculpted arrival lobbies, expansive living lounges, private balconies, and elevated evening ambiance."
    },
    "forum-mall-prestige-city": {
        "paragraphs": [
            "Planned as the vibrant commercial and lifestyle heart of The Prestige City, Indirapuram, Forum Retail draws on Prestige Group's decades-long expertise in building landmark Indian malls and high-street destinations. Designed around open-air pedestrian boulevards, glazed multi-level atriums, and shaded dining terraces, the retail district is envisaged to serve both township residents and wider NH-24 catchments.",
            "Its integrated positioning ensures built-in daily footfall from thousands of resident families across Oakwood, Mulberry, Mayflower, and neighboring Indirapuram and Siddharth Vihar communities. Flexible retail planning accommodates anchor fashion formats, gourmet dining, everyday convenience, cafés, and entertainment zones in a single cohesive destination.",
            "Direct visibility along the Delhi–Meerut Expressway (NH-24) positions the district for seamless regional access from Noida Sector 62, Ghaziabad, and East Delhi. As a planned township component, statutory registrations, leasing matrices, and commercial phase timelines will be released progressively — register your contact details for official release updates."
        ],
        "gallery_intro": "View illustrative retail architecture showcasing triple-height illuminated atriums, open-air stone promenades, landscaped commercial plazas, and contemporary lounge aesthetics."
    },
    "prestige-sector-92": {
        "paragraphs": [
            "Backed by a formally announced Joint Development Agreement covering approximately 17.212 acres (~3 million sq. ft. saleable area), Prestige Sector 92 marks Prestige Group's strategic entry into New Gurgaon. Backed by an estimated GDV of roughly ₹4,200 crore, the project brings South India's CRISIL DA1+ rated execution track record to one of Gurugram's fastest-maturing residential belts.",
            "Preliminary master-planning expectations point toward thoughtfully spaced high-rise residential towers offering contemporary 2, 3, and 4 BHK layouts surrounded by abundant open lawns, community courts, and lifestyle clubhouse facilities tailored to corporate professionals and growing families.",
            "Sector 92 enjoys rapid connectivity to Pataudi Road, Dwarka Expressway, NH-48, and IMT Manesar, putting major employment hubs, schools, and healthcare infrastructure within convenient driving reach. Because this project currently awaits official HARERA registration, no formal allotments or binding bookings should be made until active statutory filings appear publicly."
        ],
        "gallery_intro": "Explore illustrative architectural concepts depicting sleek twin high-rises, sunlit interiors, arrival lobbies, clubhouse amenities, and green expressway buffer surroundings."
    },
    "prestige-sector-109": {
        "paragraphs": [
            "Positioned in the coveted northern stretch of Dwarka Expressway close to the Delhi border, the ~17.14-acre Sector 109 land parcel forms Prestige Group's higher-tier luxury residential pipeline in Gurugram (~₹5,600 crore estimated GDV). The location bridges South-West Delhi, Yashobhoomi convention hub, and Gurugram's fast-rising luxury condominium belt.",
            "Envisaged for discerning end-users and NRIs seeking expansive luxury high-rises, the future master plan is expected to emphasize generous floor plates, refined facade articulation, resort-style landscape buffers, and private resident clubhouses designed for contemporary executive living.",
            "Direct proximity to Dwarka Expressway places Indira Gandhi International Airport (T3), Diplomatic Enclave access, and key Gurugram business districts within short driving times. Official tower plans, unit sizes, and pricing sheets will follow HARERA clearance — register to receive verified release notifications once published."
        ],
        "gallery_intro": "Browse illustrative luxury previews highlighting evening skyline silhouettes, contemporary living spaces, grand travertine lobbies, private decks, and manicured podium greens."
    },
    "prestige-raintree-park": {
        "paragraphs": [
            "Set across approximately 52.5 acres along Whitefield Main Road in East Bengaluru, Prestige Raintree Park exemplifies the developer's integrated mixed-use township philosophy. Seamlessly uniting ultra-spacious residential towers with planned commercial office and retail environments, it offers a complete live-work-leisure address beside Varthur's green and lakeside horizon.",
            "Configured primarily across expansive 3, 4, and 5 BHK residences, the project prioritizes serene lake-facing vistas, cross-ventilated layouts, grand landscaped courtyards, and resort-grade clubhouse facilities serving multi-generational families and senior technology executives.",
            "With effortless access to ITPL, Outer Ring Road IT parks, international schools, and Whitefield Metro corridors, Prestige Raintree Park stands among East Bengaluru's most closely watched flagship communities. Request exact phase-wise K-RERA details, floor plans, and current availability directly by phone."
        ],
        "gallery_intro": "Take a visual tour through tranquil lakeside landscapes, modern residential elevations, travertine lobbies, expansive living rooms, pool decks, and sunset balconies."
    },
    "prestige-evergreen": {
        "paragraphs": [
            "Extending Prestige Group's celebrated East Bengaluru township corridor along Varthur–Whitefield Main Road, Prestige Evergreen delivers modern high-rise residences crafted for urban professionals and families who appreciate greenery, smart space planning, and vibrant community living.",
            "Tower plans are organized to preserve open sightlines, tranquil botanical pockets, pedestrian-friendly recreation lawns, and comprehensive indoor-outdoor clubhouse amenities spanning fitness, wellness, swimming, and co-working lounges.",
            "Its strategic position links smoothly to Whitefield, Marathahalli, Outer Ring Road, and Bengaluru's premier tech campuses, supporting enduring end-user demand and rental resilience. Reach out directly for official phase brochures, K-RERA registration numbers, and unit pricing."
        ],
        "gallery_intro": "Explore illustrative imagery capturing sunlit apartment interiors, lush green courtyards, resort-inspired swimming decks, elegant tower facades, and private balconies."
    },
    "prestige-city-mulund": {
        "paragraphs": [
            "Nestled beside the verdant contours of Yogi Hills and Sanjay Gandhi National Park in Mulund West, The Prestige City, Mulund brings large-format integrated township living to Mumbai's dynamic eastern corridor. Across acclaimed residential clusters including Forest Hills and Bellanza, the community pairs sweeping green hillside panoramas with refined high-rise engineering.",
            "Residences span well-crafted 2, 3, and 4 BHK formats designed around natural airflow, spacious decks, and seamless access to curated lifestyle clubhouses, sports zones, and family gardens tucked safely away from city traffic.",
            "Strong connectivity via LBS Marg, Eastern Express Highway, and Mulund's established retail and education infrastructure makes the township equally compelling for end-users and long-term Mumbai investors. Verify exact tower-wise MahaRERA registrations and phase cost sheets prior to reservation."
        ],
        "gallery_intro": "Browse illustrative architectural frames reflecting hillside skyline views, serene interiors, double-height lobbies, evening tower illumination, and landscaped club decks."
    },
    "prestige-ocean-towers": {
        "paragraphs": [
            "Overlooking the shimmering horizon of the Arabian Sea and Marine Drive promenade in Marine Lines, Prestige Ocean Towers embodies rare South Mumbai ultra-luxury living. Crafted for a select circle of families and global Indians, the development brings monumental vertical architecture to one of India's most storied residential addresses.",
            "Ultra-low-density floor plates prioritize privacy, sweeping dual-aspect coastal panoramas, double-height arrival experiences, bespoke concierge services, and exquisitely curated resident lounges tuned to timeless elegance rather than fleeting trends.",
            "With effortless access to South Mumbai's heritage clubs, business districts, fine dining, and coastal road infrastructure, Prestige Ocean Towers commands enduring generational appeal. Private project briefings and MahaRERA documentation are shared strictly by appointment via phone."
        ],
        "gallery_intro": "View illustrative luxury interiors, expansive sky-deck living rooms, grand marble-and-bronze arrival lobbies, dusk architectural facades, and serene club environments."
    },
    "prestige-city-hyderabad": {
        "paragraphs": [
            "Spread across approximately 64 scenic acres beside Mulagund Lake in Rajendra Nagar, The Prestige City, Hyderabad pairs the vitality of a self-contained township with tranquil waterfront serenity. Blending high-rise luxury apartment towers with exclusive villa enclaves, the master plan creates an enduring address for South Hyderabad.",
            "Thoughtful zoning separates lively retail and club amenities from peaceful residential pockets surrounded by mature greenery, walking trails, sports complexes, and family lawns overlooking the lake.",
            "Direct reach onto the PVNR Expressway ensures smooth commutes to Rajiv Gandhi International Airport and key western tech hubs across Gachibowli and HITEC City. Request exact TG-RERA phase numbers, apartment/villa floor plans, and current price sheets directly."
        ],
        "gallery_intro": "Explore illustrative lakeside living, refined high-rise elevations, spacious family interiors, grand arrival lobbies, pool decks, and lush township gardens."
    },
    "prestige-clairemont": {
        "paragraphs": [
            "Positioned in the rapidly rising Kokapet / Neopolis belt of West Hyderabad, Prestige Clairemont offers contemporary 3 and 4 BHK luxury residences crafted for executives working around the Financial District, Gachibowli, and HITEC City.",
            "Refined modern facades enclose spacious, light-filled apartment layouts complemented by dedicated podium landscapes, active sports courts, swimming pools, and multi-level clubhouse lounges designed for effortless work-life balance.",
            "Seamless access to the Outer Ring Road connects residents cleanly across Hyderabad's airport, schools, hospitals, and corporate campuses. Connect directly by phone or WhatsApp for verified TG-RERA records and latest tower availability."
        ],
        "gallery_intro": "Preview illustrative architectural exteriors, modern travertine living lounges, welcoming arrival lobbies, private sunset decks, and lush podium gardens."
    },
    "prestige-pallavaram-gardens": {
        "paragraphs": [
            "Occupying approximately 21.84 acres along Chennai's strategic 200-feet Pallavaram–Thoraipakkam Radial Road, Prestige Pallavaram Gardens acts as a vital residential bridge connecting the GST Road / Airport belt with the bustling OMR IT corridor.",
            "Offering well-proportioned 2, 3, and 4 BHK gated-community homes, the master plan dedicates generous acreage to landscaped open greens, shaded walking loops, sports amenities, and a comprehensive clubhouse tailored to modern Chennai families.",
            "Close proximity to major tech parks, international schools, healthcare hubs, and Chennai International Airport sustains strong liveability and investment appeal. Request official TNRERA details and current inventory sheets directly on call."
        ],
        "gallery_intro": "Browse illustrative community views covering resort swimming decks, botanical lawns, modern interiors, grand arrival lobbies, and evening residential facades."
    },
    "prestige-sea-scapes": {
        "paragraphs": [
            "Located in Zuarinagar, Sancoale in South Goa, Prestige Sea Scapes spans roughly 3.10 million sq. ft. as a thoughtfully curated coastal leisure township. Organized across distinct themed enclaves — including Beach Gardens, Shimmering Shores, Veranda Bay, Palm Coast, and Bayfront — it captures relaxed coastal living with urban reliability.",
            "Designed as both an inviting holiday residence and a long-horizon lifestyle investment, homes emphasize indoor-outdoor verandas, tropical landscaping, resort-style pools, and gated hospitality-inspired community services.",
            "Convenient proximity to Dabolim Airport and the Zuari corridor ensures smooth connectivity for domestic and NRI homeowners. Request enclave-specific Goa RERA registration numbers, floor plans, and pricing details directly."
        ],
        "gallery_intro": "Take a visual glimpse through tropical pool decks, sunlit living suites, grand lobbies, airy private balconies, evening lighting, and landscaped coastal gardens."
    },
    "prestige-commercial-verticals": {
        "paragraphs": [
            "Beyond residential townships, Prestige Group stands among India's most diversified real estate institutions — shaping Grade-A corporate offices, IT/SEZ business parks, iconic mixed-use precincts such as UB City, retail landmarks under the Forum brand, and luxury hospitality alliances with global icons including Marriott and Conrad.",
            "Each commercial vertical applies the same architectural rigor, infrastructure resilience, and institutional asset management valued by multinational occupiers, retail anchors, and discerning travelers across 13+ Indian cities.",
            "Whether you are tracking future commercial leasing, Forum retail spaces integrated within residential townships, or institutional real estate opportunities, reach out directly by phone for a structured portfolio overview."
        ],
        "gallery_intro": "Explore illustrative commercial and hospitality visuals showcasing triple-height retail atriums, executive lobbies, modern glass skylines, and landscaped civic plazas."
    }
}

BLOGS = [
    {
        "slug": "sector-150-noida-expressway-outlook",
        "tag": "Expressway Guide",
        "date": "2026-12-18",
        "read_time": "4 min read",
        "image": "assets/proj-bougainvillea.jpg",
        "image_alt": "Lush green landscaped towers and gardens representing Sector 150 Noida Expressway",
        "title": "Why Sector 150 Anchors Prestige’s Noida Expressway Debut",
        "seo_title": "Sector 150 Noida Expressway: Prestige Outlook Guide",
        "seo_desc": "Why Sector 150 anchors Prestige Bougainvillea Gardens on Noida–Greater Noida Expressway: sports-city zoning, Aqua Line, Jewar Airport & RERA checks.",
        "excerpt": "Low-density sports-city zoning, Aqua Line Sector 148 connectivity, and the Yamuna–Jewar Airport upside explained objectively.",
        "related_projects": ["prestige-bougainvillea-gardens", "oakwood-prestige-city", "mayflower-prestige-city"],
        "takeaways": [
            "Sector 150 prioritizes 80%+ green/open space planning and underground utilities compared with denser Central Noida pockets.",
            "Prestige Bougainvillea Gardens (~15-acre JV) is tracked as a pre-launch pipeline project — always verify active UP-RERA before allotment.",
            "Strong long-horizon connectivity via Noida–Greater Noida Expressway, Aqua Line Metro (Sec 148), and Yamuna Expressway toward Jewar Airport."
        ],
        "sections": [
            ("Why Buyers Prioritize Sector 150", [
                "Sector 150 sits at the southern edge of the Noida–Greater Noida Expressway, widely recognized for its lower population density, wide landscaped boulevards, and sports-city master plan compared with older high-density sectors.",
                "With direct access toward DND Flyway into South Delhi on one end and the Yamuna Expressway / Noida International Airport (Jewar) axis on the other, the sector attracts both family end-users and multi-year capital-appreciation buyers."
            ]),
            ("Prestige Bougainvillea Gardens: Current Status", [
                "Planned across roughly 15 acres as a joint venture development, Prestige Bougainvillea Gardens marks Prestige Group’s marquee entry directly onto the Noida–Greater Noida Expressway.",
                "Market briefs track configurations spanning 2, 3 & 4 BHK residences (with select smaller formats discussed in early updates). Because it sits in the pre-launch / pipeline window pending active UP-RERA registration display, treat early price bands strictly as indicative."
            ]),
            ("Key Checks Before Committing", [
                "Before placing any binding consideration, confirm three documents in writing: the active UP-RERA registration number on up-rera.in, carpet-area vs. super-area price breakdown (including PLC, parking, 5% GST, and ~7% UP stamp duty), and the construction-linked payment schedule.",
                "If you prefer an immediately UP-RERA registered Prestige address in NCR today, compare Sector 150 side-by-side with The Prestige City Indirapuram (NH-24) phases — Oakwood, Mulberry, and Mayflower."
            ])
        ]
    },
    {
        "slug": "up-rera-verification-checklist-ncr",
        "tag": "Buyer Protection",
        "date": "2026-12-22",
        "read_time": "3 min read",
        "image": "assets/proj-oakwood.jpg",
        "image_alt": "Contemporary limestone residential tower exterior illustrating UP-RERA registered NCR apartments",
        "title": "Verified UP-RERA Checklist Before Booking Any NCR Phase",
        "seo_title": "UP-RERA Checklist for Prestige Projects (2027)",
        "seo_desc": "Verify active UP-RERA numbers for Oakwood, Mulberry & Mayflower at The Prestige City Indirapuram vs pending pre-launch parcels in Noida & Gurugram.",
        "excerpt": "Distinguishing active registered phases like Oakwood, Mulberry & Mayflower from pre-launch pipeline disclosures.",
        "related_projects": ["oakwood-prestige-city", "mulberry-prestige-city", "mayflower-prestige-city"],
        "takeaways": [
            "Oakwood (UPRERAPRJ986134/04/2025), Mulberry (UPRERAPRJ470993/04/2025), and Mayflower (UPRERAPRJ430385/07/2025) carry active UP-RERA registrations.",
            "Do not make binding allotment payments on any pre-launch parcel before active state RERA clearance appears publicly.",
            "Always match quoted carpet area, sanctioned floor count, and proposed completion dates against the portal PDF."
        ],
        "sections": [
            ("Why Registered vs. Pre-Launch Matters", [
                "Under India’s Real Estate (Regulation and Development) Act, developers cannot legally advertise final allotments or collect binding booking monies until a residential phase receives its active state RERA registration.",
                "Knowing exactly which NCR phases are registered today protects buyers from timeline surprises and informal pre-launch speculation."
            ]),
            ("Active UP-RERA IDs at The Prestige City Indirapuram", [
                "On the NH-24 / Indirapuram Extn corridor, three residential clusters inside the 62.5+ acre township carry active UP-RERA registrations you can independently look up on up-rera.in:",
                "Oakwood @ The Prestige City (UPRERAPRJ986134/04/2025, proposed completion Nov 27, 2029), Mulberry @ The Prestige City (UPRERAPRJ470993/04/2025, proposed completion Nov 27, 2029), and Mayflower @ The Prestige City (UPRERAPRJ430385/07/2025, proposed completion Nov 13, 2029)."
            ]),
            ("Status of Pipeline Parcels (Noida & Gurugram)", [
                "Meanwhile, upcoming parcels such as Prestige Bougainvillea Gardens (Sector 150, Noida) and Prestige Sector 92 / Sector 109 (Gurugram) remain tracked as pending UP-RERA / HARERA registrations. Register for alerts and verify directly on the official state portal when filings go live."
            ])
        ]
    },
    {
        "slug": "indirapuram-nh24-vs-noida-expressway",
        "tag": "Corridor Comparison",
        "date": "2026-12-27",
        "read_time": "4 min read",
        "image": "assets/corridor-aerial.jpg",
        "image_alt": "Aerial sunset view of wide expressway corridor connecting Noida and NCR residential hubs",
        "title": "NH-24 Indirapuram vs. Noida Expressway: Which Fits Your Goal?",
        "seo_title": "Indirapuram NH-24 vs Noida Expy: Prestige Overview",
        "seo_desc": "Compare The Prestige City Indirapuram (NH-24, UP-RERA registered) against Sector 150 Noida Expressway for commute, budget, green living & upside.",
        "excerpt": "Comparing immediate registered township supply on NH-24 against low-density expressway upside in Sector 150.",
        "related_projects": ["prestige-bougainvillea-gardens", "oakwood-prestige-city", "prestige-sector-92"],
        "takeaways": [
            "Pick NH-24 / Indirapuram for active UP-RERA registered phases, a 62.5-acre integrated township ecosystem, and rapid East Delhi / Noida Sec 62 commute.",
            "Pick Sector 150 Noida Expressway for lower-density botanical living, wide expressway geometry, and Yamuna–Jewar Airport growth linkage.",
            "Request official unit cost sheets for both corridors side-by-side before shortlisting."
        ],
        "sections": [
            ("Commute & Daily Infrastructure", [
                "The Prestige City Indirapuram sits directly along NH-24 (Delhi–Meerut Expressway), giving fast daily reach to Noida Electronic City (Sector 62/63), Vaishali, Anand Vihar, East Delhi, and the Eastern Peripheral Expressway.",
                "Sector 150 sits further south along the Noida–Greater Noida Expressway — ideal for professionals connected to Central/South Noida IT hubs, Greater Noida, DND Flyway, and Aqua Line Sector 148."
            ]),
            ("Township Maturity vs. Low-Density Greenery", [
                "Indirapuram delivers an expansive 62.5+ acre master plan with three UP-RERA registered residential clusters (Oakwood, Mulberry, Mayflower) and planned Forum retail integration — suited for buyers wanting immediate statutory clarity.",
                "Sector 150 appeals to buyers willing to track the formal launch window in exchange for greener low-density surroundings, sports-city ambiance, and long-term Yamuna Expressway / Jewar Airport appreciation."
            ]),
            ("How to Decide in One Call", [
                "Start by fixing your target handover horizon (2029 registered township vs. upcoming launch cycle) and total all-in budget including GST, stamp duty, and PLC. Call +91 87997 56026 or message on WhatsApp to request a clean side-by-side sheet."
            ])
        ]
    },
    {
        "slug": "prestige-greater-noida-rera-status",
        "tag": "RERA Fact-Check",
        "date": "2027-01-02",
        "read_time": "4 min read",
        "image": "assets/corridor-aerial.jpg",
        "image_alt": "Greater Noida Expressway aerial night view connecting Sector 150 Noida and Pari Chowk",
        "title": "Prestige Projects in Greater Noida & Sigma 3: UP-RERA Status (2027)",
        "seo_title": "Prestige Greater Noida & Sigma 3 RERA Status (2027)",
        "seo_desc": "Fact-check on Prestige projects in Greater Noida & Sigma 3: UP-RERA status, nearest Noida Sector 150 & Indirapuram phases. Call 8799756026.",
        "excerpt": "Separating Greater Noida / Sigma 3 pre-launch buzz from verified UP-RERA filings — plus the closest Prestige Group hubs in NCR.",
        "related_projects": ["prestige-bougainvillea-gardens", "oakwood-prestige-city", "mulberry-prestige-city"],
        "takeaways": [
            "No active UP-RERA registration is currently confirmed directly inside Greater Noida Sigma 3 or on Yamuna Expressway for a Prestige residential launch.",
            "Do not transfer booking or EOI money for any unverified parcel without confirming the exact UP-RERA registration ID on up-rera.in.",
            "Buyers targeting the Greater Noida / Noida Expressway belt can evaluate Sector 150 (Bougainvillea Gardens) and Indirapuram NH-24 (Oakwood, Mulberry, Mayflower)."
        ],
        "sections": [
            ("Why Buyers Are Searching for Prestige in Greater Noida", [
                "Central Greater Noida — especially Sigma 3 near Pari Chowk and the Noida International Airport (Jewar) growth belt — has drawn strong attention from homebuyers and investors searching for Tier-1 developers.",
                "Because local listings and social-media reels frequently mention a potential Prestige parcel in Sigma 3 or Omicron, buyers deserve a clear, RERA-first fact-check before making any enquiry payment."
            ]),
            ("Current UP-RERA Reality Check (January 2027)", [
                "At present, there is no independently confirmed active UP-RERA registration directly for a Prestige residential project in Greater Noida West, Sigma 3, or along Yamuna Expressway. Treat third-party pre-launch posters strictly as unconfirmed market chatter unless a verifiable UP-RERA number appears on up-rera.in.",
                "Before signing any Expression of Interest (EOI), request the official promoter name, sanctioned layout, plot number, and active state RERA certificate in writing."
            ]),
            ("Closest Verified & Active NCR Options to Compare", [
                "Noida–Greater Noida Expressway (Sector 150): Prestige Bougainvillea Gardens sits on the southern expressway edge connecting directly into Greater Noida and the Yamuna Expressway corridor. Confirm latest UP-RERA filings directly on up-rera.in before booking.",
                "NH-24 / Indirapuram Extn (The Prestige City): Three residential phases already display active UP-RERA registrations — Oakwood (UPRERAPRJ986134/04/2025), Mulberry (UPRERAPRJ470993/04/2025), and Mayflower (UPRERAPRJ430385/07/2025) — for buyers wanting immediate statutory clarity."
            ])
        ]
    },
    {
        "slug": "oakwood-mulberry-mayflower-comparison",
        "tag": "Phase Comparison",
        "date": "2027-01-02",
        "read_time": "4 min read",
        "image": "assets/proj-oakwood.jpg",
        "image_alt": "Contemporary high-rise limestone residential towers illustrating The Prestige City Indirapuram",
        "title": "Oakwood vs Mulberry vs Mayflower at The Prestige City Indirapuram",
        "seo_title": "Oakwood vs Mulberry vs Mayflower | Prestige City NCR",
        "seo_desc": "Compare Oakwood, Mulberry & Mayflower at The Prestige City Indirapuram: UP-RERA IDs, 2-5 BHK configs & Nov 2029 timeline. Call 8799756026.",
        "excerpt": "Side-by-side UP-RERA IDs, configurations, and indicative budgets across all three registered residential clusters on NH-24.",
        "related_projects": ["oakwood-prestige-city", "mulberry-prestige-city", "mayflower-prestige-city"],
        "takeaways": [
            "All three residential clusters carry active UP-RERA registrations verifiable directly on up-rera.in.",
            "Oakwood offers 2, 3 & 4 BHK (indicative ₹1.88 Cr* onwards); Mulberry covers 2, 3 & 4 BHK (indicative ₹2.43 Cr* onwards); Mayflower focuses on larger 3, 4 & 5 BHK layouts (indicative ₹3.10 Cr* onwards).",
            "Final pricing varies by carpet area, floor rise, PLC, parking, GST, and stamp duty — always request the official cost sheet."
        ],
        "sections": [
            ("Three Registered Clusters Inside One 62.5+ Acre Township", [
                "Located along NH-24 (Delhi–Meerut Expressway) at Indirapuram Extn / Siddharth Vihar with fast access to Noida Electronic City (Sector 62/63), The Prestige City Indirapuram brings three separate UP-RERA registered residential phases:",
                "Oakwood @ The Prestige City (UPRERAPRJ986134/04/2025, proposed completion Nov 2029), Mulberry @ The Prestige City (UPRERAPRJ470993/04/2025, proposed completion Nov 2029), and Mayflower @ The Prestige City (UPRERAPRJ430385/07/2025, proposed completion Nov 2029)."
            ]),
            ("Which Phase Fits Your Family Budget & Size?", [
                "Choose Oakwood if you want the entry point into the integrated township across 2, 3 & 4 BHK layouts (indicative starting price listed at ₹1.88 Cr* onwards; verify live cost sheet).",
                "Choose Mulberry if you prefer mid-tier 2, 3 & 4 BHK residences (indicative starting price listed at ₹2.43 Cr* onwards) and want to compare tower orientation and carpet-area efficiency.",
                "Choose Mayflower if you are upgrading to larger 3, 4 & 5 BHK family residences (indicative starting price listed at ₹3.10 Cr* onwards) inside the same township ecosystem."
            ]),
            ("Next Step Before Shortlisting", [
                "Always compare carpet area (not super area alone) across all three phases, check the latest availability and payment schedule, and verify each registration ID on up-rera.in. Call or WhatsApp +91 87997 56026 for a side-by-side comparison sheet."
            ])
        ]
    },
    {
        "slug": "prestige-3-bhk-noida-indirapuram-guide",
        "tag": "3 BHK Guide",
        "date": "2027-01-02",
        "read_time": "4 min read",
        "image": "assets/proj-bougainvillea.jpg",
        "image_alt": "Luxury 3 BHK residential towers representing Prestige Noida and Indirapuram homes",
        "title": "Prestige 3 BHK Flats in Noida & Indirapuram: Guide (2027)",
        "seo_title": "Prestige 3 BHK Noida & Indirapuram Guide (2027)",
        "seo_desc": "Compare Prestige 3 BHK flats in Sector 150 Noida and Indirapuram NH-24: UP-RERA status, indicative budgets & commute. Call 8799756026.",
        "excerpt": "Comparing active UP-RERA registered 3 BHK phases on NH-24 against Sector 150 Noida Expressway options for NCR families.",
        "related_projects": ["prestige-bougainvillea-gardens", "oakwood-prestige-city", "mulberry-prestige-city", "mayflower-prestige-city"],
        "takeaways": [
            "Four NCR Prestige projects offer 3 BHK configurations: Bougainvillea Gardens (Sector 150 Noida), Oakwood, Mulberry, and Mayflower (The Prestige City Indirapuram NH-24).",
            "Oakwood, Mulberry, and Mayflower carry active UP-RERA registrations (proposed completion Nov 2029) verifiable on up-rera.in.",
            "Always request unit-wise RERA carpet area and all-inclusive cost sheet (PLC, parking, GST, stamp duty) before comparing prices per sq. ft."
        ],
        "sections": [
            ("Where Can Buyers Find a Prestige 3 BHK in NCR?", [
                "For families searching for 3 BHK flats under the Prestige brand across Noida and Ghaziabad (NCR), two corridors cover all primary options: Sector 150 along the Noida–Greater Noida Expressway and Indirapuram Extn / Siddharth Vihar along NH-24.",
                "If you commute daily toward Sector 62/63 Electronic City, Vaishali, or East Delhi, NH-24 saves significant travel time. If your focus is South/Central Noida, Greater Noida, or the Yamuna–Jewar Airport belt, Sector 150 fits better."
            ]),
            ("Quick Snapshot of All 4 NCR 3 BHK Options", [
                "Prestige Bougainvillea Gardens (Sector 150, Noida Expressway): ~15-acre low-density residential enclave featuring 2, 3 & 4 BHK configurations. Confirm active UP-RERA filings and unit cost sheet directly on up-rera.in before booking.",
                "Oakwood @ The Prestige City (UPRERAPRJ986134/04/2025) & Mulberry @ The Prestige City (UPRERAPRJ470993/04/2025): Core 2, 3 & 4 BHK clusters inside the 62.5+ acre township with Nov 2029 proposed completion.",
                "Mayflower @ The Prestige City (UPRERAPRJ430385/07/2025): Larger 3, 4 & 5 BHK residences targeting upgraders who want extra floor area inside the same NH-24 integrated township."
            ]),
            ("3 Questions to Ask Before Shortlisting a 3 BHK", [
                "1. What is the exact RERA carpet area versus super built-up area? Two 3 BHKs with identical super area can differ noticeably in usable room size.",
                "2. What is the all-in cost including GST, floor rise, PLC, covered parking, IFMS, and UP stamp duty?",
                "3. Is the exact tower/phase actively registered on up-rera.in? Request direct verification links and a side-by-side comparison sheet on +91 87997 56026."
            ])
        ]
    },
    {
        "slug": "prestige-sector-150-vs-gurugram-92-109",
        "tag": "NCR Comparison",
        "date": "2027-01-02",
        "read_time": "4 min read",
        "image": "assets/proj-gurugram.jpg",
        "image_alt": "Modern NCR residential high-rise corridor comparing Noida Expressway and Gurugram",
        "title": "Prestige Sector 150 Noida vs Sector 92 & 109 Gurugram (2027)",
        "seo_title": "Prestige Sector 150 Noida vs Gurugram 92 & 109",
        "seo_desc": "Compare Prestige Sector 150 Noida Expressway vs Sector 92 & Sector 109 Gurugram: RERA status, airport links & configs. Call 8799756026.",
        "excerpt": "An objective comparison for Delhi NCR investors weighing Noida Expressway & Jewar Airport against New Gurgaon & Dwarka Expressway.",
        "related_projects": ["prestige-bougainvillea-gardens", "prestige-sector-92", "prestige-sector-109"],
        "takeaways": [
            "Sector 150 Noida appeals to buyers seeking low-density greenery, Aqua Line metro access, and Noida International Airport (Jewar) upside.",
            "Sector 92 (New Gurgaon) and Sector 109 (Dwarka Expressway) serve buyers tied to Gurugram corporate hubs and IGI Airport.",
            "Verify active UP-RERA / HARERA status before committing booking funds on any upcoming phase."
        ],
        "sections": [
            ("Two Distinct Growth Engines in Delhi NCR", [
                "Buyers evaluating Prestige Group across Delhi NCR often weigh two opposite sides of the capital: Sector 150 along the Noida–Greater Noida Expressway versus Gurugram parcels in Sector 92 (New Gurgaon) and Sector 109 (Dwarka Expressway).",
                "Your choice depends mainly on workplace location, preferred airport access, and whether you prioritize low-density landscaped living or proximity to Gurugram corporate parks."
            ]),
            ("Infrastructure & Connectivity Comparison", [
                "Noida Sector 150 offers direct Noida–Greater Noida Expressway access, Aqua Line Metro (Sector 148), and connectivity south toward Yamuna Expressway and Noida International Airport (Jewar).",
                "Gurugram Sector 109 sits on the Dwarka Expressway belt linking toward IGI Airport and West/South Delhi, while Sector 92 serves New Gurgaon families working along NH-48, Cyber City, and IMT Manesar."
            ]),
            ("RERA & Booking Caution", [
                "Whether you shortlist Noida or Gurugram, check active registration directly on up-rera.in or harera.gov.in before paying any binding allotment amount. Call or WhatsApp +91 87997 56026 for current launch updates and corridor comparisons."
            ])
        ]
    }
]

BLOGS.insert(0, _BOUGAINVILLEA_BLOG)  # newest blog first (listing + home)

FAVICON_DATA = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23121A17'/%3E%3Crect x='4' y='4' width='56' height='56' rx='11' fill='none' stroke='%23B08D57' stroke-width='2'/%3E%3Ctext x='50%25' y='55%25' text-anchor='middle' dominant-baseline='middle' font-family='Georgia,serif' font-size='34' font-weight='700' fill='%23E7CCA0'%3EP%3C/text%3E%3C/svg%3E"

def e(val):
    return html.escape(str(val or ""), quote=True)

def status_badge_class(stype):
    if stype == "registered":
        return "badge-registered"
    if stype == "prelaunch":
        return "badge-prelaunch"
    return "badge-neutral"

def build_project_faqs(p):
    rera_ans = (
        f"{p['name']} carries active UP-RERA registration {p['reraNumber']}. {p['reraNote']}"
        if p.get("reraVerified")
        else f"Current status: {p['reraNumber']}. {p['reraNote']}"
    )
    return [
        (f"What is the RERA registration status of {p['name']}?", rera_ans),
        (f"What configurations and indicative pricing are available at {p['name']}?", f"{p['configSummary']}. Indicative price: {p['priceDisplay']} ({p['priceSub']}). Request official unit-wise cost sheets directly on {PHONE_DISPLAY}."),
        (f"Where is {p['name']} located and how is connectivity?", f"Located at {p['microLocation']}. Connectivity: {p['connectivity']}.")
    ]

def project_options_html(selected_id=None):
    ncr = [p for p in PROJECTS if p["regionGroup"] == "ncr"]
    india = [p for p in PROJECTS if p["regionGroup"] == "panindia"]
    out = ['<optgroup label="North India &amp; NCR">']
    for p in ncr:
        sel = ' selected' if selected_id == p["id"] else ''
        out.append(f'<option value="{e(p["id"])}"{sel}>{e(p["name"])}</option>')
    out.append('<option value="expressway-alert">Greater Noida / Yamuna Expressway — Early Alert</option></optgroup>')
    out.append('<optgroup label="Pan-India Flagships">')
    for p in india:
        sel = ' selected' if selected_id == p["id"] else ''
        out.append(f'<option value="{e(p["id"])}"{sel}>{e(p["name"])} ({e(p["city"])})</option>')
    out.append('</optgroup>')
    return "\n".join(out)

def header_html(prefix, active_nav=""):
    def nav_link(href, label, key):
        cls = ' class="active"' if active_nav == key else ''
        return f'<a href="{href}"{cls}>{label}</a>'
    return f"""{GTM_NOSCRIPT}
  <a class="skip-link" href="#main-content">Skip to main content</a>
  <header class="site-header" id="siteHeader">
    <div class="container header-inner">
      <a href="/" class="brand" aria-label="Prestige Project India — Home">
        <img class="brand-logo" src="{prefix}assets/prestige-logo.svg" width="50" height="61" alt="Prestige Project India Logo" />
        <span class="brand-divider" aria-hidden="true"></span>
        <span class="brand-text">
          <span class="brand-title">Prestige Group</span>
        </span>
      </a>

      <nav class="main-nav" id="mainNav" aria-label="Primary navigation">
        {nav_link('/', 'Home', 'home')}
        {nav_link('/projects/', 'Projects', 'projects')}
        {nav_link('/corridors/', 'Corridors', 'corridors')}
        {nav_link('/residential-projects/', 'Residential', 'residential')}
        {nav_link('/commercial-projects/', 'Commercial', 'commercial')}
        {nav_link('/blogs/', 'Blogs', 'blogs')}
        {nav_link('/#compare', 'Compare', 'compare')}
        <a class="mobile-nav-phone" href="{PHONE_HREF}">{ICONS['phone']} {PHONE_DISPLAY}</a>
      </nav>

      <div class="header-actions">
        <a class="phone-pill" href="{PHONE_HREF}" aria-label="Call {PHONE_DISPLAY}">
          {ICONS['phone']}
          <span>{PHONE_DISPLAY}</span>
        </a>
        <span class="header-sep" aria-hidden="true"></span>
        <button class="header-enquire-btn" type="button" data-open-enquiry data-enquiry-intent="Get Price Sheet">Enquire</button>
        <button class="menu-toggle" id="menuToggle" type="button" aria-label="Toggle navigation menu" aria-expanded="false" aria-controls="mainNav">
          {ICONS['menu']}
        </button>
      </div>
    </div>
  </header>"""

def footer_html(prefix):
    return f"""
  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <a href="/" class="brand footer-brand" aria-label="Prestige Project India — Home">
            <img class="brand-logo" src="{prefix}assets/prestige-logo-light.svg" width="50" height="61" alt="Prestige Project India Logo" loading="lazy" />
            <span class="brand-divider" aria-hidden="true"></span>
            <span class="brand-text">
              <span class="brand-title footer-brand-title">Prestige Group</span>
            </span>
          </a>
          <p class="footer-summary">
            Residential enclaves, integrated townships, Forum retail destinations, and commercial developments across major Indian cities.
          </p>
        </div>

        <nav aria-label="Featured projects">
          <p class="footer-heading">Featured Projects</p>
          <ul class="footer-links">
            <li><a href="/projects/prestige-bougainvillea-gardens/">Bougainvillea Gardens, Noida</a></li>
            <li><a href="/projects/oakwood-prestige-city/">Oakwood @ Prestige City</a></li>
            <li><a href="/projects/mulberry-prestige-city/">Mulberry @ Prestige City</a></li>
            <li><a href="/projects/mayflower-prestige-city/">Mayflower @ Prestige City</a></li>
            <li><a href="/projects/prestige-raintree-park/">Prestige Raintree Park, Bengaluru</a></li>
            <li><a href="/projects/prestige-city-mulund/">The Prestige City, Mulund</a></li>
            <li><a href="/projects/prestige-city-hyderabad/">The Prestige City, Hyderabad</a></li>
          </ul>
        </nav>

        <nav aria-label="All website pages">
          <p class="footer-heading">Quick Links</p>
          <ul class="footer-links">
            <li><a href="/">Home</a></li>
            <li><a href="/projects/">All Projects</a></li>
            <li><a href="/prestige-projects-noida/">Noida Projects</a></li>
            <li><a href="/prestige-projects-greater-noida/">Greater Noida Status</a></li>
            <li><a href="/prestige-projects-indirapuram/">Indirapuram NH-24</a></li>
            <li><a href="/prestige-new-projects-ncr/">New Projects NCR</a></li>
            <li><a href="/corridors/">Key Corridors</a></li>
            <li><a href="/blogs/">Blogs &amp; Insights</a></li>
            <li><a href="/2-bhk-flats/">2 BHK Flats</a></li>
            <li><a href="/3-bhk-flats/">3 BHK Flats</a></li>
            <li><a href="/4-bhk-flats/">4 BHK Flats</a></li>
            <li><a href="/5-bhk-flats/">5 BHK Flats</a></li>
            <li><a href="/residential-projects/">Residential Projects</a></li>
            <li><a href="/commercial-projects/">Commercial Projects</a></li>
            <li><a href="/about/">About</a></li>
            <li><a href="/contact/">Contact</a></li>
            <li><a href="/privacy-policy/">Privacy Policy</a></li>
            <li><a href="/terms/">Terms of Use</a></li>
          </ul>
        </nav>

        <div>
          <p class="footer-heading">Call &amp; WhatsApp</p>
          <a class="footer-phone" href="{PHONE_HREF}">{PHONE_DISPLAY}</a>
          <div class="footer-cta-row">
            <a class="btn btn-whatsapp btn-sm" href="{WA_BASE}{quote('Hi, I would like details about Prestige projects.')}" target="_blank" rel="noopener noreferrer">{ICONS['wa_sm']} WhatsApp</a>
            <button class="btn btn-bronze btn-sm" type="button" data-open-enquiry data-enquiry-intent="Instant Callback Request">Enquire Now</button>
          </div>
          <p class="footer-phone-note">
            Direct phone &amp; WhatsApp support for brochure PDFs, UP-RERA records &amp; site visits.
          </p>
        </div>
      </div>

      <div class="footer-disclaimer">
        <strong>Disclaimer:</strong> This website is an <strong>independent information website</strong> and is <strong>not the official corporate website</strong> of Prestige Estates Projects Ltd. (Prestige Group). Project names, trademarks, and developer track-record metrics belong to their respective owners and are presented solely for informational reference. All prices shown are indicative and subject to change; some visuals are illustrative previews alongside openly licensed photography (Wikimedia Commons). Pre-launch / upcoming projects marked as RERA Pending should not be treated as formal allotment offers until active state RERA registration is displayed. Buyers should independently verify active registrations on <strong>up-rera.in</strong>, HARERA, or respective state RERA portals before making any financial commitment.
      </div>
    </div>
  </footer>"""

def widgets_and_modals_html(selected_id="prestige-bougainvillea-gardens"):
    opts = project_options_html(selected_id)
    return f"""
  <!-- Single Raised Round Floating WhatsApp Icon + Sleek Compact Popup -->
  <div class="wa-widget-wrap" id="waWidgetWrap">
    <div class="wa-popup" id="waPopup" role="dialog" aria-label="Quick WhatsApp Enquiry" aria-hidden="true">
      <div class="wa-popup-head">
        <div class="wa-popup-head-info">
          <span class="wa-status-dot" aria-hidden="true"></span>
          <div>
            <div class="wa-popup-title">WhatsApp</div>
            <div class="wa-popup-sub">{PHONE_DISPLAY} &middot; Online</div>
          </div>
        </div>
        <button class="wa-popup-close" id="waPopupClose" type="button" aria-label="Close WhatsApp popup">&times;</button>
      </div>
      <form class="wa-popup-body" id="waQuickForm">
        <div class="wa-bubble">Hi! Tap a quick topic or type a message below.</div>
        <div class="wa-quick-chips" aria-label="Quick enquiry topics">
          <button class="wa-chip" type="button" data-wa-chip="Please share the latest floor plan and price sheet.">Price &amp; Plan</button>
          <button class="wa-chip" type="button" data-wa-chip="Please share verified RERA registration details.">RERA Info</button>
          <button class="wa-chip" type="button" data-wa-chip="I would like to schedule a site visit.">Site Visit</button>
        </div>
        <div class="wa-input-row">
          <label class="sr-only" for="waMessageInput">Message</label>
          <input class="form-control wa-control" id="waMessageInput" type="text" placeholder="Type your message..." />
        </div>
        <button type="submit" class="btn btn-wa-solid">{ICONS['wa_sm']} Chat on WhatsApp</button>
        <a class="wa-call-alt" href="{PHONE_HREF}">Call {PHONE_DISPLAY}</a>
      </form>
    </div>

    <button class="wa-fab" id="waFab" type="button" aria-label="Open WhatsApp Enquiry" aria-expanded="false" aria-controls="waPopup">
      {ICONS['wa']}
    </button>
  </div>

  <!-- Vertical Rectangle Enquiry Popup (No Long Dropdown, Zero Scroll) -->
  <div class="modal-backdrop" id="enquiryModal" role="dialog" aria-modal="true" aria-labelledby="enquiryTitle" aria-hidden="true">
    <div class="modal-card">
      <button class="modal-close" type="button" data-close-modal="enquiryModal" aria-label="Close enquiry popup">&times;</button>
      <div class="modal-header-dark">
        <div class="modal-kicker">{PHONE_DISPLAY}</div>
        <h3 id="enquiryTitle">Get Price Sheet</h3>
        <span class="enquiry-context-pill" id="enquiryContextPill">Prestige Group</span>
      </div>
      <div class="modal-body" id="enquiryBody">
        <form id="enquiryForm" class="popup-stack" novalidate>
          <input type="hidden" id="inqProject" name="project" value="{e(selected_id)}" />
          <input type="hidden" id="inqConfig" name="config" value="3 BHK" />
          <input type="hidden" id="inqCity" name="city" value="Noida" />
          <div class="form-group">
            <label for="inqName">Full Name *</label>
            <input class="form-control" id="inqName" name="name" type="text" autocomplete="name" placeholder="Enter your name" required />
          </div>
          <div class="form-group">
            <label for="inqPhone">Mobile Number *</label>
            <input class="form-control" id="inqPhone" name="phone" type="tel" autocomplete="tel" placeholder="+91 98XXXXXXXX" required pattern="[0-9+\\-\\s]{{10,15}}" />
          </div>
          <div class="form-group">
            <span class="chip-group-label">Configuration</span>
            <div class="popup-chip-row" data-chip-target="inqConfig">
              <button class="popup-chip" type="button" data-chip-val="2 BHK">2 BHK</button>
              <button class="popup-chip active" type="button" data-chip-val="3 BHK">3 BHK</button>
              <button class="popup-chip" type="button" data-chip-val="4+ BHK">4+ BHK</button>
              <button class="popup-chip" type="button" data-chip-val="Commercial">Commercial</button>
            </div>
          </div>
          <div class="form-group" id="inqCityGroup">
            <span class="chip-group-label">City</span>
            <div class="popup-chip-row" data-chip-target="inqCity">
              <button class="popup-chip active" type="button" data-chip-val="Noida">Noida</button>
              <button class="popup-chip" type="button" data-chip-val="Indirapuram">Indirapuram</button>
              <button class="popup-chip" type="button" data-chip-val="Gurugram">Gurugram</button>
              <button class="popup-chip" type="button" data-chip-val="Bengaluru">Bengaluru</button>
              <button class="popup-chip" type="button" data-chip-val="Mumbai">Mumbai</button>
              <button class="popup-chip" type="button" data-chip-val="Other">Other</button>
            </div>
          </div>
          <button type="submit" class="popup-submit-btn">Request Callback</button>
          <a class="popup-call-line" href="{PHONE_HREF}">{ICONS['phone']} <span>Call {PHONE_DISPLAY}</span></a>
        </form>
      </div>
    </div>
  </div>
  <!-- Fullscreen Project Gallery Lightbox -->
  <div class="lightbox-backdrop" id="galleryLightbox" role="dialog" aria-modal="true" aria-label="Project photo viewer" aria-hidden="true">
    <button class="lightbox-close" type="button" id="lbClose" aria-label="Close gallery">&times;</button>
    <div class="lightbox-stage">
      <button class="lightbox-nav lightbox-prev" type="button" id="lbPrev" aria-label="Previous photo">&#8249;</button>
      <img class="lightbox-img" id="lbImg" src="" alt="Project gallery photo" />
      <button class="lightbox-nav lightbox-next" type="button" id="lbNext" aria-label="Next photo">&#8250;</button>
    </div>
    <div class="lightbox-meta">
      <span id="lbCaption"></span>
      <span class="lightbox-counter" id="lbCounter"></span>
    </div>
  </div>
  <div class="toast" id="toast" role="status" aria-live="polite"></div>"""

def head_html(title, desc, prefix, og_image="assets/hero-sec150.jpg", schema_obj=None, canonical_path="/", og_type="website"):
    schema_block = ""
    if schema_obj:
        schema_block = f'\n  <script type="application/ld+json">\n{json.dumps(schema_obj, indent=2, ensure_ascii=False)}\n  </script>'
    canonical = f"{BASE_URL}{canonical_path}"
    gsc_tag = '\n  <meta name="google-site-verification" content="tOMXxt2rh-XTOe3raIa4XZ9sXMNy76rN4lsZzmbj_8M" />' if canonical_path == "/" else ""
    og_img_abs = og_image if og_image.startswith("http") else f"{BASE_URL}/{og_image}"
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
  new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
  j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
  'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
  }})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1" />{gsc_tag}
  <meta name="theme-color" content="#121A17" />
  <link rel="canonical" href="{canonical}" />
  <link rel="alternate" hreflang="en-IN" href="{canonical}" />
  <link rel="alternate" hreflang="x-default" href="{canonical}" />
  <meta property="og:type" content="{og_type}" />
  <meta property="og:locale" content="en_IN" />
  <meta property="og:site_name" content="{SITE_NAME}" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(desc)}" />
  <meta property="og:image" content="{og_img_abs}" />
  <meta property="og:image:alt" content="{e(title)}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{e(title)}" />
  <meta name="twitter:description" content="{e(desc)}" />
  <meta name="twitter:image" content="{og_img_abs}" />
  <link rel="icon" href="{prefix}favicon.ico?v=20270101" sizes="48x48" />
  <link rel="icon" type="image/png" sizes="32x32" href="{prefix}favicon-32x32.png?v=20270101" />
  <link rel="icon" type="image/png" sizes="16x16" href="{prefix}favicon-16x16.png?v=20270101" />
  <link rel="apple-touch-icon" sizes="180x180" href="{prefix}apple-touch-icon.png?v=20270101" />
  <link rel="manifest" href="{prefix}site.webmanifest?v=20270101" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{prefix}styles.css?v={ASSET_VER}" />{schema_block}
</head>"""

def project_card_static(p, prefix, is_lead=False):
    rera_icon = ICONS["shield_ok"] if p.get("reraVerified") else ICONS["clock"]
    rera_cls = "verified" if p.get("reraVerified") else "pending"
    priority_badge = '<span class="badge badge-priority">Featured</span>' if p["regionGroup"] == "ncr" and p.get("trending") else ""
    url = f"/projects/{p['id']}/"
    img_loading = 'fetchpriority="high"' if is_lead else 'loading="lazy" decoding="async"'
    return f"""
      <article class="project-card {'lead-card' if is_lead else ''}" data-card-corridor="{e(p['corridor'])}">
        <a class="project-media" href="{url}" aria-label="View {e(p['name'])} details">
          <img src="{prefix}{e(p['image'])}" width="756" height="567" alt="{e(p['name'])} — {e(p['microLocation'])}" {img_loading} />
          <div class="media-badge-row">
            <span class="badge {status_badge_class(p['statusType'])}">{e(p['statusLabel'])}</span>
            {priority_badge}
          </div>
        </a>
        <div class="project-body">
          <div class="project-corridor">{e(p['corridorLabel'])}</div>
          <h3 class="project-title"><a href="{url}">{e(p['name'])}</a></h3>
          <p class="project-loc-row">{ICONS['pin']} <span>{e(p['microLocation'])}</span></p>
          <p class="project-tagline">{e(p['tagline'])}</p>
          <div class="project-specs">
            <div>
              <div class="spec-label spec-head">{ICONS['layers']}<span>Config</span></div>
              <div class="spec-val">{e(', '.join(p['configs']))}</div>
            </div>
            <div>
              <div class="spec-label spec-head">{ICONS['tag']}<span>Indicative</span></div>
              <div class="spec-val">{e(p['priceDisplay'])}</div>
            </div>
            <div>
              <div class="spec-label spec-head">{ICONS['area']}<span>Land / Scale</span></div>
              <div class="spec-val">{e(p['landArea'])}</div>
            </div>
            <div>
              <div class="spec-label spec-head">{ICONS['calendar']}<span>Stage</span></div>
              <div class="spec-val">{e(p['possession'])}</div>
            </div>
          </div>
          <div class="rera-row">
            <span class="rera-left {rera_cls}">{rera_icon}<span class="rera-code" title="{e(p['reraNumber'])}">RERA: {e(p['reraNumber'])}</span></span>
            {f'<button class="copy-rera-btn" type="button" data-copy-rera="{e(p["reraNumber"])}">Copy</button>' if p.get("reraVerified") else '<span style="font-size:11px; color:var(--ink-subtle); font-weight:600; flex-shrink:0;">Verify Portal</span>'}
          </div>
          <div class="project-actions">
            <a class="btn btn-outline btn-sm" href="{url}">Project Page</a>
            <button class="btn btn-primary btn-sm" type="button" data-open-enquiry data-enquiry-project="{e(p['id'])}" data-enquiry-intent="Get Price Sheet & Floor Plan">Get Price Sheet</button>
          </div>
        </div>
      </article>"""

def blog_card_static(b, prefix):
    url = f"/blogs/{b['slug']}/"
    return f"""
      <article class="insight-card">
        <a class="blog-card-media" href="{url}" aria-label="Read {e(b['title'])}">
          <img src="{prefix}{e(b['image'])}" width="756" height="472" alt="{e(b['image_alt'])}" loading="lazy" decoding="async" />
        </a>
        <div class="insight-meta">
          <span>{e(b['tag'])}</span>
          <span class="time">{e(b['read_time'])}</span>
        </div>
        <h3><a href="{url}">{e(b['title'])}</a></h3>
        <p>{e(b['excerpt'])}</p>
        <a class="corridor-card-link" href="{url}">Read Full Article</a>
      </article>"""

def write_file(rel_path, content):
    full = os.path.join(ROOT, rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

def build_home():
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": f"{BASE_URL}/#website",
                "name": SITE_NAME,
                "url": f"{BASE_URL}/",
                "description": "Independent channel-partner guide to Prestige Group residential, township, retail and commercial projects across India. Not the official Prestige website.",
                "inLanguage": "en-IN",
                "publisher": {"@id": f"{BASE_URL}/#organization"}
            },
            {
                "@type": ["Organization", "RealEstateAgent"],
                "@id": f"{BASE_URL}/#organization",
                "name": SITE_NAME,
                "url": f"{BASE_URL}/",
                "telephone": "+91-8799756026",
                "logo": f"{BASE_URL}/android-chrome-512x512.png",
                "areaServed": [
                    {"@type": "City", "name": "Noida"},
                    {"@type": "City", "name": "Greater Noida"},
                    {"@type": "City", "name": "Ghaziabad"},
                    {"@type": "City", "name": "Gurugram"}
                ],
                "contactPoint": {
                    "@type": "ContactPoint",
                    "telephone": "+91-8799756026",
                    "contactType": "sales",
                    "areaServed": "IN",
                    "availableLanguage": ["en", "hi"]
                }
            },
            {
                "@type": "ItemList",
                "name": "Prestige Group Projects in Delhi NCR",
                "itemListOrder": "https://schema.org/ItemListOrderAscending",
                "numberOfItems": len([p for p in PROJECTS if p["regionGroup"] == "ncr"]),
                "itemListElement": [
                    {"@type": "ListItem", "position": idx + 1, "name": p["name"], "url": f"{BASE_URL_PLACEHOLDER}/projects/{p['id']}/"}
                    for idx, p in enumerate(sorted([p for p in PROJECTS if p["regionGroup"] == "ncr"], key=lambda x: x["priorityRank"]))
                ]
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                    for f in FAQS
                ]
            }
        ]
    }

    blogs_html = "\n".join(blog_card_static(b, "") for b in BLOGS)
    out = f"""{head_html(
        'Prestige Projects Noida & NCR | Price & RERA Guide',
        'Explore Prestige projects in Noida Sector 150, Indirapuram & Gurugram — 2, 3, 4 & 5 BHK flats, RERA status & floor plans. Call 8799756026.',
        '',
        'assets/hero-sec150.jpg',
        schema,
        canonical_path='/'
    )}
<body>
{header_html('', 'home')}
  <main id="main-content">
    <div id="top"></div>
    <section class="hero" aria-label="Featured Prestige Developments">
      <div class="hero-slides" id="heroSlides">
        <div class="hero-slide active" data-slide="0">
          <img class="hero-bg" src="assets/hero-sec150.jpg" width="1263" height="710" fetchpriority="high" alt="Prestige Bougainvillea Gardens Sector 150 Noida Expressway residential towers artist impression" />
          <div class="hero-scrim"></div>
          <div class="container hero-slide-container">
            <div class="hero-content">
              <div class="hero-eyebrow">Noida–Greater Noida Expy &middot; Sector 150 &middot; Indirapuram NH-24</div>
              <h1 class="hero-title">Prestige Projects in Noida &amp; Sector 150</h1>
              <p class="hero-subtitle">Featured: <strong>Prestige Bougainvillea Gardens</strong> — ~15-acre low-density residential enclave framed by 80%+ green vistas, Aqua Line access, and Yamuna–Jewar Airport connectivity.</p>
              <div class="hero-meta-row">
                <span class="hero-chip status-prelaunch">Pre-Launch &middot; UP-RERA Pending</span>
                <span class="hero-chip">~15 Acres</span>
                <span class="hero-chip">2, 3 &amp; 4 BHK</span>
                <span class="hero-chip">Indicative ₹1.45 Cr+</span>
              </div>
              <div class="hero-cta-row">
                <button class="btn btn-bronze" type="button" data-open-enquiry data-enquiry-project="prestige-bougainvillea-gardens" data-enquiry-intent="Early Access & Price Sheet">Register Early Interest</button>
                <a class="btn btn-ghost-light" href="/projects/prestige-bougainvillea-gardens/">Explore Project Page</a>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div class="hero-controls" aria-label="Hero slide controls">
        <button class="hero-arrow" id="heroPrev" type="button" aria-label="Previous slide">&#8592;</button>
        <div class="hero-dots" id="heroDots"></div>
        <button class="hero-arrow" id="heroNext" type="button" aria-label="Next slide">&#8594;</button>
      </div>
    </section>

    <section class="finder-band" aria-label="Search projects">
      <div class="container finder-wrap">
        <form class="finder-card" id="finderForm" aria-label="Quick property finder">
          <div class="finder-field">
            <label for="finderSearch">Search Project or City</label>
            <input class="finder-input" id="finderSearch" type="search" placeholder="Search project, sector or city..." />
          </div>
          <div class="finder-field">
            <label for="finderCorridor">City / Location</label>
            <select class="finder-select" id="finderCorridor">
              <option value="all">All Cities &amp; Regions</option>
              <option value="noida-expressway">Noida–Greater Noida Expy</option>
              <option value="nh24-indirapuram">NH-24 / Indirapuram</option>
              <option value="gurugram">Gurugram / Dwarka Expy</option>
              <option value="bengaluru">Bengaluru</option>
              <option value="mumbai">Mumbai</option>
              <option value="hyderabad">Hyderabad</option>
              <option value="other-cities">Chennai, Goa &amp; Retail</option>
            </select>
          </div>
          <div class="finder-field">
            <label for="finderStatus">RERA / Stage</label>
            <select class="finder-select" id="finderStatus">
              <option value="all">All Stages</option>
              <option value="registered">RERA Registered</option>
              <option value="prelaunch">Upcoming / Pre-Launch</option>
              <option value="neutral">Ongoing Portfolio</option>
            </select>
          </div>
          <div class="finder-field">
            <label for="finderType">Category</label>
            <select class="finder-select" id="finderType">
              <option value="all">All Categories</option>
              <option value="residential">Residential</option>
              <option value="township">Integrated Township</option>
              <option value="commercial">Commercial / Retail</option>
            </select>
          </div>
          <button class="btn btn-bronze finder-submit" type="submit">Find Projects</button>
        </form>
      </div>
    </section>

    <section class="section" id="trending" aria-labelledby="trendingHeading">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="section-kicker">Signature Developments</div>
            <h2 class="section-title" id="trendingHeading">Featured &amp; New Launches</h2>
          </div>
          <p class="section-desc">
            Explore residences, integrated townships, and upcoming launches with floor plans, connectivity, and RERA verification status.
          </p>
        </div>
        <div class="projects-grid projects-grid-featured" id="trendingGrid"></div>
      </div>
    </section>

    <section class="section section-soft" id="corridors" aria-labelledby="corridorsHeading">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="section-kicker">Location Overview</div>
            <h2 class="section-title" id="corridorsHeading">Key Growth Corridors</h2>
          </div>
          <p class="section-desc">
            Explore major expressway and urban micro-markets with connectivity insights and verified RERA status. <a href="/corridors/" style="text-decoration:underline; font-weight:600; color:var(--obsidian);">Explore all corridors</a>
          </p>
        </div>

        <div class="corridor-visual reveal">
          <div class="corridor-visual-overlay">
            <div class="corridor-visual-copy">
              <div class="corridor-tags" aria-label="Featured micro-markets">
                <span class="corridor-tag">Noida Expressway</span>
                <span class="corridor-tag">NH-24</span>
                <span class="corridor-tag">Greater Noida</span>
                <span class="corridor-tag">Yamuna Expressway</span>
                <span class="corridor-tag">Gurugram</span>
              </div>
              <h3>Stay Updated on Upcoming Launches &amp; RERA Releases</h3>
              <p>Register with your mobile number to receive official launch announcements, floor plans, and unit cost sheets as new phases open.</p>
              <div class="hero-cta-row">
                <button class="btn btn-bronze" type="button" data-open-enquiry data-enquiry-project="expressway-alert" data-enquiry-intent="Get Latest Launch Updates">Register for Updates</button>
                <a class="btn btn-ghost-light" href="{WA_BASE}{quote('Hi, please share verified Prestige project details & price sheets.')}" target="_blank" rel="noopener noreferrer">WhatsApp {PHONE_DISPLAY}</a>
              </div>
            </div>
          </div>
          <div class="corridor-visual-media">
            <img src="assets/corridor-aerial.jpg" width="1344" height="756" loading="lazy" decoding="async" alt="Real night photograph of Greater Noida Expressway with illuminated highway lanes" />
          </div>
        </div>

        <div class="corridor-grid reveal" id="corridorGrid"></div>
      </div>
    </section>

    <section class="section" id="compare" aria-labelledby="compareHeading">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="section-kicker">Decision Tool</div>
            <h2 class="section-title" id="compareHeading">Compare Projects Side-by-Side</h2>
          </div>
          <p class="section-desc">
            Check <strong>“Add to Compare”</strong> on up to 3 NCR project cards to compare land area, RERA status, configurations, and airport/expressway connectivity.
          </p>
        </div>
        <div class="compare-box reveal" id="compareBox"></div>
      </div>
    </section>

    <section class="section section-soft" id="catalog" aria-labelledby="catalogHeading">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="section-kicker">Complete Portfolio</div>
            <h2 class="section-title" id="catalogHeading">All Prestige Projects — NCR to Pan-India</h2>
          </div>
          <p class="section-desc">
            Noida Expressway, NH-24 / Indirapuram, Gurugram, Bengaluru, Mumbai, Hyderabad, Chennai, and Goa. <a href="/projects/" style="text-decoration:underline; font-weight:600; color:var(--obsidian);">View all projects</a>
          </p>
        </div>
        <div class="filter-bar">
          <div class="pill-group" id="corridorPills" role="group" aria-label="Filter projects by corridor or city">
            <button class="filter-pill active" type="button" data-corridor="all" aria-pressed="true">All Projects</button>
            <button class="filter-pill" type="button" data-corridor="noida-expressway" aria-pressed="false">Noida / Expressway</button>
            <button class="filter-pill" type="button" data-corridor="nh24-indirapuram" aria-pressed="false">NH-24 / Indirapuram</button>
            <button class="filter-pill" type="button" data-corridor="gurugram" aria-pressed="false">Gurugram</button>
            <button class="filter-pill" type="button" data-corridor="bengaluru" aria-pressed="false">Bengaluru</button>
            <button class="filter-pill" type="button" data-corridor="mumbai" aria-pressed="false">Mumbai</button>
            <button class="filter-pill" type="button" data-corridor="hyderabad" aria-pressed="false">Hyderabad</button>
            <button class="filter-pill" type="button" data-corridor="other-cities" aria-pressed="false">Chennai, Goa &amp; Retail</button>
          </div>
          <div class="result-count" id="catalogCount" aria-live="polite">Showing all projects</div>
        </div>
        <div class="projects-grid" id="catalogGrid"></div>
      </div>
    </section>

    <section class="section section-dark" id="legacy" aria-labelledby="legacyHeading">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="section-kicker">Developer Track Record</div>
            <h2 class="section-title" id="legacyHeading">Four Decades of Multi-Asset Execution</h2>
          </div>
          <p class="section-desc">
            Publicly listed Prestige Estates Projects Ltd. (NSE: PRESTIGE &middot; BSE: 533274) brings residential, commercial tech-park, Forum retail, and hospitality pedigree into Delhi NCR.
          </p>
        </div>
        <div class="stats-grid reveal" id="statsGrid"></div>
        <div class="cta-banner reveal">
          <div>
            <h3>Request Official Price Sheets, Floor Plans &amp; Site Visits</h3>
            <p>Direct phone &amp; WhatsApp support for unit-wise availability, UP-RERA verification links, and NCR payment plans.</p>
          </div>
          <div class="cta-banner-actions">
            <a class="btn btn-bronze" href="{PHONE_HREF}">{ICONS['phone']} Call {PHONE_DISPLAY}</a>
            <button class="btn btn-ghost-light" type="button" data-open-enquiry data-enquiry-intent="Book Guided NCR Site Visit">Book Site Visit</button>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="categories" aria-labelledby="categoriesHeading">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="section-kicker">Browse by Configuration</div>
            <h2 class="section-title" id="categoriesHeading">Prestige Flats &amp; Projects by Category</h2>
          </div>
          <p class="section-desc">Jump straight to the configuration you are looking for — every category page lists only real matching projects with RERA status.</p>
        </div>
        <nav aria-label="Project categories">
          <ul class="footer-links" style="columns:3; max-width:900px; font-size:16px; line-height:2;">
            <li><a href="/2-bhk-flats/">2 BHK Flats</a></li>
            <li><a href="/3-bhk-flats/">3 BHK Flats</a></li>
            <li><a href="/4-bhk-flats/">4 BHK Flats</a></li>
            <li><a href="/5-bhk-flats/">5 BHK Flats</a></li>
            <li><a href="/residential-projects/">Residential Projects</a></li>
            <li><a href="/commercial-projects/">Commercial Projects</a></li>
          </ul>
        </nav>
        <div class="section-head" style="margin-top:36px; margin-bottom:14px;">
          <div>
            <div class="section-kicker">Browse by NCR Location</div>
            <h3 class="section-title" style="font-size:28px;">Dedicated Location &amp; New-Launch Guides</h3>
          </div>
        </div>
        <nav aria-label="NCR location pages">
          <ul class="footer-links" style="columns:2; max-width:760px; font-size:16px; line-height:2;">
            <li><a href="/prestige-projects-noida/">Prestige Projects in Noida</a></li>
            <li><a href="/prestige-projects-greater-noida/">Prestige Projects in Greater Noida (RERA Status)</a></li>
            <li><a href="/prestige-projects-indirapuram/">Prestige Projects in Indirapuram NH-24</a></li>
            <li><a href="/prestige-new-projects-ncr/">Prestige New Projects in Delhi NCR (2027)</a></li>
          </ul>
        </nav>
      </div>
    </section>

    <section class="section section-soft" id="insights" aria-labelledby="insightsHeading">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="section-kicker">Blogs &amp; Buyer Guides</div>
            <h2 class="section-title" id="insightsHeading">NCR Expressway Research Articles</h2>
          </div>
          <p class="section-desc">
            Every guide lives on its own dedicated article page. <a href="/blogs/" style="text-decoration:underline; font-weight:600; color:var(--obsidian);">View all blogs</a>
          </p>
        </div>
        <div class="insights-grid reveal">{blogs_html}</div>
      </div>
    </section>

    <section class="section section-soft" id="faq" aria-labelledby="faqHeading">
      <div class="container">
        <div class="section-head reveal">
          <div>
            <div class="section-kicker">Common Questions</div>
            <h2 class="section-title" id="faqHeading">Frequently Asked Questions</h2>
          </div>
          <p class="section-desc">
            Verified answers on Noida Expressway launches, UP-RERA IDs, Yamuna Expressway status, and advisory transparency.
          </p>
        </div>
        <div class="faq-list reveal" id="faqList"></div>
      </div>
    </section>
  </main>
{footer_html('')}
{widgets_and_modals_html('prestige-bougainvillea-gardens')}
  <script src="data.js?v={ASSET_VER}" defer></script>
  <script src="app.js?v={ASSET_VER}" defer></script>
</body>
</html>
"""
    write_file("index.html", out)

def build_projects_index():
    ncr_cards = "\n".join(project_card_static(p, "../") for p in sorted([x for x in PROJECTS if x["regionGroup"] == "ncr"], key=lambda x: x["priorityRank"]))
    india_cards = "\n".join(project_card_static(p, "../") for p in sorted([x for x in PROJECTS if x["regionGroup"] == "panindia"], key=lambda x: x["priorityRank"]))
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL_PLACEHOLDER}/"},
                    {"@type": "ListItem", "position": 2, "name": "All Projects", "item": f"{BASE_URL_PLACEHOLDER}/projects/"}
                ]
            }
        ]
    }
    out = f"""{head_html(
        'All Prestige Projects | Residential & Commercial Projects',
        'All 16 Prestige Group projects — Noida Sector 150, Indirapuram, Gurugram, Bengaluru, Mumbai, Hyderabad, Chennai & Goa. Call 8799756026.',
        '../',
        'assets/corridor-aerial.jpg',
        schema,
        canonical_path='/projects/'
    )}
<body>
{header_html('../', 'projects')}
  <main id="main-content">
    <section class="subpage-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">Home</a><span class="sep">/</span><span aria-current="page">All Projects</span>
        </nav>
        <div class="section-kicker" style="color:#E7CCA0;">Project Directory</div>
        <h1 class="subpage-title">Prestige Projects — NCR &amp; India</h1>
        <p class="subpage-lead">Every project below opens its own dedicated page with specs, RERA status, connectivity, tailored FAQs, and direct phone / WhatsApp enquiry ({PHONE_DISPLAY}).</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="filter-bar">
          <div class="pill-group" id="staticCorridorPills" role="group" aria-label="Filter projects by corridor">
            <button class="filter-pill active" type="button" data-corridor="all" aria-pressed="true">All ({len(PROJECTS)})</button>
            <button class="filter-pill" type="button" data-corridor="noida-expressway" aria-pressed="false">Noida Expressway</button>
            <button class="filter-pill" type="button" data-corridor="nh24-indirapuram" aria-pressed="false">NH-24 / Indirapuram</button>
            <button class="filter-pill" type="button" data-corridor="gurugram" aria-pressed="false">Gurugram</button>
            <button class="filter-pill" type="button" data-corridor="bengaluru" aria-pressed="false">Bengaluru</button>
            <button class="filter-pill" type="button" data-corridor="mumbai" aria-pressed="false">Mumbai</button>
            <button class="filter-pill" type="button" data-corridor="hyderabad" aria-pressed="false">Hyderabad</button>
            <button class="filter-pill" type="button" data-corridor="other-cities" aria-pressed="false">Chennai, Goa &amp; Retail</button>
          </div>
          <div class="result-count" id="staticCatalogCount" aria-live="polite">Showing {len(PROJECTS)} projects</div>
        </div>

        <div class="projects-grid">
          <div class="catalog-divider" style="margin-top:0;">
            <span class="catalog-divider-line"></span>
            <span class="catalog-divider-label">North India &amp; NCR</span>
            <span class="catalog-divider-line"></span>
          </div>
          {ncr_cards}
          <div class="catalog-divider">
            <span class="catalog-divider-line"></span>
            <span class="catalog-divider-label">West &amp; South India</span>
            <span class="catalog-divider-line"></span>
          </div>
          {india_cards}
        </div>
      </div>
    </section>
  </main>
{footer_html('../')}
{widgets_and_modals_html('prestige-bougainvillea-gardens')}
  <script src="../shared.js?v={ASSET_VER}" defer></script>
</body>
</html>
"""
    write_file("projects/index.html", out)

def build_project_pages():
    for p in PROJECTS:
        prefix = "../../"
        faqs = build_project_faqs(p)
        rera_icon = ICONS["shield_ok"] if p.get("reraVerified") else ICONS["clock"]
        rera_cls = "verified" if p.get("reraVerified") else "pending"
        related = [x for x in PROJECTS if x["id"] != p["id"] and x["regionGroup"] == p["regionGroup"]][:3]
        if len(related) < 3:
            related += [x for x in PROJECTS if x["id"] != p["id"] and x not in related][:3 - len(related)]

        if p["id"] == "prestige-bougainvillea-gardens":
            title = "Prestige Bougainvillea Gardens Sec 150 Noida | Price & RERA"
            desc = f"Prestige Bougainvillea Gardens in Sector 150, Noida Expressway — 2, 3 & 4 BHK residences, RERA verification & floor plans. Call {PHONE_DISPLAY}."
        else:
            title = f"{p['name']}, {p['microLocation'].split(',')[0]} — {', '.join(p['configs'][:3])} | Price & RERA"
            if len(title) > 60:
                title = f"{p['name']} — {', '.join(p['configs'][:3])} | Price & RERA"
            if len(title) > 60:
                title = f"{p['shortName']} — {', '.join(p['configs'][:2])} | Price & RERA"
            if len(title) > 60:
                title = f"{p['name']} | Price & RERA"
            if len(title) > 60:
                title = f"{p['shortName']} | Price & RERA"
            price_txt = p['priceDisplay'] if 'On Request' in p['priceDisplay'] else f"indicative {p['priceDisplay']}"
            rera_txt = f"RERA {p['reraNumber']}" if p.get('reraVerified') else "RERA status — verify on state RERA portal"
            desc = f"{p['name']}, {p['microLocation']}: {', '.join(p['configs'])}, {price_txt}, {rera_txt}. Call {PHONE_DISPLAY}."
            if len(desc) > 158:
                desc = f"{p['name']}, {p['city']}: {', '.join(p['configs'])}, {price_txt}, {rera_txt}. Call {PHONE_DISPLAY}."

        schema = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL_PLACEHOLDER}/"},
                        {"@type": "ListItem", "position": 2, "name": "Projects", "item": f"{BASE_URL_PLACEHOLDER}/projects/"},
                        {"@type": "ListItem", "position": 3, "name": p["name"], "item": f"{BASE_URL_PLACEHOLDER}/projects/{p['id']}/"}
                    ]
                },
                {
                    "@type": "Place" if p["type"] == "commercial" else "ApartmentComplex",
                    "name": p["name"],
                    "description": p["overview"],
                    "url": f"{BASE_URL}/projects/{p['id']}/",
                    "image": f"{BASE_URL}/{p['image']}",
                    **({"identifier": p["reraNumber"]} if p.get("reraVerified") else {}),
                    "address": {
                        "@type": "PostalAddress",
                        "streetAddress": p["microLocation"],
                        "addressLocality": p["city"],
                        "addressCountry": "IN"
                    }
                },
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                        for q, a in faqs
                    ]
                }
            ]
        }

        faq_html = "\n".join(f"""
          <div class="faq-item {'open' if idx == 0 else ''}">
            <h3 style="margin:0;">
              <button class="faq-trigger" type="button" aria-expanded="{'true' if idx == 0 else 'false'}" aria-controls="pfaq-{idx}">
                <span>{e(q)}</span>
                <span class="faq-icon" aria-hidden="true">+</span>
              </button>
            </h3>
            <div class="faq-panel" id="pfaq-{idx}" {'style="max-height:260px;"' if idx == 0 else ''}>
              <p>{e(a)}</p>
            </div>
          </div>""" for idx, (q, a) in enumerate(faqs))

        rel_html = "\n".join(project_card_static(r, prefix) for r in related)
        gallery_items = build_project_gallery(p)
        gallery_html = "\n".join(
            f'''<button class="gallery-tile" type="button" data-gallery-idx="{idx}" data-gallery-src="{prefix}{e(src)}" data-gallery-cap="{e(cap)}" aria-label="Open photo: {e(cap)}">
                  <img src="{prefix}{e(src)}" width="756" height="567" alt="{e(cap) if idx else e(p['name']) + ' — ' + e(cap)}" loading="lazy" decoding="async" />
                  <span class="gallery-tile-expand" aria-hidden="true">{ICONS['expand']}</span>
                  <span class="gallery-tile-cap">{e(cap)}</span>
                </button>'''
            for idx, (src, cap) in enumerate(gallery_items)
        )
        wa_msg = f"Hi, please share official floor plans, price sheet & RERA status for {p['name']} ({p['microLocation']})."

        out = f"""{head_html(title, desc, prefix, p['image'], schema, canonical_path="/projects/"+p["id"]+"/")}
<body data-project-name="{e(p['name'])}">
{header_html(prefix, 'projects')}
  <main id="main-content">
    <section class="subpage-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">Home</a><span class="sep">/</span>
          <a href="/projects/">Projects</a><span class="sep">/</span>
          <span aria-current="page">{e(p['shortName'])}</span>
        </nav>
        <div class="project-page-grid">
          <div>
            <div style="display:flex; flex-wrap:wrap; gap:8px; margin-bottom:12px;">
              <span class="badge {status_badge_class(p['statusType'])}">{e(p['statusLabel'])}</span>
              <span class="badge badge-priority">{e(p['typeLabel'])}</span>
            </div>
            <h1 class="subpage-title">{e(f"{p['name']} — {p['microLocation'].split(',')[0]}, {p['city']}" if p['id'] == 'prestige-bougainvillea-gardens' else p['name'])}</h1>
            <p class="subpage-lead" style="margin-bottom:18px;">{ICONS['pin']} {e(p['microLocation'])} &middot; {e(p['scale'])}</p>
            <div class="hero-cta-row">
              <button class="btn btn-bronze" type="button" data-open-enquiry data-enquiry-project="{e(p['id'])}" data-enquiry-intent="Get Cost Sheet — {e(p['shortName'])}">Unlock Cost Sheet</button>
              <a class="btn btn-whatsapp" href="{WA_BASE}{quote(wa_msg)}" target="_blank" rel="noopener noreferrer">{ICONS['wa_sm']} WhatsApp</a>
              <a class="btn btn-ghost-light" href="{PHONE_HREF}">{ICONS['phone']} {PHONE_DISPLAY}</a>
            </div>
          </div>
          <figure class="project-hero-figure">
            <img src="{prefix}{e(p['image'])}" width="756" height="567" fetchpriority="high" alt="{e(p['name'])} — {e(p['microLocation'])}" />
            <a class="gallery-hero-jump" href="#gallery">{ICONS['image']} <span>Gallery ({len(gallery_items)})</span></a>
          </figure>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="project-content-grid">
          <div>
            <div class="content-card">
              <h2>Project Snapshot</h2>
              <div class="detail-specs-grid" style="margin-top:12px;">
                <div class="detail-spec-tile"><div class="spec-label spec-head">{ICONS['layers']}<span>Config</span></div><div class="spec-val">{e(p['configSummary'])}</div></div>
                <div class="detail-spec-tile"><div class="spec-label spec-head">{ICONS['tag']}<span>Indicative Price</span></div><div class="spec-val">{e(p['priceDisplay'])}</div></div>
                <div class="detail-spec-tile"><div class="spec-label spec-head">{ICONS['area']}<span>Land / Scale</span></div><div class="spec-val">{e(p['landArea'])}</div></div>
                <div class="detail-spec-tile"><div class="spec-label spec-head">{ICONS['calendar']}<span>Timeline</span></div><div class="spec-val">{e(p['possession'])}</div></div>
                <div class="detail-spec-tile"><div class="spec-label">Sizes</div><div class="spec-val">{e(p['sizeRange'])}</div></div>
                <div class="detail-spec-tile"><div class="spec-label">Price Band</div><div class="spec-val">{e(p['priceSub'])}</div></div>
              </div>
              <div class="rera-row" style="margin:14px 0 0;">
                <span class="rera-left {rera_cls}">{rera_icon}<span style="font-size:12.5px; color:var(--obsidian);"><strong>{e(p['reraNumber'])}</strong> — {e(p['reraNote'])}</span></span>
                {f'<button class="copy-rera-btn" type="button" data-copy-rera="{e(p["reraNumber"])}">Copy ID</button>' if p.get("reraVerified") else ''}
              </div>
            </div>

            <div class="content-card">
              <h2>Browse Similar Options</h2>
              <nav aria-label="Project categories"><ul class="footer-links" style="columns:2; line-height:2;">
                {''.join(f'<li><a href="/{c["slug"]}/">{e(c["name"])}</a></li>' for c in CATEGORIES if c["match"](p))}
                <li><a href="/projects/">All Prestige Projects</a></li>
              </ul></nav>
            </div>

            <div class="content-card">
              <h2>About {e(p['shortName'])}</h2>
              {''.join(f'<p>{e(para)}</p>' for para in PROJECT_EDITORIALS.get(p['id'], {}).get('paragraphs', [p['overview']]))}
              <h3 style="margin:20px 0 8px; font-size:12px; text-transform:uppercase; letter-spacing:0.12em; color:var(--bronze-dark);">Key Highlights</h3>
              <ul class="detail-highlights" style="margin-bottom:0;">
                {''.join(f'<li>{e(h)}</li>' for h in p['highlights'])}
              </ul>
            </div>

            <div class="content-card" id="gallery">
              <h2>Project Gallery</h2>
              <p class="gallery-intro">{e(PROJECT_EDITORIALS.get(p['id'], {}).get('gallery_intro', 'Explore architectural, interior, and landscaped views depicting the project aesthetic.'))}</p>
              <div class="gallery-grid" data-gallery-group>
                {gallery_html}
              </div>
              <p class="gallery-note">Click any photo to view full screen. Visual renders are illustrative architectural previews.</p>
            </div>

            <div class="content-card">
              <h2>Location &amp; Connectivity</h2>
              <p>{ICONS['pin']} <strong>{e(p['microLocation'])}</strong></p>
              <p>{e(p['connectivity'])}</p>
            </div>

            <div class="content-card">
              <h2>{e(p['shortName'])} — Frequently Asked Questions</h2>
              <div class="faq-list" style="margin-top:14px;">{faq_html}</div>
            </div>
          </div>

          <aside class="project-sidebar-card" aria-label="Direct Enquiry">
            <h2>Get Price Sheet &amp; Plans</h2>
            <p class="sub">Direct callback / WhatsApp from {PHONE_DISPLAY} for {e(p['shortName'])}.</p>
            <div id="inlineFormWrap">
              <form id="inlineProjectForm" novalidate>
                <input type="hidden" name="project" value="{e(p['name'])}" />
                <div class="form-grid" style="grid-template-columns:1fr;">
                  <div class="form-group">
                    <label for="sideName">Full Name *</label>
                    <input class="form-control" id="sideName" name="name" type="text" autocomplete="name" placeholder="Enter your name" required />
                  </div>
                  <div class="form-group">
                    <label for="sidePhone">Mobile / WhatsApp Number *</label>
                    <input class="form-control" id="sidePhone" name="phone" type="tel" autocomplete="tel" placeholder="+91 98XXXXXXXX" required />
                  </div>
                  <div class="form-group">
                    <label for="sideConfig">Preference</label>
                    <select class="form-control" id="sideConfig" name="config">
                      {''.join(f'<option value="{e(c)}">{e(c)}</option>' for c in p['configs'])}
                      <option value="Site Visit / Floor Plan">Site Visit / Floor Plan</option>
                    </select>
                  </div>
                  <div class="form-group">
                    <label for="sideNote">Note (optional)</label>
                    <textarea class="form-control" id="sideNote" name="note" rows="2" placeholder="Ask about RERA docs, payment plan, or visit slot"></textarea>
                  </div>
                </div>
                <div class="form-action-row">
                  <button type="submit" class="btn btn-bronze" style="width:100%;">Send Enquiry</button>
                  <a href="{PHONE_HREF}" class="btn btn-outline" style="width:100%;">{ICONS['phone']} Call {PHONE_DISPLAY}</a>
                </div>
                <p class="form-note">Independent advisory preview — no email spam, phone &amp; WhatsApp only.</p>
              </form>
            </div>
          </aside>
        </div>
      </div>
    </section>

    <section class="section section-soft">
      <div class="container">
        <div class="section-head">
          <div>
            <div class="section-kicker">Explore More</div>
            <h2 class="section-title">Related Prestige Projects</h2>
          </div>
          <a class="btn btn-outline btn-sm" href="/projects/">View All {len(PROJECTS)} Projects</a>
        </div>
        <div class="projects-grid">{rel_html}</div>
      </div>
    </section>
  </main>
{footer_html(prefix)}
{widgets_and_modals_html(p['id'])}
  <script src="{prefix}shared.js?v={ASSET_VER}" defer></script>
</body>
</html>
"""
        write_file(f"projects/{p['id']}/index.html", out)

def build_blogs():
    cards = "\n".join(blog_card_static(b, "../") for b in BLOGS)
    schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL_PLACEHOLDER}/"},
            {"@type": "ListItem", "position": 2, "name": "Blogs", "item": f"{BASE_URL_PLACEHOLDER}/blogs/"}
        ]
    }
    index_out = f"""{head_html(
        'Prestige Project Blogs — RERA, Noida & Buyer Guides',
        'Buyer guides on Sector 150 Noida Expressway, UP-RERA verification and Indirapuram NH-24 vs Noida Expressway for Prestige Group homebuyers.',
        '../',
        'assets/corridor-aerial.jpg',
        schema,
        canonical_path='/blogs/'
    )}
<body>
{header_html('../', 'blogs')}
  <main id="main-content">
    <section class="subpage-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">Home</a><span class="sep">/</span><span aria-current="page">Blogs</span>
        </nav>
        <div class="section-kicker" style="color:#E7CCA0;">Research &amp; Market Guides</div>
        <h1 class="subpage-title">NCR Expressway Blogs &amp; Buyer Guides</h1>
        <p class="subpage-lead">In-depth, search-friendly articles explaining Sector 150 zoning, Greater Noida RERA status, Indirapuram township phase comparisons, and verified UP-RERA checks for Delhi NCR homebuyers.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="insights-grid">{cards}</div>
        <div class="content-card" style="margin-top:36px;">
          <h2>Quick NCR Buyer Research Hub</h2>
          <p>Before paying any booking or Expression of Interest (EOI) amount in Noida, Greater Noida, or Indirapuram, cross-check the project registration number directly on <strong>up-rera.in</strong>, compare carpet area against super built-up area, and review complete all-inclusive cost sheets including GST, PLC, parking, and stamp duty.</p>
          <p>Explore our live directories: <a href="/projects/prestige-bougainvillea-gardens/" style="text-decoration:underline; font-weight:600;">Prestige Bougainvillea Gardens (Sector 150, Noida)</a> &middot; <a href="/3-bhk-flats/" style="text-decoration:underline; font-weight:600;">3 BHK Flats</a> &middot; <a href="/corridors/" style="text-decoration:underline; font-weight:600;">Noida, NH-24 &amp; Gurugram Corridors</a> &middot; <a href="/projects/" style="text-decoration:underline; font-weight:600;">All Projects</a>.</p>
        </div>
      </div>
    </section>
  </main>
{footer_html('../')}
{widgets_and_modals_html('prestige-bougainvillea-gardens')}
  <script src="../shared.js?v={ASSET_VER}" defer></script>
</body>
</html>
"""
    write_file("blogs/index.html", index_out)

    for b in BLOGS:
        prefix = "../../"
        rel_projects = [p for p in PROJECTS if p["id"] in b["related_projects"]]
        rel_html = "\n".join(project_card_static(p, prefix) for p in rel_projects)
        def _block(para):
            if isinstance(para, str):
                return f"<p>{e(para)}</p>"
            if "h2" in para:
                return f"<h2>{e(para['h2'])}</h2>"
            if "h3" in para:
                return f"<h3>{e(para['h3'])}</h3>"
            if "p" in para:
                return f"<p>{e(para['p'])}</p>"
            if "p_bold" in para:
                return f"<p><strong>{e(para['p_bold'][0])}</strong>{e(para['p_bold'][1])}</p>"
            if "cta_line" in para:
                return (f'<p class="blog-docx-cta"><strong>{e(para["cta_line"])}</strong> '
                        f'<a href="{PHONE_HREF}">{PHONE_DISPLAY}</a> | '
                        f'<a href="https://wa.me/918799756026" target="_blank" rel="noopener">WhatsApp</a></p>')
            if "link_line" in para:
                return f'<p class="blog-docx-cta"><a href="{e(para["href"])}">{e(para["link_line"])}</a></p>'
            if "img" in para:
                return (f'<figure class="blog-figure"><img src="{prefix}{e(para["img"])}" width="1600" height="900" '
                        f'loading="eager" decoding="async" alt="{e(para.get("alt", ""))}" />'
                        f'<figcaption>{e(para.get("caption", ""))}</figcaption></figure>')
            if "table" in para:
                rows = para["table"]
                head = "".join(f"<th>{e(c)}</th>" for c in rows[0])
                body = "\n".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
                return f'<div class="blog-table-wrap"><table class="blog-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
            if "ul" in para:
                return '<ul class="detail-highlights blog-list">' + "".join(f"<li>{e(i)}</li>" for i in para["ul"]) + "</ul>"
            if "cta" in para:
                proj = b["related_projects"][0] if b.get("related_projects") else "prestige-bougainvillea-gardens"
                wa = WA_BASE + quote(f"Hi, I want details about Prestige Bougainvillea Gardens, Sector 150 Noida. ({para['cta']})")
                return (f'<div class="blog-inline-cta"><strong>{e(para["cta"])}</strong>'
                        f'<a class="btn btn-bronze btn-sm" href="{PHONE_HREF}">{PHONE_DISPLAY}</a>'
                        f'<a class="btn btn-outline btn-sm" href="{wa}" target="_blank" rel="noopener">WhatsApp</a>'
                        f'<button class="btn btn-outline btn-sm" type="button" data-open-enquiry data-enquiry-project="{e(proj)}" '
                        f'data-enquiry-intent="{e(para["cta"])}">Enquire</button></div>')
            if "html" in para:
                return f"<p>{para['html']}</p>"
            return ""
        if b.get("verbatim_blocks"):
            sections_html = "\n".join(_block(para) for para in b["verbatim_blocks"])
        else:
            sections_html = "\n".join(
                f"<h2>{e(h2)}</h2>\n" + "\n".join(_block(para) for para in paras)
                for h2, paras in b["sections"]
            )
        faqs = b.get("faqs", [])
        faq_html = ""
        if faqs and not b.get("verbatim_blocks"):
            faq_html = '<h2>Frequently Asked Questions</h2>\n' + "\n".join(
                f'<div class="faq-item"><h3>{e(q)}</h3><p>{e(a)}</p></div>' for q, a in faqs)
        schema_art = {
            "@context": "https://schema.org",
            "@graph": [
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL_PLACEHOLDER}/"},
                        {"@type": "ListItem", "position": 2, "name": "Blogs", "item": f"{BASE_URL_PLACEHOLDER}/blogs/"},
                        {"@type": "ListItem", "position": 3, "name": b["title"], "item": f"{BASE_URL_PLACEHOLDER}/blogs/{b['slug']}/"}
                    ]
                },
                {
                    "@type": "BlogPosting",
                    "headline": b["title"],
                    "description": b["seo_desc"],
                    "datePublished": b["date"],
                    "dateModified": b["date"],
                    "inLanguage": "en-IN",
                    "mainEntityOfPage": f"{BASE_URL}/blogs/{b['slug']}/",
                    "author": {"@type": "Organization", "name": SITE_NAME, "url": f"{BASE_URL}/"},
                    "publisher": {"@type": "Organization", "name": SITE_NAME, "url": f"{BASE_URL}/", "logo": f"{BASE_URL}/android-chrome-512x512.png"},
                    "image": f"{BASE_URL}/{b['image']}"
                }
            ]
        }
        if faqs:
            schema_art["@graph"].append({
                "@type": "FAQPage",
                "mainEntity": [{"@type": "Question", "name": q,
                                "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs],
            })
        takeaways_html = ""
        if b.get("takeaways"):
            takeaways_html = ('<div class="blog-takeaways"><h2>Key Takeaways</h2>'
                              '<ul class="detail-highlights" style="margin:8px 0 0;">'
                              + "".join(f"<li>{e(t)}</li>" for t in b["takeaways"]) + "</ul></div>")
        cta_banner_html = ""
        if not b.get("verbatim_blocks"):
            cta_banner_html = f'''<div class="cta-banner" style="margin-top:34px;">
          <div>
            <h3>Need Verified Floor Plans or UP-RERA Links?</h3>
            <p>Connect directly via phone or WhatsApp for honest NCR corridor guidance.</p>
          </div>
          <div class="cta-banner-actions">
            <a class="btn btn-bronze" href="{PHONE_HREF}">{ICONS['phone']} {PHONE_DISPLAY}</a>
            <button class="btn btn-ghost-light" type="button" data-open-enquiry data-enquiry-project="{e(b['related_projects'][0]) if b.get('related_projects') else 'prestige-bougainvillea-gardens'}" data-enquiry-intent="Article Consultation Request">Request Callback</button>
          </div>
        </div>'''
        art_out = f"""{head_html(b['seo_title'], b['seo_desc'], prefix, b['image'], schema_art, canonical_path="/blogs/"+b["slug"]+"/", og_type='article')}
<body>
{header_html(prefix, 'blogs')}
  <main id="main-content">
    <section class="subpage-hero">
      <div class="container blog-shell">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">Home</a><span class="sep">/</span>
          <a href="/blogs/">Blogs</a><span class="sep">/</span>
          <span aria-current="page">{e(b['tag'])}</span>
        </nav>
        <div class="blog-meta-bar">
          <span class="badge badge-priority">{e(b['tag'])}</span>
          <span>Published {e(b['date'])}</span>
          <span>&middot; {e(b['read_time'])}</span>
        </div>
        <h1 class="subpage-title">{e(b['title'])}</h1>
        <p class="subpage-lead">{e(b.get('subtitle') or b['excerpt'])}</p>
      </div>
    </section>

    <article class="section">
      <div class="container blog-shell blog-prose">
        <img class="blog-hero-img" src="{prefix}{e(b['image'])}" width="1008" height="567" fetchpriority="high" alt="{e(b['image_alt'])}" />
        {f'<p class="blog-hero-caption">{e(b["hero_caption"])}</p>' if b.get("hero_caption") else ""}
        {takeaways_html}
        {sections_html}
        {faq_html}
        {cta_banner_html}
      </div>
    </article>

    <section class="section section-soft">
      <div class="container">
        <div class="section-head">
          <div>
            <div class="section-kicker">Mentioned Projects</div>
            <h2 class="section-title">Explore Individual Project Pages</h2>
          </div>
          <a class="btn btn-outline btn-sm" href="/blogs/">All Blogs</a>
        </div>
        <div class="projects-grid">{rel_html}</div>
      </div>
    </section>
  </main>
{footer_html(prefix)}
{widgets_and_modals_html('prestige-bougainvillea-gardens')}
  <script src="{prefix}shared.js?v={ASSET_VER}" defer></script>
</body>
</html>
"""
        write_file(f"blogs/{b['slug']}/index.html", art_out)

def build_corridors_page():
    prefix = "../"
    noida_cards = "\n".join(project_card_static(p, prefix) for p in PROJECTS if p["corridor"] == "noida-expressway")
    nh24_cards = "\n".join(project_card_static(p, prefix) for p in PROJECTS if p["corridor"] == "nh24-indirapuram")
    ggn_cards = "\n".join(project_card_static(p, prefix) for p in PROJECTS if p["corridor"] == "gurugram")

    c_faqs = [
        ("Which corridor has UP-RERA registered Prestige projects today?", "NH-24 / Indirapuram (The Prestige City) currently holds three UP-RERA registered residential phases: Oakwood (UPRERAPRJ986134/04/2025), Mulberry (UPRERAPRJ470993/04/2025), and Mayflower (UPRERAPRJ430385/07/2025)."),
        ("What is the connectivity between Noida Expressway, Yamuna Expressway and Jewar Airport?", "Sector 150 connects directly onto the Noida–Greater Noida Expressway and Aqua Line Metro (Sector 148), linking smoothly southward into the Yamuna Expressway toward Noida International Airport (Jewar)."),
        ("Are there active Prestige launches on Greater Noida West or Yamuna Expressway?", "No active RERA-registered Prestige launch currently sits directly on Greater Noida West or Yamuna Expressway. Buyers can register for verified early launch alerts on +91 87997 56026.")
    ]
    faq_html = "\n".join(f"""
      <div class="faq-item {'open' if idx == 0 else ''}">
        <h3 style="margin:0;">
          <button class="faq-trigger" type="button" aria-expanded="{'true' if idx == 0 else 'false'}" aria-controls="cfaq-{idx}">
            <span>{e(q)}</span>
            <span class="faq-icon" aria-hidden="true">+</span>
          </button>
        </h3>
        <div class="faq-panel" id="cfaq-{idx}" {'style="max-height:260px;"' if idx == 0 else ''}>
          <p>{e(a)}</p>
        </div>
      </div>""" for idx, (q, a) in enumerate(c_faqs))

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL_PLACEHOLDER}/"},
                    {"@type": "ListItem", "position": 2, "name": "Corridors", "item": f"{BASE_URL_PLACEHOLDER}/corridors/"}
                ]
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in c_faqs
                ]
            }
        ]
    }

    out = f"""{head_html(
        'Prestige Projects by Corridor — Noida, NH-24 & Gurugram',
        'Prestige Group projects across Noida–Greater Noida Expressway Sector 150, NH-24 Indirapuram, Yamuna Expressway outlook and Gurugram, with RERA status.',
        prefix,
        'assets/corridor-aerial.jpg',
        schema,
        canonical_path='/corridors/'
    )}
<body data-project-name="Delhi NCR Expressway Corridors">
{header_html(prefix, 'corridors')}
  <main id="main-content">
    <section class="subpage-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">Home</a><span class="sep">/</span><span aria-current="page">Corridors</span>
        </nav>
        <div class="section-kicker" style="color:#E7CCA0;">Location Overview</div>
        <h1 class="subpage-title">Noida, Yamuna, NH-24 &amp; Gurugram Corridors</h1>
        <p class="subpage-lead">Compare every major Delhi NCR expressway micro-market where Prestige Group is active or expanding — with clear RERA status and airport/metro connectivity.</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        <div class="corridor-visual">
          <div class="corridor-visual-overlay">
            <div class="corridor-visual-copy">
              <div class="corridor-tags" aria-label="Featured micro-markets">
                <span class="corridor-tag">Noida Expressway</span>
                <span class="corridor-tag">NH-24</span>
                <span class="corridor-tag">Greater Noida</span>
                <span class="corridor-tag">Yamuna Expressway</span>
                <span class="corridor-tag">Gurugram</span>
              </div>
              <h3>Stay Updated on Upcoming Launches &amp; RERA Releases</h3>
              <p>Register with your mobile number to receive verified announcements as new phases open across key expressway markets.</p>
              <div class="hero-cta-row">
                <button class="btn btn-bronze" type="button" data-open-enquiry data-enquiry-project="expressway-alert" data-enquiry-intent="Get Latest Launch Updates">Register for Updates</button>
                <a class="btn btn-ghost-light" href="{PHONE_HREF}">{ICONS['phone']} {PHONE_DISPLAY}</a>
              </div>
            </div>
          </div>
          <div class="corridor-visual-media">
            <img src="{prefix}assets/corridor-aerial.jpg" width="1344" height="756" fetchpriority="high" alt="Real night photograph of Greater Noida Expressway with illuminated highway lanes" />
          </div>
        </div>

        <div class="section-head" style="margin-top:52px;">
          <div>
            <div class="section-kicker">Noida–Greater Noida Expressway</div>
            <h2 class="section-title">Sector 150, Noida</h2>
          </div>
          <p class="section-desc">Low-density green sports-city corridor with Aqua Line Metro (Sector 148), DND South Delhi link, and direct southward access to Yamuna Expressway &amp; Jewar Airport.</p>
        </div>
        <div class="projects-grid">{noida_cards}</div>

        <div class="section-head" style="margin-top:64px;">
          <div>
            <div class="section-kicker">Delhi–Meerut &amp; EPE Link</div>
            <h2 class="section-title">NH-24 · Indirapuram / Siddharth Vihar</h2>
          </div>
          <p class="section-desc">Home to the 62.5+ acre integrated township The Prestige City with three UP-RERA registered residential phases and planned Forum retail.</p>
        </div>
        <div class="projects-grid">{nh24_cards}</div>

        <div class="section-head" style="margin-top:64px;">
          <div>
            <div class="section-kicker">Dwarka Expressway &amp; New Gurgaon</div>
            <h2 class="section-title">Gurugram Pipeline</h2>
          </div>
          <p class="section-desc">Two major disclosed residential parcels — Sector 92 (17.21 acres JDA) and Sector 109 (17.14 acres) — awaiting official HARERA registration.</p>
        </div>
        <div class="projects-grid">{ggn_cards}</div>
      </div>
    </section>

    <section class="section section-soft">
      <div class="container">
        <div class="section-head">
          <div>
            <div class="section-kicker">Corridor FAQs</div>
            <h2 class="section-title">Frequently Asked Questions</h2>
          </div>
        </div>
        <div class="faq-list">{faq_html}</div>
      </div>
    </section>
  </main>
{footer_html(prefix)}
{widgets_and_modals_html('prestige-bougainvillea-gardens')}
  <script src="{prefix}shared.js?v={ASSET_VER}" defer></script>
</body>
</html>
"""
    write_file("corridors/index.html", out)


CATEGORIES = [
    {"slug": "2-bhk-flats", "name": "2 BHK Flats", "match": lambda p: "2 BHK" in p["configs"],
     "intro": "Compare every Prestige Group project on this website that offers 2 BHK flats. Each project card shows its location, configuration, indicative price or Price on Request, and current RERA status, and every card opens a dedicated project page with highlights, connectivity and FAQs. Prices marked indicative are subject to change — request the latest cost sheet and floor plan on call or WhatsApp before booking, and verify the active RERA registration on the respective state RERA portal."},
    {"slug": "3-bhk-flats", "name": "3 BHK Flats", "match": lambda p: "3 BHK" in p["configs"],
     "intro": "Compare every Prestige Group project on this website that offers 3 BHK flats, from NCR townships to Bengaluru, Mumbai, Hyderabad, Chennai and Goa. Each card shows location, configuration, indicative price or Price on Request, and RERA status, and opens a dedicated project page with highlights, connectivity and FAQs. Request the latest cost sheet and floor plan on call or WhatsApp, and verify the active RERA registration on the respective state RERA portal before booking."},
    {"slug": "4-bhk-flats", "name": "4 BHK Flats", "match": lambda p: "4 BHK" in p["configs"],
     "intro": "Compare every Prestige Group project on this website that offers 4 BHK flats for larger families and upgraders. Each card shows location, configuration, indicative price or Price on Request, and RERA status, and opens a dedicated project page with highlights, connectivity and FAQs. Request the latest cost sheet, floor plan and payment plan on call or WhatsApp, and verify the active RERA registration on the respective state RERA portal before booking."},
    {"slug": "5-bhk-flats", "name": "5 BHK Flats", "match": lambda p: "5 BHK" in p["configs"],
     "intro": "Compare every Prestige Group project on this website that offers 5 BHK flats and large-format luxury residences. Each card shows location, configuration, indicative price or Price on Request, and RERA status, and opens a dedicated project page with highlights, connectivity and FAQs. Availability in this segment is limited — request current inventory, floor plans and cost sheets on call or WhatsApp, and verify RERA registration on the state portal before booking."},
    {"slug": "residential-projects", "name": "Residential Projects", "match": lambda p: p["type"] in ("residential", "township"),
     "intro": "Browse all Prestige Group residential projects and integrated townships listed on this independent channel-partner website — 2, 3, 4 and 5 BHK flats across Noida, Indirapuram, Gurugram, Bengaluru, Mumbai, Hyderabad, Chennai and Goa. Every project opens its own page with configuration, indicative price or Price on Request, RERA status, connectivity and FAQs. Verify active RERA registration on the respective state portal and request the latest cost sheet before booking."},
    {"slug": "commercial-projects", "name": "Commercial Projects", "match": lambda p: p["type"] == "commercial",
     "intro": "Browse Prestige Group commercial projects listed on this independent channel-partner website, including Forum retail destinations and the wider tech-park, office and hospitality portfolio. Commercial availability, leasing terms and phase timelines are shared on request — call or WhatsApp for current details, and verify statutory registrations for the specific asset before any financial commitment."},
]

def category_faqs(cat, matches):
    names = ", ".join(p["name"] for p in matches[:5])
    more = f" and {len(matches) - 5} more listed below" if len(matches) > 5 else ""
    return [
        (f"How many {cat['name']} options are listed here?",
         f"{len(matches)} Prestige Group project(s) on this website currently match {cat['name']}: {names}{more}. Open any project card for its dedicated page with configuration, RERA status and connectivity."),
        (f"Are prices for these {cat['name']} final?",
         f"No. Prices shown are indicative and subject to change, and several projects are Price on Request. Request the latest unit-wise cost sheet and floor plan on {PHONE_DISPLAY} before booking."),
        ("Is this the official Prestige Group website?",
         "No. This is an independent channel-partner information website, not the official corporate website of Prestige Estates Projects Ltd. Verify active RERA registration on the respective state RERA portal before making any financial commitment."),
    ]

def build_category_pages():
    for cat in CATEGORIES:
        matches = sorted([p for p in PROJECTS if cat["match"](p)], key=lambda x: x["priorityRank"])
        prefix = "../"
        faqs = category_faqs(cat, matches)
        cards = "\n".join(project_card_static(p, prefix, is_lead=(i == 0)) for i, p in enumerate(matches))
        if not matches:
            cards = f'''<div class="content-card"><h2>No matching projects right now</h2>
            <p>No Prestige Group project on this website currently matches {e(cat['name'])}. Register your requirement and we will alert you when a matching launch is announced.</p>
            <button class="btn btn-bronze" type="button" data-open-enquiry data-enquiry-intent="{e(cat['name'])} — Launch Alert">Register Requirement</button></div>'''
        other_links = "\n".join(
            f'<li><a href="/{c["slug"]}/">{e(c["name"])}</a></li>'
            for c in CATEGORIES if c["slug"] != cat["slug"])
        faq_html = "\n".join(f"""
          <div class="faq-item {'open' if idx == 0 else ''}">
            <h3 style="margin:0;"><button class="faq-trigger" type="button" aria-expanded="{'true' if idx == 0 else 'false'}" aria-controls="catfaq-{idx}"><span>{e(q)}</span><span class="faq-icon" aria-hidden="true">+</span></button></h3>
            <div class="faq-panel" id="catfaq-{idx}" {'style="max-height:260px;"' if idx == 0 else ''}><p>{e(a)}</p></div>
          </div>""" for idx, (q, a) in enumerate(faqs))
        schema = {"@context": "https://schema.org", "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": cat["name"], "item": f"{BASE_URL}/{cat['slug']}/"}]},
            {"@type": "ItemList", "name": f"Prestige Group {cat['name']}", "numberOfItems": len(matches),
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["name"], "url": f"{BASE_URL}/projects/{p['id']}/"} for i, p in enumerate(matches)]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
        ]}
        title = f"{cat['name']} | Prestige Group — Price & RERA" if len(f"{cat['name']} | Prestige Group Projects — Price & RERA") > 60 else f"{cat['name']} | Prestige Group Projects — Price & RERA"
        cat_label = cat['name'] if 'BHK' in cat['name'] else cat['name'].lower()
        desc = f"{len(matches)} Prestige Group {cat_label} options with Noida, NCR & India locations, indicative price / Price on Request & RERA status. Call {PHONE_DISPLAY}."
        if len(desc) > 158:
            desc = f"{len(matches)} Prestige Group {cat_label} options with location, indicative price / Price on Request & RERA status. Call {PHONE_DISPLAY}."
        og_img = matches[0]["image"] if matches else "assets/hero-sec150.jpg"
        selected = matches[0]["id"] if matches else "prestige-bougainvillea-gardens"
        out = f"""{head_html(title, desc, prefix, og_img, schema, canonical_path='/' + cat['slug'] + '/')}
<body>
{header_html(prefix, cat['slug'].split('-')[0] if cat['slug'].endswith('projects') else '')}
  <main id="main-content">
    <section class="subpage-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">Home</a><span class="sep">/</span><span aria-current="page">{e(cat['name'])}</span>
        </nav>
        <div class="section-kicker" style="color:#E7CCA0;">Prestige Group Projects</div>
        <h1 class="subpage-title">{e(cat['name'])}</h1>
        <p class="subpage-lead">{e(cat['intro'])}</p>
        <div class="hero-cta-row">
          <button class="btn btn-bronze" type="button" data-open-enquiry data-enquiry-project="{e(selected)}" data-enquiry-intent="{e(cat['name'])} — Price Sheet">Get Price Sheet</button>
          <a class="btn btn-whatsapp" href="{WA_BASE}{quote('Hi, please share Prestige ' + cat['name'] + ' options with price and RERA status.')}" target="_blank" rel="noopener noreferrer">{ICONS['wa_sm']} WhatsApp</a>
          <a class="btn btn-ghost-light" href="{PHONE_HREF}">{ICONS['phone']} {PHONE_DISPLAY}</a>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="result-count" aria-live="polite">Showing {len(matches)} projects</div>
        <div class="projects-grid">{cards}</div>
      </div>
    </section>
    <section class="section section-soft">
      <div class="container">
        <div class="section-head"><div>
          <div class="section-kicker">Browse More</div>
          <h2 class="section-title">Explore Other Categories</h2>
        </div></div>
        <nav aria-label="Project categories"><ul class="footer-links" style="columns:2; max-width:640px;">{other_links}
          <li><a href="/projects/">All Projects</a></li>
          <li><a href="/blogs/">Blogs &amp; Buyer Guides</a></li>
        </ul></nav>
        <div class="section-head" style="margin-top:48px;"><div>
          <div class="section-kicker">Common Questions</div>
          <h2 class="section-title">{e(cat['name'])} — FAQs</h2>
        </div></div>
        <div class="faq-list">{faq_html}</div>
      </div>
    </section>
  </main>
{footer_html(prefix)}
{widgets_and_modals_html(selected)}
  <script src="{prefix}shared.js?v={ASSET_VER}" defer></script>
</body>
</html>
"""
        write_file(f"{cat['slug']}/index.html", out)


LOCATION_HUBS = [
    {
        "slug": "prestige-projects-noida",
        "nav_label": "Prestige Projects in Noida",
        "title": "Prestige Projects in Noida | Sec 150, 3 BHK & RERA",
        "desc": "Explore Prestige projects in Noida Sector 150 Expressway & nearby Indirapuram NH-24 — 2, 3 & 4 BHK, RERA checks & floor plans. Call 8799756026.",
        "h1": "Prestige Projects in Noida — Sector 150 & Expressway Guide",
        "kicker": "Noida Expressway Hub",
        "lead": "Compare Prestige Group’s marquee Sector 150 Noida Expressway residential development alongside the closest UP-RERA registered Prestige City phases just minutes from Noida Electronic City (Sector 62/63).",
        "image": "assets/hero-sec150.jpg",
        "match": lambda p: p["corridor"] in ("noida-expressway", "nh24-indirapuram"),
        "intro_heading": "Why Sector 150 & NH-24 Anchor Prestige Buyers in Noida",
        "intro_paras": [
            "Prestige Bougainvillea Gardens (~15 acres) represents Prestige Group’s flagship Noida–Greater Noida Expressway entry in green, low-density Sector 150 — linked to Aqua Line Sector 148 Metro and the Yamuna–Jewar Airport corridor.",
            "Buyers who prioritize immediate UP-RERA registered township phases near Noida Sector 62/63 also compare Oakwood, Mulberry, and Mayflower at The Prestige City Indirapuram (NH-24) directly below."
        ],
        "faqs": [
            ("Which is the flagship Prestige project in Noida?", "Prestige Bougainvillea Gardens in Sector 150 along the Noida–Greater Noida Expressway (~15 acres, 2, 3 & 4 BHK layouts). Always verify the latest UP-RERA registration and cost sheet directly on up-rera.in before booking."),
            ("Are there UP-RERA registered Prestige 3 BHK flats near Noida?", "Yes. Oakwood (UPRERAPRJ986134/04/2025), Mulberry (UPRERAPRJ470993/04/2025), and Mayflower (UPRERAPRJ430385/07/2025) at The Prestige City Indirapuram (NH-24) offer 3 BHK options with convenient access to Noida Sector 62/63."),
            ("How can I get floor plans and latest cost sheets?", "Call or WhatsApp +91 87997 56026 for project comparisons, UP-RERA verification links, and guided site visit scheduling.")
        ],
    },
    {
        "slug": "prestige-projects-greater-noida",
        "nav_label": "Prestige Greater Noida",
        "title": "Prestige Projects Greater Noida | RERA Status & Guide",
        "desc": "Honest UP-RERA check on Prestige projects in Greater Noida & Sigma 3 plus nearest Noida Expressway & Indirapuram phases. Call 8799756026.",
        "h1": "Prestige Projects in Greater Noida — RERA Status & Closest Options",
        "kicker": "Greater Noida & Yamuna Belt",
        "lead": "Fact-checked UP-RERA status for buyers searching Prestige Group in Greater Noida, Sigma 3, or Yamuna Expressway — plus the closest active NCR Prestige developments you can inspect today.",
        "image": "assets/corridor-aerial.jpg",
        "match": lambda p: p["corridor"] in ("noida-expressway", "nh24-indirapuram"),
        "intro_heading": "UP-RERA Status in Greater Noida & Sigma 3 (January 2027)",
        "intro_paras": [
            "Market chatter frequently mentions potential Prestige land parcels around Sigma 3 or Omicron in Greater Noida. At present, there is no independently confirmed active UP-RERA registration directly inside Greater Noida West, Sigma 3, or along Yamuna Expressway for a Prestige residential launch.",
            "Avoid transferring any booking or EOI payment for unverified parcels without seeing an active registration certificate on up-rera.in. Meanwhile, the closest Prestige developments serving the Greater Noida–Expressway belt are listed below."
        ],
        "faqs": [
            ("Is there a confirmed Prestige project launched in Greater Noida Sigma 3?", "No active UP-RERA registered Prestige residential launch is currently confirmed directly in Sigma 3 or Greater Noida West. Verify any claim directly on up-rera.in before paying any EOI."),
            ("What is the closest Prestige project to Greater Noida?", "Prestige Bougainvillea Gardens in Sector 150 sits directly on the Noida–Greater Noida Expressway connecting smoothly into Pari Chowk and Greater Noida, followed by the UP-RERA registered phases at The Prestige City Indirapuram (NH-24)."),
            ("Can I get verified alerts if a Greater Noida phase gets UP-RERA?", "Yes — call or WhatsApp +91 87997 56026 to register for verified launch notifications only after official state RERA filings appear.")
        ],
    },
    {
        "slug": "prestige-projects-indirapuram",
        "nav_label": "Prestige Indirapuram",
        "title": "The Prestige City Indirapuram | RERA, 2-5 BHK & Phases",
        "desc": "Explore Oakwood, Mulberry, Mayflower & Forum Retail at The Prestige City Indirapuram NH-24: UP-RERA IDs, 2-5 BHK & Noida link. Call 8799756026.",
        "h1": "The Prestige City, Indirapuram (NH-24) — All Phases",
        "kicker": "62.5+ Acre Integrated Township",
        "lead": "Three UP-RERA registered residential clusters — Oakwood, Mulberry, and Mayflower — plus planned Forum retail along Delhi–Meerut Expressway (NH-24) with rapid access to Noida Electronic City.",
        "image": "assets/hero-indirapuram.jpg",
        "match": lambda p: p["corridor"] == "nh24-indirapuram",
        "intro_heading": "Compare All Active UP-RERA Phases on NH-24",
        "intro_paras": [
            "The Prestige City Indirapuram anchors Prestige Group’s active NCR residential footprint across a 62.5+ acre integrated master plan connecting NH-24, Vaishali, Anand Vihar, East Delhi, and Noida Sector 62/63.",
            "Compare each registered cluster below and verify exact carpet areas, sanctioned floor counts, and completion timelines directly on up-rera.in."
        ],
        "faqs": [
            ("What are the UP-RERA numbers for The Prestige City Indirapuram?", "Oakwood: UPRERAPRJ986134/04/2025, Mulberry: UPRERAPRJ470993/04/2025, and Mayflower: UPRERAPRJ430385/07/2025 (proposed completion Nov 2029; verify directly on up-rera.in)."),
            ("Which phase offers 5 BHK residences?", "Mayflower @ The Prestige City covers larger 3, 4 & 5 BHK layouts, while Oakwood and Mulberry focus on 2, 3 & 4 BHK configurations."),
            ("How far is it from Noida?", "The township sits along NH-24 with fast arterial connectivity to Noida Electronic City (Sector 62/63) and the Eastern Peripheral Expressway.")
        ],
    },
    {
        "slug": "prestige-new-projects-ncr",
        "nav_label": "New Projects NCR",
        "title": "Prestige New Projects Delhi NCR (2027) | RERA & Prices",
        "desc": "All new & upcoming Prestige Group projects in Delhi NCR — Noida Sector 150, Indirapuram NH-24 & Gurugram Sec 92/109. Call 8799756026.",
        "h1": "Prestige New & Upcoming Projects in Delhi NCR (2027)",
        "kicker": "Delhi NCR Portfolio",
        "lead": "Track every Prestige residential, township, and retail development across Noida Expressway, NH-24 Indirapuram, New Gurgaon (Sector 92), and Dwarka Expressway (Sector 109) with transparent RERA status.",
        "image": "assets/proj-noida-metro.jpg",
        "match": lambda p: p["regionGroup"] == "ncr",
        "intro_heading": "How to Evaluate New Launches vs Registered Phases in NCR",
        "intro_paras": [
            "Delhi NCR buyers comparing 2027 Prestige launches should separate active UP-RERA registered clusters (Oakwood, Mulberry & Mayflower on NH-24) from newer launch / pipeline developments across Sector 150 Noida and Gurugram (Sector 92 & 109).",
            "Always confirm active state RERA registration on up-rera.in or harera.gov.in alongside carpet-area cost sheets before paying any booking amount."
        ],
        "faqs": [
            ("Which Prestige NCR projects have active RERA registrations?", "Oakwood (UPRERAPRJ986134/04/2025), Mulberry (UPRERAPRJ470993/04/2025), and Mayflower (UPRERAPRJ430385/07/2025) on NH-24 Indirapuram carry verified active UP-RERA IDs. Check up-rera.in for the latest status of Sector 150 Noida and harera.gov.in for Gurugram."),
            ("Are pre-launch prices final?", "No. Indicative pre-launch bands exclude applicable GST, PLC, floor rise, parking, maintenance deposits, and stamp duty. Request a full official cost sheet on +91 87997 56026."),
            ("How can I book a guided NCR site visit?", "Call or WhatsApp +91 87997 56026 to schedule visits across Noida Expressway, Indirapuram NH-24, or request updates for Gurugram launches.")
        ],
    },
]

def build_location_hub_pages():
    prefix = "../"
    for hub in LOCATION_HUBS:
        matches = sorted([p for p in PROJECTS if hub["match"](p)], key=lambda x: x["priorityRank"])
        cards = "\n".join(project_card_static(p, prefix, is_lead=(i == 0)) for i, p in enumerate(matches))
        faq_html = "\n".join(f"""
          <div class="faq-item {'open' if idx == 0 else ''}">
            <h3 style="margin:0;"><button class="faq-trigger" type="button" aria-expanded="{'true' if idx == 0 else 'false'}" aria-controls="hfaq-{idx}"><span>{e(q)}</span><span class="faq-icon" aria-hidden="true">+</span></button></h3>
            <div class="faq-panel" id="hfaq-{idx}" {'style="max-height:260px;"' if idx == 0 else ''}><p>{e(a)}</p></div>
          </div>""" for idx, (q, a) in enumerate(hub["faqs"]))
        other_hubs = "\n".join(
            f'<li><a href="/{h["slug"]}/">{e(h["nav_label"])}</a></li>'
            for h in LOCATION_HUBS if h["slug"] != hub["slug"]
        )
        schema = {"@context": "https://schema.org", "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": hub["nav_label"], "item": f"{BASE_URL}/{hub['slug']}/"}]},
            {"@type": "ItemList", "name": hub["h1"], "numberOfItems": len(matches),
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["name"], "url": f"{BASE_URL}/projects/{p['id']}/"} for i, p in enumerate(matches)]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in hub["faqs"]]},
        ]}
        selected = matches[0]["id"] if matches else "prestige-bougainvillea-gardens"
        paras_html = "\n".join(f"<p>{e(para)}</p>" for para in hub["intro_paras"])
        out = f"""{head_html(hub['title'], hub['desc'], prefix, hub['image'], schema, canonical_path='/' + hub['slug'] + '/')}
<body data-project-name="{e(hub['nav_label'])}">
{header_html(prefix, 'corridors')}
  <main id="main-content">
    <section class="subpage-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">Home</a><span class="sep">/</span><span aria-current="page">{e(hub['nav_label'])}</span>
        </nav>
        <div class="section-kicker" style="color:#E7CCA0;">{e(hub['kicker'])}</div>
        <h1 class="subpage-title">{e(hub['h1'])}</h1>
        <p class="subpage-lead">{e(hub['lead'])}</p>
        <div class="hero-cta-row">
          <button class="btn btn-bronze" type="button" data-open-enquiry data-enquiry-project="{e(selected)}" data-enquiry-intent="{e(hub['nav_label'])} — Price Sheet">Get Floor Plans &amp; Price Sheet</button>
          <a class="btn btn-whatsapp" href="{WA_BASE}{quote('Hi, please share details & UP-RERA info for ' + hub['nav_label'] + '.')}" target="_blank" rel="noopener noreferrer">{ICONS['wa_sm']} WhatsApp</a>
          <a class="btn btn-ghost-light" href="{PHONE_HREF}">{ICONS['phone']} {PHONE_DISPLAY}</a>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="content-card" style="margin-bottom:32px;">
          <h2>{e(hub['intro_heading'])}</h2>
          {paras_html}
        </div>
        <div class="result-count" aria-live="polite">Showing {len(matches)} relevant NCR projects</div>
        <div class="projects-grid">{cards}</div>
      </div>
    </section>
    <section class="section section-soft">
      <div class="container">
        <div class="section-head"><div>
          <div class="section-kicker">Explore Related Hubs</div>
          <h2 class="section-title">Other NCR Locations &amp; Guides</h2>
        </div></div>
        <nav aria-label="Related NCR pages"><ul class="footer-links" style="columns:2; max-width:680px;">{other_hubs}
          <li><a href="/3-bhk-flats/">3 BHK Flats</a></li>
          <li><a href="/blogs/prestige-3-bhk-noida-indirapuram-guide/">3 BHK Noida &amp; Indirapuram Guide</a></li>
          <li><a href="/blogs/prestige-greater-noida-rera-status/">Greater Noida RERA Fact-Check</a></li>
        </ul></nav>
        <div class="section-head" style="margin-top:44px;"><div>
          <div class="section-kicker">Common Questions</div>
          <h2 class="section-title">{e(hub['nav_label'])} — FAQs</h2>
        </div></div>
        <div class="faq-list">{faq_html}</div>
      </div>
    </section>
  </main>
{footer_html(prefix)}
{widgets_and_modals_html(selected)}
  <script src="{prefix}shared.js?v={ASSET_VER}" defer></script>
</body>
</html>
"""
        write_file(f"{hub['slug']}/index.html", out)


TRUST_PAGES = [
    ("about", "About Prestige Project India | NCR Property Guide",
     "About Prestige Project India: independent information guide covering Prestige Group residential & commercial projects across Delhi NCR & India. Call 8799756026.",
     "About Prestige Project India", "Transparency & Editorial Purpose",
     f"""<div class="content-card">
          <h2>Who We Are</h2>
          <p><strong>Prestige Project India</strong> is an independent information website and property guide helping Delhi NCR and pan-India homebuyers compare Prestige Group residential enclaves, integrated townships, retail spaces, and commercial developments in one structured place.</p>
          <p><strong>Important Notice:</strong> This website is <strong>not the official corporate website</strong> of Prestige Estates Projects Ltd. (Prestige Group). For official corporate disclosures, investor relations, or direct developer communication, please visit <code>prestigeconstructions.com</code>.</p>
        </div>
        <div class="content-card">
          <h2>How We Approach Project Research &amp; RERA</h2>
          <ul class="detail-highlights">
            <li>We clearly separate projects displaying active state RERA registration numbers (such as Oakwood, Mulberry, and Mayflower at The Prestige City Indirapuram) from pre-launch or pipeline parcels.</li>
            <li>Indicative price bands shown on this website are non-binding reference ranges — buyers should always request official unit-wise cost sheets including GST, PLC, parking, and stamp duty.</li>
            <li>We encourage every buyer to independently verify promoter filings, sanctioned floor plans, and possession dates directly on <strong>up-rera.in</strong>, HARERA, K-RERA, MahaRERA, TG-RERA, TNRERA, or Goa RERA before paying any booking amount.</li>
          </ul>
        </div>
        <div class="content-card">
          <h2>Get in Touch</h2>
          <p>For floor plans, project comparisons, UP-RERA verification links, or guided NCR site visits, call or WhatsApp <strong>{PHONE_DISPLAY}</strong>, or visit our <a href="/contact/" style="text-decoration:underline; font-weight:600;">Contact page</a>.</p>
        </div>"""),
    ("contact", "Contact Prestige Project India | Noida & NCR Desk",
     "Call or WhatsApp +91 87997 56026 for Prestige Noida Sector 150, Indirapuram NH-24 & Gurugram floor plans, RERA verification & site visits.",
     "Contact Us — Noida & NCR Enquiries", "Direct Phone & WhatsApp Support",
     f"""<div class="project-content-grid">
          <div>
            <div class="content-card">
              <h2>Phone &amp; WhatsApp Desk</h2>
              <p>Connect directly for floor plan PDFs, side-by-side phase comparisons, UP-RERA verification links, and NCR site visit coordination across Noida Expressway, Indirapuram NH-24, and Greater Noida.</p>
              <p style="font-size:22px; font-weight:700; margin:16px 0;"><a href="{PHONE_HREF}" style="color:var(--obsidian);">{PHONE_DISPLAY}</a></p>
              <div class="hero-cta-row">
                <a class="btn btn-whatsapp" href="{WA_BASE}{quote('Hi, I would like details about Prestige projects in Delhi NCR.')}" target="_blank" rel="noopener noreferrer">{ICONS['wa_sm']} Chat on WhatsApp</a>
                <a class="btn btn-outline" href="{PHONE_HREF}">{ICONS['phone']} Call Now</a>
              </div>
              <p style="margin-top:18px; font-size:14px; color:var(--ink-subtle);"><strong>Coverage:</strong> Noida (Sector 150 &amp; Expressway) · Indirapuram Extn / NH-24 · Greater Noida · Gurugram<br/><strong>Official Corporate Website:</strong> For direct developer queries, visit prestigeconstructions.com.</p>
            </div>
          </div>
          <aside class="project-sidebar-card" aria-label="Callback Request Form">
            <h2>Request a Callback</h2>
            <p class="sub">Share your requirement and connect instantly on WhatsApp or phone.</p>
            <div id="inlineFormWrap">
              <form id="inlineProjectForm" novalidate>
                <input type="hidden" name="project" value="General NCR Enquiry" />
                <div class="form-grid" style="grid-template-columns:1fr;">
                  <div class="form-group">
                    <label for="cName">Full Name *</label>
                    <input class="form-control" id="cName" name="name" type="text" autocomplete="name" placeholder="Enter your name" required />
                  </div>
                  <div class="form-group">
                    <label for="cPhone">Mobile / WhatsApp Number *</label>
                    <input class="form-control" id="cPhone" name="phone" type="tel" autocomplete="tel" placeholder="+91 98XXXXXXXX" required />
                  </div>
                  <div class="form-group">
                    <label for="cConfig">Looking For</label>
                    <select class="form-control" id="cConfig" name="config">
                      <option value="2 BHK">2 BHK</option>
                      <option value="3 BHK" selected>3 BHK</option>
                      <option value="4+ BHK">4+ BHK</option>
                      <option value="Commercial / Retail">Commercial / Retail</option>
                      <option value="Site Visit / RERA Details">Site Visit / RERA Details</option>
                    </select>
                  </div>
                  <div class="form-group">
                    <label for="cNote">Preferred Location / Note</label>
                    <textarea class="form-control" id="cNote" name="note" rows="2" placeholder="e.g. Sector 150 Noida or Indirapuram NH-24"></textarea>
                  </div>
                </div>
                <div class="form-action-row">
                  <button type="submit" class="btn btn-bronze" style="width:100%;">Request Callback</button>
                </div>
                <p class="form-note">By submitting, you agree to our <a href="/privacy-policy/" style="text-decoration:underline;">Privacy Policy</a>.</p>
              </form>
            </div>
          </aside>
        </div>"""),
    ("privacy-policy", "Privacy Policy | Prestige Project India",
     "Privacy Policy for prestigeprojectindia.com — how enquiry form details, WhatsApp interactions, and analytics cookies are handled.",
     "Privacy Policy", "Data Handling & Consent",
     f"""<div class="content-card">
          <p><strong>Effective Date:</strong> January 2, 2027</p>
          <h2>1. Information You Provide</h2>
          <p>When you submit an enquiry form or tap WhatsApp/Call links on <strong>prestigeprojectindia.com</strong>, you may voluntarily share your name, mobile number, preferred city, configuration (2/3/4/5 BHK or commercial), and optional enquiry notes.</p>
          <h2>2. How We Use Information</h2>
          <p>Submitted contact details are used solely to respond to your property enquiry, share requested brochures/floor plans/RERA verification links, or coordinate site visits. We do not sell your personal phone number to unrelated third-party spam lists.</p>
          <h2>3. Analytics &amp; Cookies</h2>
          <p>This website uses Google Tag Manager (<code>GTM-NCK9SJ9H</code>) to understand aggregate page visits, form interaction counts, and button clicks (such as WhatsApp/phone taps). No personal names or phone numbers are intentionally sent inside analytics events.</p>
          <h2>4. Third-Party Links</h2>
          <p>Clicking WhatsApp links opens WhatsApp (governed by WhatsApp’s privacy policy). External links to state RERA portals are governed by their respective government policies.</p>
          <h2>5. Deletion &amp; Opt-Out Requests</h2>
          <p>To request removal of your enquiry details or stop callback follow-ups, call or message us on <strong>{PHONE_DISPLAY}</strong>.</p>
        </div>"""),
    ("terms", "Terms of Use & Disclaimer | Prestige Project India",
     "Terms of use, independent information website disclaimer, trademark notice, and RERA verification guidance for prestigeprojectindia.com.",
     "Terms of Use & Disclaimer", "Important Legal Notice",
     f"""<div class="content-card">
          <p><strong>Effective Date:</strong> January 2, 2027</p>
          <h2>1. Independent Information Website</h2>
          <p><strong>prestigeprojectindia.com</strong> is an independent information website and is <strong>not the official corporate website</strong> of Prestige Estates Projects Ltd. (Prestige Group).</p>
          <h2>2. Trademarks &amp; Visuals</h2>
          <p>All project names, logos, trademarks, and developer track-record metrics belong to their respective owners and are displayed strictly for informational reference. Selected imagery consists of illustrative architectural previews alongside openly licensed photography (Wikimedia Commons).</p>
          <h2>3. Indicative Pricing &amp; RERA Verification</h2>
          <p>All prices, configurations, areas, timelines, and specifications displayed on this website are indicative and subject to revision without prior notice. Listings marked as pre-launch or pending RERA should not be treated as formal allotment offers. Buyers must independently verify active registrations on <strong>up-rera.in</strong>, HARERA, K-RERA, MahaRERA, TG-RERA, TNRERA, or Goa RERA before making any financial commitment.</p>
          <h2>4. Limitation of Liability</h2>
          <p>Information is provided on an “as-is” basis for research convenience. No content on this website constitutes legal, tax, or investment advice. For enquiries or corrections, contact <strong>{PHONE_DISPLAY}</strong>.</p>
        </div>"""),
]

def build_trust_pages():
    prefix = "../"
    for slug, title, desc, h1, kicker, body_html in TRUST_PAGES:
        schema = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": h1, "item": f"{BASE_URL}/{slug}/"}
        ]}
        out = f"""{head_html(title, desc, prefix, 'assets/hero-sec150.jpg', schema, canonical_path='/' + slug + '/')}
<body data-project-name="{e(SITE_NAME)}">
{header_html(prefix, '')}
  <main id="main-content">
    <section class="subpage-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">Home</a><span class="sep">/</span><span aria-current="page">{e(h1)}</span>
        </nav>
        <div class="section-kicker" style="color:#E7CCA0;">{e(kicker)}</div>
        <h1 class="subpage-title">{e(h1)}</h1>
      </div>
    </section>
    <section class="section">
      <div class="container">
        {body_html}
      </div>
    </section>
  </main>
{footer_html(prefix)}
{widgets_and_modals_html('prestige-bougainvillea-gardens')}
  <script src="{prefix}shared.js?v={ASSET_VER}" defer></script>
</body>
</html>
"""
        write_file(f"{slug}/index.html", out)


def build_sitemap_and_robots():
    urls = [
        (f"{BASE_URL_PLACEHOLDER}/", "1.0", "weekly"),
        (f"{BASE_URL_PLACEHOLDER}/projects/", "0.9", "weekly"),
        (f"{BASE_URL_PLACEHOLDER}/corridors/", "0.9", "weekly"),
        (f"{BASE_URL_PLACEHOLDER}/blogs/", "0.8", "weekly"),
    ]
    for h in LOCATION_HUBS:
        urls.append((f"{BASE_URL}/{h['slug']}/", "0.9", "weekly"))
    for p in PROJECTS:
        prio = "0.9" if p["regionGroup"] == "ncr" else "0.7"
        urls.append((f"{BASE_URL_PLACEHOLDER}/projects/{p['id']}/", prio, "weekly"))
    for c in CATEGORIES:
        urls.append((f"{BASE_URL}/{c['slug']}/", "0.9", "weekly"))
    for b in BLOGS:
        urls.append((f"{BASE_URL_PLACEHOLDER}/blogs/{b['slug']}/", "0.8", "monthly"))
    for slug, *_ in TRUST_PAGES:
        urls.append((f"{BASE_URL}/{slug}/", "0.5", "monthly"))

    img_by_url = {f"{BASE_URL}/projects/{p['id']}/": p for p in PROJECTS}
    def _item(u, prio, freq):
        proj = img_by_url.get(u)
        img = ""
        if proj:
            img = (f"<image:image><image:loc>{BASE_URL}/{proj['image']}</image:loc>"
                   f"<image:title>{e(proj['name'])} — {e(proj['microLocation'])}</image:title></image:image>")
        return f"  <url><loc>{u}</loc><lastmod>{LASTMOD}</lastmod><changefreq>{freq}</changefreq><priority>{prio}</priority>{img}</url>"
    xml_items = "\n".join(_item(u, prio, freq) for u, prio, freq in urls)
    write_file(
        "sitemap.xml",
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n{xml_items}\n</urlset>\n'
    )
    llms = [f"# {SITE_NAME}", "",
            "> Independent channel-partner guide to Prestige Group projects in India. Not the official Prestige Estates website. Prices are indicative / Price on Request; verify RERA registration on the respective state RERA portal. Enquiries: +91 87997 56026 (call / WhatsApp).", "",
            "## NCR Locations"]
    llms += [f"- [{h['nav_label']}]({BASE_URL}/{h['slug']}/)" for h in LOCATION_HUBS]
    llms += ["", "## Categories"]
    llms += [f"- [{c['name']}]({BASE_URL}/{c['slug']}/)" for c in CATEGORIES]
    llms += ["", "## Projects"]
    llms += [f"- [{p['name']}]({BASE_URL}/projects/{p['id']}/): {p['microLocation']}; {', '.join(p['configs'])}; {p['priceDisplay']}; RERA: {p['reraNumber']}" for p in PROJECTS]
    llms += ["", "## Guides"]
    llms += [f"- [{b['title']}]({BASE_URL}/blogs/{b['slug']}/)" for b in BLOGS]
    llms += ["", "## Information"]
    llms += [f"- [{slug.replace('-', ' ').title()}]({BASE_URL}/{slug}/)" for slug, *_ in TRUST_PAGES]
    write_file("llms.txt", "\n".join(llms) + "\n")
    write_file(
        "robots.txt",
        "User-agent: *\nAllow: /\nAllow: /projects/\nAllow: /blogs/\nAllow: /corridors/\n"
        + "".join(f"Allow: /{h['slug']}/\n" for h in LOCATION_HUBS)
        + "".join(f"Allow: /{c['slug']}/\n" for c in CATEGORIES)
        + "\nUser-agent: OAI-SearchBot\nAllow: /\n"
        + "\nUser-agent: Claude-SearchBot\nAllow: /\n"
        + "\nUser-agent: PerplexityBot\nAllow: /\n"
        + f"\nSitemap: {BASE_URL}/sitemap.xml\n"
    )

if __name__ == "__main__":
    build_home()
    build_projects_index()
    build_corridors_page()
    build_project_pages()
    build_blogs()
    build_category_pages()
    build_location_hub_pages()
    build_trust_pages()
    build_sitemap_and_robots()
    print(f"Generated: {len(LOCATION_HUBS)} NCR hubs + {len(TRUST_PAGES)} trust pages + {len(CATEGORIES)} category pages + 1 home + 1 projects index + 1 corridors page + {len(PROJECTS)} project pages + 1 blogs index + {len(BLOGS)} blog pages + sitemap.xml + robots.txt")
