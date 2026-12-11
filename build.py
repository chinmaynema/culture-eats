#!/usr/bin/env python3
"""Builds the culture eats website into ./_site

To add a blog post: create a new .md file in /posts (copy an existing one for the
format at the top), commit it, and the site rebuilds automatically.
"""
import datetime as dt
import html
import json
import math
import os
import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
CFG = json.loads((ROOT / "site.json").read_text())
SITE_URL = CFG["url"].rstrip("/")
YEAR = dt.date.today().year

FOUNDER_IMG = "/assets/img/chinmay-nema.webp"
FOUNDER_AVATAR = "/assets/img/chinmay-nema-avatar.webp"


def unsplash(pid, w=1600, h=None):
    """Image URL for a stock photo id: 'pexels:12345' (Pexels) or 'photo-...' (Unsplash)."""
    if pid.startswith("/") or pid.startswith("http"):
        return pid
    if pid.startswith("pexels:"):
        n = pid.split(":", 1)[1]
        q = f"https://images.pexels.com/photos/{n}/pexels-photo-{n}.jpeg?auto=compress&cs=tinysrgb&fit=crop&w={w}"
        return q + (f"&h={h}" if h else "")
    q = f"https://images.unsplash.com/{pid}?auto=format&fit=crop&w={w}&q=80"
    if h:
        q += f"&h={h}"
    return q


def esc(s):
    return html.escape(s, quote=True)


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("&", "and")).strip("-")


# ---------------------------------------------------------------- icons
_I = {
    "arrow": '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "quote": None,
    "clipboard": '<rect x="8" y="2.5" width="8" height="4" rx="1.2"/><path d="M16 4.5h2a2 2 0 0 1 2 2V20a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6.5a2 2 0 0 1 2-2h2"/><path d="M8.5 11.5h7M8.5 15.5h7"/>',
    "cog": '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
    "presentation": '<path d="M3 3.5h18"/><rect x="4" y="3.5" width="16" height="11" rx="1.5"/><path d="M12 14.5v3M8.5 21l3.5-3.5 3.5 3.5"/><path d="M8 11l2.5-2.5 2 2L16 7"/>',
    "chart": '<path d="M3 3v18h18"/><rect x="7" y="12" width="3" height="6" rx="1"/><rect x="12" y="8" width="3" height="10" rx="1"/><rect x="17" y="5" width="3" height="13" rx="1"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8"/><path d="M18.5 14.2A6.5 6.5 0 0 1 21.5 20"/>',
    "trend": '<path d="m3 17 6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
    "heart": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/>',
    "compass": '<circle cx="12" cy="12" r="9.5"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
    "target": '<circle cx="12" cy="12" r="9.5"/><circle cx="12" cy="12" r="5.5"/><circle cx="12" cy="12" r="1.5"/>',
    "footprints": '<path d="M4 16v-2.4C4 11.5 3 10.5 3 8c0-2.7 1.5-6 4.5-6C9.4 2 10 3.8 10 5.5c0 3.1-2 5.7-2 8.7V16a2 2 0 1 1-4 0Z"/><path d="M20 20v-2.4c0-2.1 1-3.1 1-5.6 0-2.7-1.5-6-4.5-6-1.9 0-2.5 1.8-2.5 3.5 0 3.1 2 5.7 2 8.7V20a2 2 0 1 0 4 0Z"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "wallet": '<path d="M19 7V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-3"/><path d="M21 8h-5a3 3 0 0 0 0 6h5z"/><circle cx="16" cy="11" r=".6"/>',
    "door": '<path d="M13 4h5a2 2 0 0 1 2 2v14"/><path d="M2 20h20"/><path d="M13 3.5 5 5v15h8z"/><circle cx="10" cy="12.5" r=".7"/>',
    "flag": '<path d="M4 22V4"/><path d="M4 4s1.5-1.5 5-1.5S14 5 17.5 5 20 4 20 4v10s-1 1-2.5 1S12.5 12.5 9 12.5 4 14 4 14"/>',
    "message": '<path d="M21 12a8.5 8.5 0 0 1-12.4 7.6L3 21l1.4-5.4A8.5 8.5 0 1 1 21 12z"/><path d="M8 10.5h8M8 14h5"/>',
    "megaphone": '<path d="M3 10v4a1 1 0 0 0 1 1h3l6 4V5L7 9H4a1 1 0 0 0-1 1z"/><path d="M16.5 8.5a5 5 0 0 1 0 7"/><path d="M19.5 5.5a9 9 0 0 1 0 13"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "hash": '<path d="M5 9h14M5 15h14M10 3 8 21M16 3l-2 18"/>',
    "sparkles": '<path d="M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
    "shield": '<path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M9 13h6M9 17h6"/>',
    "rocket": '<path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2.1-.1-2.9a2.2 2.2 0 0 0-2.9-.1z"/><path d="M12 15 9 12a22 22 0 0 1 2-4A12.9 12.9 0 0 1 22 2c0 2.7-.8 7.5-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3 2-4c1.6-1.1 5 0 5 0M12 15v5s3-.6 4-2c1.1-1.6 0-5 0-5"/>',
    "user-check": '<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="m16 11 2 2 4-4"/>',
    "gauge": '<path d="M12 14l4-4"/><path d="M3.3 19a10 10 0 1 1 17.4 0"/>',
    "smile": '<circle cx="12" cy="12" r="9.5"/><path d="M8 14s1.5 2 4 2 4-2 4-2"/><path d="M9 9h.01M15 9h.01"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
    "mail": '<rect x="2.5" y="4.5" width="19" height="15" rx="2"/><path d="m3 6 9 7 9-7"/>',
    "coffee": '<path d="M17 8h1a4 4 0 0 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4z"/><path d="M6 2v3M10 2v3M14 2v3"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/>',
    "send": '<path d="m22 2-7 20-4-9-9-4z"/><path d="M22 2 11 13"/>',
    "calendar": '<rect x="3" y="4.5" width="18" height="17" rx="2"/><path d="M16 2.5v4M8 2.5v4M3 10h18"/>',
    "clock": '<circle cx="12" cy="12" r="9.5"/><path d="M12 6.5V12l3.5 2"/>',
    "book": '<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/><path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>',
}
_FILLED = {
    "linkedin": '<path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/>',
    "x": '<path d="M18.9 1.2h3.7l-8 9.2L24 22.8h-7.4l-5.8-7.6-6.6 7.6H.5l8.6-9.8L0 1.2h7.6l5.2 6.9zm-1.3 19.4h2L6.5 3.3H4.3z"/>',
    "whatsapp": '<path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2.1-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.2-.3-.3-.6-.4zM12 21.8a9.9 9.9 0 0 1-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4A9.8 9.8 0 1 1 12 21.8zm8.4-18.3A11.8 11.8 0 0 0 1.7 17.7L0 24l6.4-1.7a11.8 11.8 0 0 0 5.6 1.4c6.5 0 11.9-5.3 11.9-11.8 0-3.2-1.2-6.1-3.5-8.4z"/>',
    "facebook": '<path d="M24 12.07C24 5.4 18.63 0 12 0S0 5.4 0 12.07C0 18.1 4.39 23.1 10.13 24v-8.44H7.08v-3.49h3.04V9.41c0-3.02 1.8-4.7 4.54-4.7 1.31 0 2.68.24 2.68.24v2.97h-1.5c-1.5 0-1.96.93-1.96 1.89v2.26h3.33l-.53 3.49h-2.8V24C19.62 23.1 24 18.1 24 12.07z"/>',
    "quote": '<path d="M9.6 5C5.9 6.6 3.5 9.6 3.5 13.6V19h6.4v-6.3H6.6c0-2.6 1.4-4.5 4-5.6zm10.9 0c-3.7 1.6-6.1 4.6-6.1 8.6V19h6.4v-6.3h-3.3c0-2.6 1.4-4.5 4-5.6z"/>',
    "rss": '<path d="M4 4.5a15.5 15.5 0 0 1 15.5 15.5h-3A12.5 12.5 0 0 0 4 7.5zm0 6a9.5 9.5 0 0 1 9.5 9.5h-3A6.5 6.5 0 0 0 4 13.5zM6 16a2 2 0 1 1 0 4 2 2 0 0 1 0-4z"/>',
}


def icon(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    if name in _FILLED:
        return f'<svg{c} viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">{_FILLED[name]}</svg>'
    return (f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_I[name]}</svg>')


# ---------------------------------------------------------------- posts
# Search-engine titles and descriptions for posts. A new post can instead set
# 'seo_title:' and 'description:' in its own front matter.
POST_SEO = {
    'involve-your-team-in-building-the-org-culture': ("How to Involve Your Team in Building Your Startup's Culture",
        'Treat org culture as a product and your team as its users. How founders can co-create culture with their team and use culture champions.'),
    'the-right-performance-review-process-for-your-startup': ('How to Design the Right Performance Review Process for Your Startup',
        'Why performance reviews matter at a startup, and the objectives and constraints to weigh when designing a review process that fits your team.'),
    'use-catchphrases-to-build-org-culture': ('Use Catchphrases to Build Org Culture (with Examples)',
        'How catchphrases align teams around goals, values and behaviours, with examples from Amazon, Pixar, Zappos and CultFit and tips to create your own.'),
    'make-org-culture-a-daily-habit-at-your-startup': ('How to Make Org Culture a Daily Habit at Your Startup',
        'Practical ways to turn your values into daily habits: All Hands, Slack channels, policies, rituals and culture champions.'),
    'do-you-measure-your-org-culture': ('How to Measure Org Culture: Team NPS, Manager NPS and More',
        "Six ways to measure your startup's org culture, from Team NPS and Manager NPS to team surveys, process adherence and onboarding scores."),
    'founders-willingness-to-build-a-culture': ("Why a Founder's Willingness Decides a Startup's Culture",
        "No HR policy can make up for a founder who doesn't prioritise culture. Why founder conviction is the biggest driver of org culture."),
    'when-is-the-right-time-to-focus-on-culture': ('When Should a Startup Start Building Its Culture?',
        'Culture takes hold from Day 1 and is hard to change later. Why founders should focus on it early, and why around 20 people is the right stage.'),
    'there-s-nothing-called-over-communication': ("Startup Communication: Why There's No Such Thing as Over-communication",
        'The communication channels every growing startup needs, from All Hands to one-on-ones, and tips to run them well.'),
    'culture-is-more-than-just-a-good-work-environment': ('Company Culture Is More Than a Good Work Environment',
        'Culture is the set of values your whole team lives every day, like being data-first or close to customers. Why it drives business success.'),
    'how-to-define-ideal-values-behaviours-for-your-org': ('How to Define Company Values and Behaviours for Your Startup',
        "A practical guide to defining your startup's core values and behaviours, and driving them through All Hands, feedback and onboarding."),
    'use-product-thinking-to-build-your-org-culture': ("Use Product Thinking to Build Your Startup's Org Culture",
        'Treat org culture like a product: your team is the customer and Team NPS the metric. Launch, measure and iterate to find the right culture.'),
}


# Cover photos for posts (overrides the 'image:' line in each post file).
POST_IMAGES = {
    'involve-your-team-in-building-the-org-culture': ('pexels:4623462', 'A team discussing ideas on a wall of sticky notes'),
    'the-right-performance-review-process-for-your-startup': ('pexels:4308164', 'Two colleagues discussing notes at a wooden table'),
    'use-catchphrases-to-build-org-culture': ('photo-1702047109910-43af92894dc1', 'A team bumping fists together over a table'),
    'make-org-culture-a-daily-habit-at-your-startup': ('pexels:16323438', 'A team working on laptops in an open office'),
    'do-you-measure-your-org-culture': ('photo-1758873269317-51888e824b28', 'A team discussing notes around an office table'),
    'founders-willingness-to-build-a-culture': ('pexels:4623507', 'Colleagues shaking hands across a meeting table'),
    'when-is-the-right-time-to-focus-on-culture': ('photo-1781246212288-7fa538344718', 'A startup team meeting around a conference table with laptops'),
    'there-s-nothing-called-over-communication': ('pexels:7413887', 'Colleagues laughing together in a meeting'),
    'culture-is-more-than-just-a-good-work-environment': ('pexels:7658270', 'Three colleagues smiling in the office'),
    'how-to-define-ideal-values-behaviours-for-your-org': ('photo-1758873268631-fa944fc5cad2', 'Four colleagues standing together in their office'),
    'use-product-thinking-to-build-your-org-culture': ('photo-1787647559651-feeb17fb13d1', 'A product team reviewing colour swatches and designs'),
}


def parse_post(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    body = m.group(2).strip()
    meta["slug"] = path.stem
    if path.stem in POST_IMAGES:
        meta["image"], meta["image_alt"] = POST_IMAGES[path.stem]
    if path.stem in POST_SEO:
        meta.setdefault("seo_title", POST_SEO[path.stem][0])
        meta.setdefault("description", POST_SEO[path.stem][1])
    meta["date"] = dt.date.fromisoformat(meta["date"])
    meta["categories"] = [c.strip() for c in meta.get("categories", "").split(",") if c.strip()]
    words = len(re.findall(r"\w+", body))
    meta["words"] = words
    meta["read"] = max(1, math.ceil(words / 220))
    if "updated" in meta:
        meta["updated"] = dt.date.fromisoformat(meta["updated"])
    html_body = markdown.markdown(body, extensions=["sane_lists", "smarty"], output_format="html5")
    html_body = html_body.replace("<p>{{habit-loop}}</p>", HABIT_LOOP)
    meta["html"] = html_body
    first = next(p for p in body.split("\n\n") if p.strip() and not p.startswith(("{{", ">", "#", "-", "*", "!")))
    plain = re.sub(r"[*_`]|\[([^\]]+)\]\([^)]+\)", lambda mm: mm.group(1) or "", first).strip()
    meta["excerpt"] = plain
    meta["desc"] = meta.get("description") or ((plain[:157] + "…") if len(plain) > 160 else plain)
    meta["url"] = f"/post/{meta['slug']}/"
    return meta


HABIT_LOOP = """<figure class="habit-loop"><svg viewBox="0 0 520 360" role="img" aria-label="Habit Loop to build the desired Org Culture: Cue, Routine, Reward">
<defs><marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="#1a56b8"/></marker></defs>
<circle cx="260" cy="185" r="120" fill="none" stroke="#c7d6f3" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>
<path d="M300 72 A120 120 0 0 1 372 230" fill="none" stroke="#1a56b8" stroke-width="3" marker-end="url(#ah)"/>
<path d="M345 272 A120 120 0 0 1 175 272" fill="none" stroke="#1a56b8" stroke-width="3" marker-end="url(#ah)"/>
<path d="M148 230 A120 120 0 0 1 220 72" fill="none" stroke="#1a56b8" stroke-width="3" marker-end="url(#ah)"/>
<text x="260" y="172" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-weight="800" font-size="20" fill="#0a1f44">Habit Loop</text>
<text x="260" y="196" text-anchor="middle" font-family="Inter, sans-serif" font-size="14" fill="#47536b">to build the desired</text>
<text x="260" y="216" text-anchor="middle" font-family="Inter, sans-serif" font-size="14" fill="#47536b">Org Culture</text>
<g font-family="Plus Jakarta Sans, sans-serif" font-weight="700" font-size="16">
<circle cx="260" cy="65" r="30" fill="#f4a51c"/><text x="260" y="71" text-anchor="middle" fill="#0a1f44">Cue</text>
<circle cx="364" cy="245" r="38" fill="#1a56b8"/><text x="364" y="251" text-anchor="middle" fill="#fff">Routine</text>
<circle cx="156" cy="245" r="38" fill="#0a1f44"/><text x="156" y="251" text-anchor="middle" fill="#fff">Reward</text>
</g></svg></figure>"""

POSTS = sorted((parse_post(p) for p in (ROOT / "posts").glob("*.md")), key=lambda p: p["date"], reverse=True)
CATEGORIES = []
for p in POSTS:
    for c in p["categories"]:
        if c not in CATEGORIES:
            CATEGORIES.append(c)
CAT_ORDER = ["Culture Foundations", "Values & Behaviours", "Communication", "Rituals & Habits",
             "Team & Engagement", "Performance & Growth", "Measuring Culture"]
CATEGORIES.sort(key=lambda c: CAT_ORDER.index(c) if c in CAT_ORDER else 99)


def fmt_date(d):
    return d.strftime("%b %-d, %Y")


# ---------------------------------------------------------------- structured data (schema.org)
ORG_ID = SITE_URL + "/#organization"
PERSON_ID = SITE_URL + "/about/#chinmay-nema"
NAMES = {"/services/": "Services", "/about/": "About", "/contact/": "Contact", "/blog/": "Blog"}
for _p in POSTS:
    NAMES[_p["url"]] = _p["title"]
for _c in CATEGORIES:
    NAMES[f"/blog/category/{slugify(_c)}/"] = _c


def breadcrumbs(path, title):
    if path in ("/", "/404.html") or path not in NAMES:
        return None
    trail = [("Home", "/")]
    if path.startswith("/post/") or path.startswith("/blog/category/"):
        trail.append(("Blog", "/blog/"))
    trail.append((NAMES[path], path))
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE_URL + u} for i, (n, u) in enumerate(trail)]}


def org_schema():
    c = CFG["contact"]
    return {
        "@type": ["Organization", "ProfessionalService"],
        "@id": ORG_ID,
        "name": "culture eats",
        "url": SITE_URL + "/",
        "logo": SITE_URL + "/assets/img/logo-256.png",
        "image": unsplash(CFG["images"]["home_hero"], 1200, 630),
        "description": CFG["description"],
        "slogan": "Culture is not an initiative. Culture is the enabler of all initiatives.",
        "email": c["email"],
        "telephone": c["phone"],
        "areaServed": {"@type": "Country", "name": "India"},
        "founder": {"@id": PERSON_ID},
        "sameAs": [c["linkedin_company"]],
        "knowsAbout": ["Organisational culture", "Startup culture", "Company values and behaviours",
                       "Performance management", "OKRs", "Employee onboarding", "Team NPS",
                       "Internal communication", "Culture champions"],
    }


def person_schema():
    return {
        "@type": "Person",
        "@id": PERSON_ID,
        "name": "Chinmay Nema",
        "jobTitle": "Founder, culture eats",
        "url": SITE_URL + "/about/",
        "image": SITE_URL + FOUNDER_IMG,
        "worksFor": {"@id": ORG_ID},
        "sameAs": [CFG["contact"]["linkedin_founder"]],
        "knowsAbout": ["Organisational culture", "Startup culture", "Building teams at startups"],
    }


def website_schema():
    return {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/", "name": "culture eats",
            "publisher": {"@id": ORG_ID}, "inLanguage": "en-IN"}


def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}}
        for q, a in faqs]}


def faq_block(faqs):
    items = "".join(f'<details class="faq-item"><summary>{esc(q)}</summary><p>{a}</p></details>' for q, a in faqs)
    return f'<div class="faq-list">{items}</div>'


HOME_FAQS = [
    ("What does an org culture consultant do for a startup?",
     "We help founders define their organisation's Purpose, Values and Behaviours, and then make them real through "
     "hiring, onboarding, performance feedback, rewards, OKRs, rituals and communication channels. We also train "
     "leaders and culture champions, and set up metrics like Team NPS so you can track and improve your culture."),
    ("When should a startup start working on its culture?",
     "Culture takes hold from Day 1, whether you focus on it or not, and it is very hard to change later. In our "
     "experience, around 20 team members is the right stage to start actively building it. "
     "<a href=\"/post/when-is-the-right-time-to-focus-on-culture/\">Read more</a>."),
    ("Which startups do you work with?",
     "We work with founders of early and growth stage startups across India, typically teams of 10 to 300 people, "
     "who want to build culture consciously as they scale."),
    ("How do you measure org culture?",
     "We use Team NPS as the north-star metric, along with Manager NPS, team surveys and a Culture Report that "
     "tracks engagement and process adherence. <a href=\"/post/do-you-measure-your-org-culture/\">See how</a>."),
    ("Can we pick only the services we need?",
     "Yes. You can run an end-to-end culture design project, or choose specific services such as your org manifesto, "
     "performance review process or communication channels. If you are unsure what to prioritise, we can advise."),
]


# ---------------------------------------------------------------- layout
NAV = [("Home", "/"), ("Services", "/services/"), ("Blog", "/blog/"), ("About", "/about/")]


def layout(title, body, *, active="", desc=None, path="/", image=None, og_type="website", extra_head="",
           jsonld=None, noindex=False):
    desc = desc or CFG["description"]
    full_title = title if title else "Org Culture Consulting for Startups in India | culture eats"
    image = image or unsplash(CFG["images"]["home_hero"], 1200, 630)
    crumbs = breadcrumbs(path, title)
    graph = (jsonld or []) + ([crumbs] if crumbs else [])
    ld = ""
    if graph:
        ld = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    robots = '<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    nav = "".join(
        f'<li><a href="{u}"{" class=\"active\"" if active == n else ""}>{n}</a></li>' for n, u in NAV)
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}
<link rel="canonical" href="{SITE_URL}{path}">
<meta name="author" content="Chinmay Nema">
<meta property="og:site_name" content="culture eats">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:locale" content="en_IN">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{esc(image)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(full_title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{esc(image)}">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="culture eats blog" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="preconnect" href="https://images.unsplash.com">
<link rel="stylesheet" href="/assets/css/style.css?v={CFG['version']}">
{ld}
{extra_head}
<script async src="https://www.googletagmanager.com/gtag/js?id=G-75LVN22997"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-75LVN22997');</script>
</head>
<body>
<header class="site-header" id="top">
  <div class="container nav">
    <a class="brand" href="/" aria-label="culture eats home"><img src="/assets/img/logo-64.png" alt="culture eats logo" width="34" height="34">culture eats</a>
    <button class="menu-toggle" aria-label="Open menu" aria-expanded="false">{icon('menu')}</button>
    <ul class="nav-links">{nav}<li><a class="btn btn-primary" href="/contact/">Contact Us</a></li></ul>
  </div>
</header>
<main>
{body}
</main>
{footer()}
<div class="toast" id="toast">Link copied</div>
<script src="/assets/js/site.js?v={CFG['version']}" defer></script>
</body>
</html>
"""


def footer():
    c = CFG["contact"]
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="foot-grid">
      <div>
        <a class="brand" href="/"><img src="/assets/img/logo-64.png" alt="" width="34" height="34">culture eats</a>
        <p>We help founders define and build the desired org culture to succeed in their business</p>
      </div>
      <div>
        <h4>Explore</h4>
        <ul><li><a href="/">Home</a></li><li><a href="/services/">Services</a></li><li><a href="/blog/">Blog</a></li><li><a href="/about/">About</a></li><li><a href="/contact/">Contact</a></li></ul>
      </div>
      <div>
        <h4>Topics</h4>
        <ul>{''.join(f'<li><a href="/blog/category/{slugify(cat)}/">{esc(cat)}</a></li>' for cat in CATEGORIES[:5])}</ul>
      </div>
      <div>
        <h4>Get in touch</h4>
        <ul class="foot-contact">
          <li>{icon('mail')}<a href="mailto:{c['email']}">{c['email']}</a></li>
          <li>{icon('phone')}<a href="tel:{c['phone'].replace('-', '')}">{c['phone']}</a></li>
        </ul>
        <div class="foot-social" style="margin-top:16px">
          <a href="{c['linkedin_company']}" aria-label="culture eats on LinkedIn" target="_blank" rel="noopener">{icon('linkedin')}</a>
        </div>
      </div>
    </div>
    <div class="foot-bottom"><span>© {YEAR} by culture eats</span><span>Culture is not an initiative. Culture is the enabler of all initiatives.</span></div>
  </div>
</footer>"""


def post_card(p):
    cat = p["categories"][0] if p["categories"] else ""
    return f"""<a class="card reveal" href="{p['url']}" data-title="{esc(p['title'].lower())}" data-text="{esc(p['excerpt'].lower())}">
  <div class="thumb"><img src="{unsplash(p['image'], 800, 500)}" alt="{esc(p.get('image_alt', ''))}" loading="lazy"></div>
  <div class="body">
    <div class="cat">{esc(cat)}</div>
    <h3>{esc(p['title'])}</h3>
    <p>{esc(p['excerpt'])}</p>
    <div class="meta"><span>{fmt_date(p['date'])}</span><span class="dot"></span><span>{p['read']} min read</span></div>
  </div>
</a>"""


def cta_band():
    return f"""<section class="section-sm"><div class="container">
  <div class="cta reveal">
    <img class="bgimg" src="{unsplash(CFG['images']['cta'], 1600)}" alt="" loading="lazy">
    <h2>Culture is not an initiative.<span>Culture is the enabler of all initiatives.</span></h2>
    <div class="actions"><a class="btn btn-light" href="/contact/">Take Action Now {icon('arrow')}</a></div>
  </div>
</div></section>"""


def founder_block(heading_tag="h2"):
    c = CFG["contact"]
    return f"""<div class="founder">
  <div class="portrait reveal"><img src="{FOUNDER_IMG}" alt="Chinmay Nema, Founder, culture eats" width="520" height="650" loading="lazy"></div>
  <div class="reveal">
    <span class="eyebrow">Founder</span>
    <{heading_tag}>Chinmay Nema</{heading_tag}>
    <div class="role"><a class="icon-link" href="{c['linkedin_founder']}" target="_blank" rel="noopener" aria-label="Chinmay Nema on LinkedIn">{icon('linkedin')}</a></div>
    <p>A startup enthusiast, Chinmay has been a part of multiple zero-to-one and one-to-ten journeys across industries. He was an early team member at CultFit, where he first understood the importance of and the levers for building a good culture. He then co-founded Zecko, where he further developed this thought-process and built the org from scratch.</p>
    <p>A culture evangelist, Chinmay has advised early to mid stage startups on how they can consciously drive the desired behaviours, processes and policies to ensure that as they scale, culture becomes an asset for them instead of an impediment.</p>
  </div>
</div>"""


# ---------------------------------------------------------------- pages
def page_home():
    img = CFG["images"]
    steps = [
        ("clipboard", "Define", "We help you define your organisation's Purpose, Values, Behaviours and Beliefs. Only once you have these written down, will you be able to drive them across"),
        ("cog", "Implement", "We use tools like performance feedback, rewards, OKRs, rituals and communication channels to drive the desired culture and thought-process"),
        ("presentation", "Train", "We train your team, especially the leaders, and also identify \"culture champions\" to help in the adoption of the right practices and habits"),
        ("chart", "Measure", "We implement tracking mechanisms like team NPS, manager NPS, Culture Report for you to measure and improve the culture by identifying gaps"),
    ]
    steps_html = "".join(
        f'<div class="step reveal"><span class="num">0{i+1}</span><div class="ic">{icon(ic)}</div><h3>{t}</h3><p>{esc(d)}</p></div>'
        for i, (ic, t, d) in enumerate(steps))
    tests = [
        ("We were 100 members strong, spread across 8 cities and had started to feel the need to consciously focus on our culture. Chinmay understood the unique requirements of our business and org structure and helped us design a suitable culture.", "Abhishek Singh", "Founder, Apna Mart"),
        ("Chinmay takes a product-thinking based approach to developing the culture, which helped bring structure to the process. Together we were able to identify the key gaps and levers for us, and iteratively, the right solutions as well.", "Rohit Choudhary", "Founder, Seekho"),
        ("Chinmay brought the right balance of philosophy and execution to help us define the desired tenets for our company and then drive them across the org by leveraging multiple tools and processes.", "Pooja Dubey", "Founder, Turnip"),
    ]
    tests_html = "".join(
        f'<figure class="tcard reveal" style="margin:0">{icon("quote", "q")}<p>{esc(q)}</p><figcaption class="who"><span class="avatar">{"".join(w[0] for w in n.split())}</span><span><strong>{n}</strong><span>{r}</span></span></figcaption></figure>'
        for q, n, r in tests)
    latest = "".join(post_card(p) for p in POSTS[:3])
    body = f"""
<section class="hero">
  <div class="container hero-grid">
    <div class="reveal">
      <h1><span class="eyebrow">Org culture consulting for startups in India</span><span class="brandline">culture eats</span><span class="sub">strategy / talent / product for breakfast</span></h1>
      <p class="lead">Helping founders build the right environment, mindset and processes at their startup</p>
      <div class="hero-ctas"><a class="btn btn-primary" href="/contact/">Contact Us {icon('arrow')}</a><a class="btn btn-ghost" href="/services/">View Detailed Services</a></div>
    </div>
    <div class="hero-visual reveal">
      <span class="blob"></span><span class="blob2"></span>
      <div class="photo"><img src="{unsplash(img['home_hero'], 1200)}" alt="A startup team working together on a laptop" fetchpriority="high"></div>
      <div class="float-card"><span class="ic">{icon('star')}</span><p><strong>Trusted by founders</strong>Apna Mart · Seekho · Turnip</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container two-col">
    <blockquote class="bigquote reveal" style="margin:0">{icon('quote', 'q')}<p>No company <b>has</b> a culture;<br>every company <b>is</b> a culture</p><cite>— Peter Thiel</cite></blockquote>
    <div class="reveal">
      <span class="eyebrow">Our definition</span>
      <h2>What we mean by "culture"</h2>
      <p class="lead">It is the sum of all the wanted behaviours that you celebrate minus all the unwanted behaviours that you tolerate.</p>
      <ul class="def-list">
        <li><span class="ic">{icon('smile')}</span><span>A conducive environment for your team to function at its peak</span></li>
        <li><span class="ic">{icon('compass')}</span><span>The right mindset and habits required to succeed in your business, eg. customer obsession, data-first, innovation, process-based</span></li>
      </ul>
    </div>
  </div>
</section>

<section class="band section">
  <img class="bgimg" src="{unsplash(img['home_band'], 1800)}" alt="" loading="lazy">
  <div class="container">
    <div class="narrow center reveal" style="margin:0 auto">
      <h2>All founders agree culture is important. But are you acting accordingly?</h2>
      <p class="lead" style="color:rgba(255,255,255,.82)">Most founders focus only on business, product, marketing and ignore org culture. But culture has a life of its own - even without you realising, it will take hold. There is no dearth of literature on how, in due time, culture eats everything else for breakfast. And it's extremely difficult to change later - even if all team members churn, culture remains intact.</p>
    </div>
    <div class="band-cards">
      <div class="glass reveal"><div class="ic">{icon('users')}</div><h3>Build an A-Team and let them flourish</h3><p>A productive culture attracts the best people and lets them do their best work, becoming a virtuous cycle</p></div>
      <div class="glass reveal"><div class="ic">{icon('trend')}</div><h3>And it makes monetary sense too</h3><p>Lower turnover, higher productivity, more aligned team leading to better probability of right decisions at all levels</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="narrow center reveal" style="margin:0 auto">
      <span class="eyebrow">How we work</span>
      <h2>We help you build the most suitable culture for your startup</h2>
      <p class="lead">We take a product-thinking approach to come up with the best solution for your org, provide you all the resources and tools required and work alongside you to implement the same</p>
    </div>
    <div class="steps">{steps_html}</div>
    <div class="center" style="margin-top:44px"><a class="btn btn-primary" href="/services/">View Detailed Services {icon('arrow')}</a></div>
  </div>
</section>

<section class="section bg-soft"><div class="container">{founder_block()}</div></section>

<section class="section">
  <div class="container">
    <div class="narrow center reveal" style="margin:0 auto"><span class="eyebrow">Kind words</span><h2>What founders say</h2></div>
    <div class="testimonials">{tests_html}</div>
  </div>
</section>

<section class="section bg-soft">
  <div class="container">
    <div class="faq-wrap">
      <div class="reveal"><span class="eyebrow">FAQ</span><h2>Questions founders ask us</h2><p class="lead">Short answers on building culture at a startup. For anything else, <a href="/contact/">reach out</a>.</p></div>
      <div class="reveal">{faq_block(HOME_FAQS)}</div>
    </div>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="section-head reveal"><div><span class="eyebrow">From the blog</span><h2>Our latest insights on how to build a desired culture</h2></div><a class="link-arrow" href="/blog/">All posts {icon('arrow')}</a></div>
    <div class="post-grid">{latest}</div>
  </div>
</section>

{cta_band()}
"""
    return layout("", body, active="Home", path="/",
                  desc="Org culture consulting for startup founders in India. We help 10–300 person teams define values, set up feedback, OKRs and rituals, and measure culture.",
                  jsonld=[org_schema(), website_schema(), person_schema(), faq_schema(HOME_FAQS)])


SERVICES = [
    ("Org Manifesto", "Define the philosophy of your organisation, the operating manual for everyone to follow. All the rest of the initiatives will stem from this. The manifesto can be broken into the following three components.", [
        ("compass", "Purpose", "Start with \"Why\". Why you do what you do. Aligns everyone towards a common mission and provides meaning to work"),
        ("star", "Values", "What you prioritise while taking decisions, launching features, creating a strategy. Inspires and aligns people"),
        ("footprints", "Behaviours", "Habits required to succeed at your org and for the org to succeed. Inspire people to be their best version at work")]),
    ("New Team Members", "Well begun is half done! It's important to onboard only the right people and then make it easy for them to understand the org culture and be bought-into our style of operating.", [
        ("search", "Hiring Process", "Hiring criteria, process, interview checklist, and interviewer training so that you onboard only the best people"),
        ("wallet", "Compensation Policy", "A consistent policy so that you don't make ad-hoc decisions and avoid the trickle-down issues later"),
        ("door", "Onboarding Process", "Ensure a smooth transition into your org, get them an early win, and position them for success")]),
    ("Performance Management", "Your org grows only when your people grow. Set clear goals, give fair feedback and reward consistently, through these three processes.", [
        ("target", "OKR Process", "Ensure alignment of objectives across individuals and teams and better track projects and tasks"),
        ("message", "Feedback Process", "Your org grows only when everyone grows. A robust and unbiased process focussed on the employee"),
        ("sparkles", "Rewards Policy", "A consistent and justified reward policy (increment, bonus, ESOPs) to ensure a satisfied team and low churn")]),
    ("Communication Channels", "Broken communication is usually the biggest culprit of misaligned and dissatisfied teams. Ensure everyone is on the same page and is able to collaborate across teams. There is no such thing as \"over-communication\"!", [
        ("megaphone", "Team All Hands", "A forum to ensure everyone is on the same page, across teams, and aligned with the company priorities"),
        ("eye", "Leadership Team Reviews", "Review progress on initiatives, drive cross-team visibility, discuss dependencies and obstacles"),
        ("hash", "Digital Channels", "Leverage Slack / WhatsApp to ensure the team is updated, engaged, innovating and learning")]),
    ("Daily routine", "Create structures and processes so that the desired traits and habits naturally become a part of your organisation's daily routine, instead of being a forced initiative.", [
        ("calendar", "Rituals", "Events, processes, celebrations, or anything else, that embody the spirit of your culture"),
        ("shield", "Culture Champions", "Identify a team to be the guardians of culture: self-motivated, empathetic, vocal and passionate"),
        ("file", "Policies", "Leaves, reimbursements, performance-improvement, letting-go, and others, which impact employee experience")]),
    ("Training", "Sensitise and train the major stakeholders about the importance of consciously building the desired culture and the levers at their disposal to give shape to it.", [
        ("rocket", "Founders", "Founder's conviction and effort is critical for a desired culture. They must lead by example and constantly reiterate"),
        ("user-check", "Managers", "A manager has the biggest impact on an employee's experience, productivity and growth"),
        ("heart", "Culture Champions", "Culture Champions must be able to maintain and nurture the culture as an ongoing activity")]),
    ("Culture Metrics", "Most companies usually have detailed metrics for everything, except culture. Unless you track it, you will not be able to control it.", [
        ("gauge", "Team NPS", "This is the north-star metric to track and improve. Team shares feedback on the most critical parameters"),
        ("users", "Manager NPS", "Measure effectiveness of managers on high-impact factors and identify areas of improvement for each"),
        ("chart", "Culture Report", "Track important culture metrics like employee engagement and adherence to established processes")]),
]


SERVICE_READING = {
    "Org Manifesto": ["how-to-define-ideal-values-behaviours-for-your-org", "use-catchphrases-to-build-org-culture"],
    "Performance Management": ["the-right-performance-review-process-for-your-startup"],
    "Communication Channels": ["there-s-nothing-called-over-communication"],
    "Daily routine": ["make-org-culture-a-daily-habit-at-your-startup", "involve-your-team-in-building-the-org-culture"],
    "Training": ["founders-willingness-to-build-a-culture"],
    "Culture Metrics": ["do-you-measure-your-org-culture", "use-product-thinking-to-build-your-org-culture"],
}


def services_schema():
    org = org_schema()
    org["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": "Org culture consulting services", "itemListElement": [
        {"@type": "OfferCatalog", "name": t, "description": d, "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": ct, "description": cd,
                                                "areaServed": {"@type": "Country", "name": "India"}}}
            for _, ct, cd in cards]}
        for t, d, cards in SERVICES]}
    return org


def page_services():
    by_slug = {p["slug"]: p for p in POSTS}
    nav = "".join(f'<li><a href="#{slugify(t)}">{i+1}. {t}</a></li>' for i, (t, _, _) in enumerate(SERVICES))
    secs = ""
    for i, (t, d, cards) in enumerate(SERVICES):
        cards_html = "".join(f'<div class="svc-card"><div class="ic">{icon(ic)}</div><h3>{ct}</h3><p>{esc(cd)}</p></div>' for ic, ct, cd in cards)
        reading = [by_slug[s] for s in SERVICE_READING.get(t, []) if s in by_slug]
        read_html = ""
        if reading:
            links = " · ".join(f'<a href="{p["url"]}">{esc(p["title"])}</a>' for p in reading)
            read_html = f'<p class="svc-read">{icon("book")}<span>Related reading: {links}</span></p>'
        secs += f'<section class="svc reveal" id="{slugify(t)}"><div class="svc-head"><span class="n">{i+1}</span><div><h2>{t}</h2><p>{esc(d)}</p></div></div><div class="svc-cards">{cards_html}</div>{read_html}</section>'
    body = f"""
<section class="page-hero">
  <img class="bgimg" src="{unsplash(CFG['images']['services_hero'], 1800)}" alt="">
  <div class="container">
    <span class="eyebrow">Services</span>
    <h1>Org culture consulting for startups</h1>
    <p class="lead">We offer end-to-end services to help startups build the most suitable culture for their organisation and, consequently, a great and lasting company. We first understand your organisation, business requirements, current culture, speak to your team members and then design and implement a solution that caters to your unique needs.</p>
  </div>
</section>
<section class="section-sm bg-soft">
  <div class="container">
    <div class="approaches">
      <div class="approach reveal"><span class="tag">Approach 1</span><p>An overall culture design project where we cover all the services mentioned below</p></div>
      <div class="approach reveal"><span class="tag">Approach 2</span><p>You choose which services you need currently. If you are unsure how to prioritise, we can advise</p></div>
    </div>
  </div>
</section>
<section class="section">
  <div class="container">
    <div class="reveal" style="margin-bottom:48px"><span class="eyebrow">Our offerings</span><h2>What all we can help you with</h2></div>
    <div class="svc-layout"><ul class="svc-nav">{nav}</ul><div>{secs}</div></div>
  </div>
</section>
{cta_band()}
"""
    return layout("Startup Culture Consulting Services | culture eats", body, active="Services", path="/services/",
                  desc="Culture consulting for Indian startups: values and org manifesto, hiring and onboarding, OKRs and performance reviews, rituals, training and Team NPS.",
                  jsonld=[services_schema()],
                  image=unsplash(CFG["images"]["services_hero"], 1200, 630))


def page_about():
    body = f"""
<section class="page-hero">
  <img class="bgimg" src="{unsplash(CFG['images']['about_hero'], 1800)}" alt="">
  <div class="container"><span class="eyebrow">About us</span><h1>About culture eats</h1><p class="lead">We help founders define and build the desired org culture to succeed in their business</p></div>
</section>
<section class="section">
  <div class="container">
    <div class="about-quote reveal">{icon('quote')}<p>Your beliefs become your thoughts, your thoughts become your words, your words become your actions, your actions become your habits, your habits become your values, your values become your destiny.</p><cite>— MK Gandhi</cite></div>
  </div>
</section>
<section class="section bg-soft">
  <div class="container belief">
    <img class="reveal" src="{unsplash(CFG['images']['about_belief'], 1200)}" alt="A team discussing ideas at a whiteboard" loading="lazy">
    <div class="reveal"><span class="eyebrow">What we believe</span><p class="lead" style="color:var(--ink)">We truly believe in the power of a purpose-driven, value-aligned team working in a conducive environment. We believe it is the most important ingredient to build a lasting company. We know it is difficult to build the desired culture and that founders end up focussing more on the business / product. Hence, we went out and created a playbook for you, so that your org culture is just another product that we can help you build. We are very excited to help shape teams and cultures that will build the future.</p>
    <a class="btn btn-primary" href="/services/">View Detailed Services {icon('arrow')}</a></div>
  </div>
</section>
<section class="section"><div class="container">{founder_block()}</div></section>
{cta_band()}
"""
    return layout("About culture eats & Chinmay Nema, Startup Culture Consultant", body, active="About", path="/about/",
                  desc="culture eats helps founders define and build the org culture they need to succeed. Meet founder Chinmay Nema, ex-CultFit and co-founder of Zecko.",
                  jsonld=[{"@type": "AboutPage", "url": SITE_URL + "/about/", "about": {"@id": ORG_ID}}, person_schema(), org_schema()],
                  image=unsplash(CFG["images"]["about_hero"], 1200, 630))


def page_contact():
    c = CFG["contact"]
    body = f"""
<section class="page-hero">
  <img class="bgimg" src="{unsplash(CFG['images']['contact_hero'], 1800)}" alt="">
  <div class="container"><span class="eyebrow">Contact</span><h1>Let's talk about your startup's culture</h1><p class="lead">We would love to help you on your journey as you build a culture for a lasting organisation. Reach out to discuss how we can partner with you. Or maybe just to chat about Culture over coffee.</p></div>
</section>
<section class="section">
  <div class="container contact-grid">
    <div class="contact-cards">
      <a class="ccard reveal" href="tel:{c['phone'].replace('-', '')}"><span class="ic">{icon('phone')}</span><span><small>Phone</small><span>{c['phone']}</span></span></a>
      <a class="ccard reveal" href="mailto:{c['email']}"><span class="ic">{icon('mail')}</span><span><small>Email</small><span>{c['email']}</span></span></a>
      <a class="ccard reveal" href="{c['linkedin_company']}" target="_blank" rel="noopener"><span class="ic">{icon('linkedin')}</span><span><small>Social Media</small><span>LinkedIn</span></span></a>
      <div class="ccard reveal" style="background:var(--amber-soft);border-color:#f8dfa8"><span class="ic" style="background:#fff;color:#b46e00">{icon('coffee')}</span><span><small>Culture over coffee</small><span>Happy to chat, no strings attached</span></span></div>
    </div>
    <form class="form reveal" id="contact-form" action="https://api.web3forms.com/submit" method="POST">
      <div class="success" id="sent">Thanks for reaching out! We'll get back to you soon.</div>
      <div class="error-msg" id="form-error">Sorry, the message couldn't be sent. Please email us at {c['email']}.</div>
      <input type="hidden" name="access_key" value="0912a3a2-2bd2-437a-8c30-e75891100dd3">
      <input type="hidden" name="subject" value="New enquiry from cultureeats.co">
      <input type="hidden" name="from_name" value="cultureeats.co website">
      <input type="hidden" name="redirect" value="{SITE_URL}/contact/?sent=1#sent">
      <input type="checkbox" name="botcheck" style="display:none" tabindex="-1" autocomplete="off">
      <div class="row">
        <div class="field"><label for="f-name">Name</label><input id="f-name" name="name" required autocomplete="name"></div>
        <div class="field"><label for="f-email">Email</label><input id="f-email" type="email" name="email" required autocomplete="email"></div>
      </div>
      <div class="field"><label for="f-company">Company</label><input id="f-company" name="company" autocomplete="organization"></div>
      <div class="field"><label for="f-msg">How can we help?</label><textarea id="f-msg" name="message" required></textarea></div>
      <button class="btn btn-primary" type="submit">Send message {icon('send')}</button>
      <p class="form-note">Your message goes straight to {c['email']}.</p>
    </form>
  </div>
</section>
"""
    return layout("Contact culture eats | Talk to a Startup Culture Consultant", body, active="", path="/contact/",
                  desc="Building culture at your startup? Talk to culture eats about values, performance reviews, rituals and more. Or just chat about culture over coffee.",
                  jsonld=[{"@type": "ContactPage", "url": SITE_URL + "/contact/", "about": {"@id": ORG_ID}}, org_schema()],
                  image=unsplash(CFG["images"]["contact_hero"], 1200, 630))


CAT_DESC = {
    "Culture Foundations": "Why culture matters at a startup, when to start building it, and the founder's role in it.",
    "Values & Behaviours": "How to define your startup's values and behaviours and make them stick.",
    "Communication": "Communication channels and habits that keep a growing startup aligned.",
    "Rituals & Habits": "Rituals, policies and daily habits that turn culture into how work gets done.",
    "Team & Engagement": "Involving your team and culture champions in building your org culture.",
    "Performance & Growth": "Designing performance reviews and feedback processes for startups.",
    "Measuring Culture": "How to measure org culture with Team NPS, Manager NPS and surveys.",
}


def blog_chips(active):
    out = f'<a class="chip{" active" if active is None else ""}" href="/blog/">All posts</a>'
    for cat in CATEGORIES:
        n = sum(cat in p["categories"] for p in POSTS)
        out += f'<a class="chip{" active" if active == cat else ""}" href="/blog/category/{slugify(cat)}/">{esc(cat)} <span class="muted">{n}</span></a>'
    return out


def page_blog(cat=None):
    posts = [p for p in POSTS if cat is None or cat in p["categories"]]
    feature = ""
    grid_posts = posts
    if cat is None:
        f = posts[0]
        grid_posts = posts[1:]
        feature = f"""<a class="feature reveal" href="{f['url']}">
  <div class="thumb"><img src="{unsplash(f['image'], 1200)}" alt="{esc(f.get('image_alt', ''))}"></div>
  <div class="body"><span class="badge">Latest</span><h2>{esc(f['title'])}</h2><p>{esc(f['excerpt'])}</p>
  <div class="meta"><span>{', '.join(f['categories'])}</span><span class="dot"></span><span>{fmt_date(f['date'])}</span><span class="dot"></span><span>{f['read']} min read</span></div></div>
</a>"""
    title = cat or "Org culture insights for startup founders"
    lead = CAT_DESC.get(cat, "Our latest insights on how to build a desired culture") if cat else "Our latest insights on how to build a desired culture at your startup"
    path = "/blog/" if cat is None else f"/blog/category/{slugify(cat)}/"
    body = f"""
<section class="post-hero" style="padding-bottom:40px">
  <div class="container">
    <div class="crumbs"><a href="/">Home</a><span>/</span>{'<a href="/blog/">Blog</a><span>/</span><span>' + esc(cat) + '</span>' if cat else '<span>Blog</span>'}</div>
    <span class="eyebrow">{'Category' if cat else 'Blog'}</span>
    <h1>{esc(title)}</h1>
    <p class="lead" style="margin:0">{lead}</p>
  </div>
</section>
<section class="section" style="padding-top:40px">
  <div class="container">
    <div class="filter-bar"><div class="chips" style="margin:0">{blog_chips(cat)}</div>
      <label class="search"><span class="sr-only">Search posts</span>{icon('search')}<input type="search" id="post-search" placeholder="Search posts"></label></div>
    {feature}
    <div class="post-grid" id="post-grid">{''.join(post_card(p) for p in grid_posts)}</div>
    <p class="empty" id="no-results">No posts match your search.</p>
  </div>
</section>
{cta_band()}
"""
    full = f"{cat}: Startup Culture Articles | culture eats" if cat else "Org Culture Blog for Startup Founders | culture eats"
    desc = lead if cat else "Practical ideas for startup founders on building org culture: values, rituals, performance reviews, communication and culture metrics."
    items = [{"@type": "ListItem", "position": i + 1, "url": SITE_URL + p["url"], "name": p["title"]} for i, p in enumerate(posts)]
    schema = [{"@type": "CollectionPage" if cat else "Blog", "url": SITE_URL + path, "name": full.split(" | ")[0],
               "publisher": {"@id": ORG_ID}, "mainEntity": {"@type": "ItemList", "itemListElement": items}}]
    return layout(full, body, active="Blog", path=path, desc=desc, jsonld=schema)


def related_posts(p, n=3):
    def score(q):
        return (len(set(q["categories"]) & set(p["categories"])), q["date"])
    others = [q for q in POSTS if q["slug"] != p["slug"]]
    return sorted(others, key=score, reverse=True)[:n]


def page_post(p):
    i = POSTS.index(p)
    newer = POSTS[i - 1] if i > 0 else None
    older = POSTS[i + 1] if i + 1 < len(POSTS) else None
    url = SITE_URL + p["url"]
    from urllib.parse import quote
    u, t = quote(url, safe=""), quote(p["title"], safe="")
    shares = [
        ("linkedin", "Share on LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={u}"),
        ("x", "Share on X", f"https://twitter.com/intent/tweet?url={u}&text={t}"),
        ("whatsapp", "Share on WhatsApp", f"https://wa.me/?text={t}%20{u}"),
        ("facebook", "Share on Facebook", f"https://www.facebook.com/sharer/sharer.php?u={u}"),
        ("mail", "Share by email", f"mailto:?subject={t}&body={u}"),
    ]
    share_links = "".join(
        f'<a class="share-btn" href="{h}" target="_blank" rel="noopener" aria-label="{lbl}" title="{lbl}">{icon(ic)}</a>' for ic, lbl, h in shares)
    copy_btn = f'<button class="share-btn" data-copy="{url}" aria-label="Copy link" title="Copy link">{icon("link")}</button>'
    cats = "".join(f'<a class="chip" href="/blog/category/{slugify(c)}/">{esc(c)}</a>' for c in p["categories"])
    rel = "".join(post_card(q) for q in related_posts(p))
    c = CFG["contact"]
    subject = quote("About your post: " + p["title"], safe="")
    comments = f"""<section class="discuss" id="discuss"><div class="discuss-card">
  <div><h2>Let's discuss</h2><p>Have a thought, a question or a different experience with this at your startup? I'd love to hear it.</p></div>
  <div class="discuss-btns"><a class="btn btn-primary" href="{c['linkedin_founder']}" target="_blank" rel="noopener">{icon('linkedin')} Message me on LinkedIn</a><a class="btn btn-ghost" href="mailto:{c['email']}?subject={subject}">{icon('mail')} Email me</a></div>
</div></section>"""
    nav = '<nav class="post-nav">'
    nav += f'<a href="{older["url"]}"><small>← Previous post</small>{esc(older["title"])}</a>' if older else "<span></span>"
    nav += f'<a class="next" href="{newer["url"]}"><small>Next post →</small>{esc(newer["title"])}</a>' if newer else "<span></span>"
    nav += "</nav>"
    post_ld = {
        "@type": "BlogPosting", "headline": p.get("seo_title", p["title"])[:110], "name": p["title"],
        "description": p["desc"], "datePublished": p["date"].isoformat(),
        "dateModified": p.get("updated", p["date"]).isoformat(),
        "author": {"@type": "Person", "@id": PERSON_ID, "name": "Chinmay Nema", "url": SITE_URL + "/about/"},
        "publisher": {"@id": ORG_ID}, "image": unsplash(p["image"], 1200, 630),
        "mainEntityOfPage": url, "articleSection": p["categories"][0] if p["categories"] else None,
        "keywords": ", ".join(p["categories"] + ["org culture", "startup culture"]), "inLanguage": "en-IN",
        "wordCount": p["words"]}
    body = f"""
<article>
<header class="post-hero">
  <div class="container narrow">
    <div class="crumbs"><a href="/">Home</a><span>/</span><a href="/blog/">Blog</a><span>/</span><span>{esc(p['categories'][0])}</span></div>
    <div class="chips" style="margin:0 0 18px">{cats}</div>
    <h1>{esc(p['title'])}</h1>
    <div class="byline"><img src="{FOUNDER_AVATAR}" alt="Chinmay Nema" width="44" height="44"><div><strong>Chinmay Nema</strong><div class="meta"><span>{fmt_date(p['date'])}</span><span class="dot"></span><span>{p['read']} min read</span></div></div></div>
  </div>
</header>
<div class="post-cover"><img src="{unsplash(p['image'], 1600, 800)}" alt="{esc(p.get('image_alt', ''))}"></div>
<div class="post-layout">
  <aside class="share-rail"><span class="share-label">Share</span>{share_links}{copy_btn}</aside>
  <div class="prose">{p['html']}</div>
</div>
<div class="post-foot">
  <div class="share-bar"><strong style="font-family:var(--font-head);color:var(--blue-900)">Found this useful? Share it.</strong><div class="btns">{share_links}{copy_btn}</div></div>
  <div class="author-box"><img src="{FOUNDER_AVATAR}" alt="Chinmay Nema" width="80" height="80" loading="lazy"><div><h3>Chinmay Nema</h3><p>A culture evangelist, Chinmay has advised early to mid stage startups on how they can consciously drive the desired behaviours, processes and policies to ensure that as they scale, culture becomes an asset for them instead of an impediment.</p><a class="link-arrow" href="/about/">More about Chinmay {icon('arrow')}</a></div></div>
  {nav}
</div>
</article>
{comments}
<section class="section bg-soft">
  <div class="container">
    <div class="section-head"><div><span class="eyebrow">Keep reading</span><h2>Related posts</h2></div><a class="link-arrow" href="/blog/">All posts {icon('arrow')}</a></div>
    <div class="post-grid">{rel}</div>
  </div>
</section>
{cta_band()}
"""
    seo = p.get("seo_title", p["title"])
    return layout(seo if len(seo) > 55 else seo + " | culture eats", body, active="Blog", path=p["url"], desc=p["desc"],
                  image=unsplash(p["image"], 1200, 630), og_type="article",
                  jsonld=[post_ld, {"@id": ORG_ID, "@type": ["Organization", "ProfessionalService"], "name": "culture eats", "url": SITE_URL + "/", "logo": SITE_URL + "/assets/img/logo-256.png"}],
                  extra_head=f'<meta property="article:published_time" content="{p["date"].isoformat()}">')


def page_404():
    body = f"""<section class="section center"><div class="container narrow" style="margin:0 auto">
<span class="eyebrow">404</span><h1>This page took a coffee break</h1><p class="lead">The page you're looking for doesn't exist or has moved.</p>
<div class="hero-ctas" style="justify-content:center"><a class="btn btn-primary" href="/">Go home</a><a class="btn btn-ghost" href="/blog/">Read the blog</a></div></div></section>"""
    return layout("Page not found | culture eats", body, path="/404.html", noindex=True)


def feed():
    items = ""
    for p in POSTS:
        pub = dt.datetime.combine(p["date"], dt.time(9)).strftime("%a, %d %b %Y %H:%M:%S +0530")
        items += f"<item><title>{esc(p['title'])}</title><link>{SITE_URL}{p['url']}</link><guid>{SITE_URL}{p['url']}</guid><pubDate>{pub}</pubDate><description>{esc(p['desc'])}</description></item>"
    return f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>culture eats</title><link>{SITE_URL}/blog/</link><description>{esc(CFG["description"])}</description>{items}</channel></rss>'


def sitemap(paths):
    last = {p["url"]: p.get("updated", p["date"]).isoformat() for p in POSTS}
    newest = max(last.values())
    today = dt.date.today().isoformat()
    def lm(path):
        if path in last:
            return last[path]
        return newest if path.startswith("/blog") else today
    urls = "".join(f"<url><loc>{SITE_URL}{p}</loc><lastmod>{lm(p)}</lastmod></url>" for p in paths)
    return f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'


def write(path, content):
    f = OUT / path.lstrip("/")
    if path.endswith("/"):
        f = f / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content, encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    pages = {"/": page_home(), "/services/": page_services(), "/about/": page_about(),
             "/contact/": page_contact(), "/blog/": page_blog()}
    for cat in CATEGORIES:
        pages[f"/blog/category/{slugify(cat)}/"] = page_blog(cat)
    for p in POSTS:
        pages[p["url"]] = page_post(p)
    for path, content in pages.items():
        write(path, content)
    write("/404.html", page_404())
    write("/feed.xml", feed())
    write("/sitemap.xml", sitemap(pages.keys()))
    write("/robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    domain = SITE_URL.split("//", 1)[1]
    write("/CNAME", domain + "\n")
    (OUT / ".nojekyll").write_text("")
    print(f"Built {len(pages)} pages, {len(POSTS)} posts, {len(CATEGORIES)} categories -> {OUT}")


if __name__ == "__main__":
    main()
