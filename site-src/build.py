#!/usr/bin/env python3
"""
Builds the static pages for CedarTide into ../site/.
Usage:  python3 build.py
Only needed when you change content.py or the templates below. The homepage (site/index.html)
is hand-edited and is NOT overwritten by this script.
"""
import json, os, html, datetime
from content import *

_HERE = os.path.dirname(os.path.abspath(__file__))
# In the GitHub repo the site lives in docs/ (served by GitHub Pages); in project files it is site/.
OUT = os.path.join(_HERE, "..", "docs") if os.path.isdir(os.path.join(_HERE, "..", "docs")) else os.path.join(_HERE, "..", "site")
e = html.escape

HEAD_TW = """  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62,900;100,400;100,500;100,600;100,700&display=swap" rel="stylesheet">
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = { theme: { extend: {
      colors: { canvas: '#EFE9DC', hairline: '#D8D0BE', lake: '#1F303D', lakedeep: '#15222C', ink: '#1F303D', muted: '#4A5661', mist: '#E0DECF', ochre: '#7D5210', sage: '#4C6152' },
      fontFamily: { sans: ['Archivo', 'system-ui', 'sans-serif'] } } } };
  </script>
  <style>
    .display { font-family: Archivo, 'Arial Narrow', sans-serif; font-weight: 900; font-stretch: 62%; letter-spacing: -0.02em; word-spacing: .07em; }
    .field { width: 100%; border: 1px solid #D8D0BE; border-radius: .6rem; background: #fff; padding: .75rem .9rem; color: #1F303D; font-size: 1rem; }
    .field:focus { outline: 2px solid #1F303D; outline-offset: 1px; border-color: #1F303D; }
    .hp { position: absolute !important; left: -10000px !important; width: 1px; height: 1px; overflow: hidden; }
    details > summary { list-style: none; cursor: pointer; }
    details > summary::-webkit-details-marker { display: none; }
    details[open] .chev { transform: rotate(45deg); }
    .spinner { width: 1rem; height: 1rem; border: 2px solid rgba(255,255,255,.4); border-top-color: #fff; border-radius: 9999px; animation: spin .7s linear infinite; }
    @keyframes spin { to { transform: rotate(360deg); } }
    .prose-ksp h2 { font-family: Archivo, 'Arial Narrow', sans-serif; font-weight: 900; font-stretch: 62%; letter-spacing: -0.02em; word-spacing: .07em; font-size: 2.1rem; line-height: 1.2; color: #1F303D; margin-top: 2.5rem; }
    .prose-ksp strong { color: #1F303D; }
    @media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
  </style>
  <script src="/assets/site.js" defer></script>"""

DISCLAIMER = ("CedarTide is an independent local marketing and referral service. We are not a licensed "
              "marine contractor, builder, snow-removal operator, plumber, cleaning company, property manager, or insurance provider. All project estimates, warranties, "
              "permits (including Indiana DNR shoreline/seawall permits), licensing, and work performed are solely between "
              "the homeowner and the independent service provider selected.")


def page(path, title, meta, body, schema=None, noindex=False):
    canonical = DOMAIN + path
    ld = "".join(f'\n  <script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in (schema or []))
    robots = '\n  <meta name="robots" content="noindex">' if noindex else ""
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(meta)}">
  <link rel="canonical" href="{canonical}">{robots}
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(meta)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:type" content="website">
  <meta name="theme-color" content="#1F303D">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E%3Crect width=%2732%27 height=%2732%27 rx=%277%27 fill=%27%231F303D%27/%3E%3Cpath d=%27M6 20c3-2 5-2 8 0s5 2 8 0 4-2 4-2M6 14c3-2 5-2 8 0s5 2 8 0 4-2 4-2%27 stroke=%27%23EFE9DC%27 stroke-width=%272.2%27 fill=%27none%27 stroke-linecap=%27round%27/%3E%3C/svg%3E">
{HEAD_TW}{ld}
</head>
<body class="bg-canvas text-ink font-sans antialiased">
  <a href="#quote" class="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-50 focus:rounded focus:bg-white focus:px-3 focus:py-2">Skip to quote form</a>
{header()}
  <main>
{body}
  </main>
{footer()}
</body>
</html>
"""
    dest = os.path.join(OUT, path.strip("/"), "index.html") if path != "/404.html" else os.path.join(OUT, "404.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as f:
        f.write(doc)


def header():
    svc = "".join(f'<li><a class="block rounded px-2 py-1.5 hover:bg-canvas hover:text-lake" href="/{s["slug"]}/">{e(s["nav"])}</a></li>' for s in SERVICES)
    lakes = "".join(f'<li><a class="block rounded px-2 py-1.5 hover:bg-canvas hover:text-lake" href="/lakes/{l["slug"]}/">{e(l["name"])}</a></li>' for l in LAKES)
    return f"""  <header class="sticky top-0 z-40 border-b border-hairline bg-white/80 backdrop-blur-md">
    <div class="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3">
      <a href="/" class="display text-2xl leading-tight text-lake sm:text-3xl">{BRAND}</a>
      <nav aria-label="Main" class="hidden items-center gap-6 text-sm md:flex">
        <details class="relative"><summary class="hover:text-lake">Services</summary>
          <ul class="absolute left-0 mt-3 w-64 rounded-xl border border-hairline bg-white p-2 text-sm">{svc}</ul></details>
        <details class="relative"><summary class="hover:text-lake">Lakes</summary>
          <ul class="absolute left-0 mt-3 w-56 rounded-xl border border-hairline bg-white p-2 text-sm">{lakes}</ul></details>
        <a href="/how-it-works/" class="hover:text-lake">How it works</a>
        <a href="/for-contractors/" class="hover:text-lake">For contractors</a>
      </nav>
      <div class="flex items-center gap-2">
        <a href="tel:{PHONE_TEL}" class="whitespace-nowrap rounded-full bg-lake px-3 py-2 text-xs font-semibold text-white tabular-nums hover:bg-lakedeep sm:px-4 sm:text-sm">{PHONE_DISPLAY}</a>
        <details class="relative md:hidden"><summary aria-label="Menu" class="rounded-full border border-hairline bg-white p-2">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></summary>
          <div class="absolute right-0 mt-3 w-64 rounded-xl border border-hairline bg-white p-3 text-sm">
            <p class="px-2 pb-1 text-xs font-semibold uppercase tracking-[0.18em] text-sage">Services</p><ul>{svc}</ul>
            <p class="mt-2 px-2 pb-1 text-xs font-semibold uppercase tracking-[0.18em] text-sage">Lakes</p><ul>{lakes}</ul>
            <ul class="mt-2 border-t border-hairline pt-2"><li><a class="block px-2 py-1.5" href="/how-it-works/">How it works</a></li><li><a class="block px-2 py-1.5" href="/for-contractors/">For contractors</a></li></ul>
          </div></details>
      </div>
    </div>
  </header>"""


def footer():
    svc = "".join(f'<li><a class="hover:text-lake" href="/{s["slug"]}/">{e(s["nav"])}</a></li>' for s in SERVICES)
    lakes = "".join(f'<li><a class="hover:text-lake" href="/lakes/{l["slug"]}/">{e(l["name"])}</a></li>' for l in LAKES)
    return f"""  <footer class="border-t border-hairline bg-canvas">
    <div class="mx-auto max-w-6xl px-4 py-10">
      <div class="grid gap-8 md:grid-cols-4">
        <div>
          <p class="display text-2xl text-lake">{BRAND}</p>
          <p class="mt-2 text-sm text-muted">Kosciusko County, Indiana</p>
          <a href="tel:{PHONE_TEL}" class="mt-2 inline-block text-sm font-semibold text-lake tabular-nums">{PHONE_DISPLAY}</a>
        </div>
        <nav aria-label="Services" class="text-sm"><p class="font-medium">Services</p><ul class="mt-2 space-y-1 text-muted">{svc}</ul></nav>
        <nav aria-label="Lakes" class="text-sm"><p class="font-medium">Lakes</p><ul class="mt-2 space-y-1 text-muted">{lakes}</ul></nav>
        <nav aria-label="Company" class="text-sm"><p class="font-medium">Company</p><ul class="mt-2 space-y-1 text-muted">
          <li><a class="hover:text-lake" href="/how-it-works/">How it works</a></li>
          <li><a class="hover:text-lake" href="/for-contractors/">For contractors</a></li>
          <li><a class="hover:text-lake" href="/privacy/">Privacy</a></li>
          <li><a class="hover:text-lake" href="/terms/">Terms</a></li></ul></nav>
      </div>
      <p class="mt-10 border-t border-hairline pt-6 text-xs leading-relaxed text-muted">{DISCLAIMER}</p>
      <p class="mt-3 text-xs text-muted">Calls to our 574 line may be recorded for quality and training. © <span data-year class="tabular-nums"></span> {BRAND}.</p>
    </div>
  </footer>"""


def lead_form(service=None, lake=None, heading="Get a free photo estimate"):
    def opts(season):
        return "".join(f'<option value="{k}">{e(v)}</option>' for k, v in FORM_SERVICES[season])
    lake_opts = "".join(f'<option value="{k}">{e(v)}</option>' for k, v in LAKE_OPTIONS)
    data = (f' data-service="{service}"' if service else "") + (f' data-lake="{lake}"' if lake else "")
    return f"""<div id="quote" class="scroll-mt-24">
          <form data-lead-form="lead"{data} novalidate class="rounded-2xl border border-hairline bg-white p-5 md:p-7">
            <h2 class="display text-4xl leading-none">{e(heading)}</h2>
            <p class="mt-1 text-sm text-muted">About a minute. One local pro calls you back, usually the same business day.</p>
            <div class="mt-5 space-y-4">
              <div><label class="mb-1 block text-sm font-medium" for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required class="field"></div>
              <div><label class="mb-1 block text-sm font-medium" for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required class="field tabular-nums" placeholder="(574) 555-0100"></div>
              <div><label class="mb-1 block text-sm font-medium" for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" class="field"></div>
              <div><label class="mb-1 block text-sm font-medium" for="f-lake">Lake</label><select id="f-lake" name="lake" required class="field"><option value="">Choose your lake</option>{lake_opts}</select></div>
              <div><label class="mb-1 block text-sm font-medium" for="f-service">Service needed</label>
                <select id="f-service" name="service" required class="field" data-season-sort><option value="">Choose a service</option>
                  <optgroup label="Summer shoreline work" data-season="summer">{opts("summer")}</optgroup>
                  <optgroup label="Winter protection" data-season="winter">{opts("winter")}</optgroup>
                  <optgroup label="Lake home care (year-round)" data-season="year">{opts("year")}</optgroup></select></div>
              <div><label class="mb-1 block text-sm font-medium" for="f-notes">Project notes</label><textarea id="f-notes" name="notes" rows="3" class="field"></textarea></div>
              <div><label class="mb-1 block text-sm font-medium" for="f-photo">Photo <span class="font-normal text-muted">(optional, faster quote)</span></label>
                <input id="f-photo" data-photo type="file" accept="image/*" class="block w-full text-sm text-muted file:mr-3 file:rounded-full file:border-0 file:bg-lake file:px-4 file:py-2 file:text-sm file:font-medium file:text-white hover:file:bg-lakedeep">
                <div data-photo-preview class="mt-2 hidden items-center gap-3"><img alt="" class="h-14 w-14 rounded-md border border-hairline object-cover"><span class="text-xs text-muted"></span></div></div>
              <div class="hp" aria-hidden="true"><label for="f-hp">Company website</label><input id="f-hp" name="company_website" tabindex="-1" autocomplete="off"></div>
              <div class="flex items-start gap-2 text-sm"><input id="f-consent" name="consent" type="checkbox" class="mt-1 h-4 w-4 accent-[#1F303D]">
                <label for="f-consent" class="text-muted">I agree that {BRAND} may share my request with one independent local provider, and that they may call or text me about it. Message and data rates may apply. Reply STOP to opt out.</label></div>
            </div>
            <button type="submit" class="mt-6 flex w-full items-center justify-center gap-2 rounded-full bg-lake px-6 py-3.5 font-semibold text-white hover:bg-lakedeep disabled:cursor-wait disabled:opacity-70">
              <span data-spinner class="spinner hidden" aria-hidden="true"></span><span data-label>Send my request</span></button>
            <p data-status class="mt-3 text-sm" role="status" aria-live="polite"></p>
            <p class="mt-5 border-t border-hairline pt-4 text-xs leading-relaxed text-muted">Independent referral service. We are not a contractor. Indiana DNR shoreline and seawall permits, pricing, and workmanship are solely between you and the independent provider you choose.</p>
          </form>
          <div data-thank-you tabindex="-1" class="hidden rounded-2xl border border-hairline bg-white p-8 text-center">
            <div class="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-mist text-lake" aria-hidden="true">&#10003;</div>
            <h2 class="display mt-4 text-3xl">Request received.</h2>
            <p class="mt-2 text-muted">A local pro who covers <span data-ty-lake class="font-medium text-ink">your lake</span> will call you shortly. Need it sooner? Call <a href="tel:{PHONE_TEL}" class="font-semibold text-lake tabular-nums">{PHONE_DISPLAY}</a>.</p>
          </div>
        </div>"""


def faq_block(faqs, heading="Common questions"):
    items = "".join(f"""
          <details class="py-4"><summary class="flex items-center justify-between gap-4 font-medium">{e(q)}<span class="chev text-xl text-lake transition-transform" aria-hidden="true">+</span></summary>
            <p class="mt-3 text-muted">{e(a)}</p></details>""" for q, a in faqs)
    return f"""    <section aria-label="{e(heading)}" class="border-t border-hairline bg-white">
      <div class="mx-auto max-w-3xl px-4 py-14 md:py-20">
        <h2 class="display text-4xl leading-none md:text-6xl">{e(heading)}</h2>
        <div class="mt-6 divide-y divide-hairline border-y border-hairline">{items}
        </div>
      </div>
    </section>"""


def faq_schema(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


def crumbs_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + p} for i, (n, p) in enumerate(items)]}


def crumbs(items):
    parts = []
    for i, (n, p) in enumerate(items):
        parts.append(f'<span aria-current="page">{e(n)}</span>' if i == len(items) - 1 else f'<a class="hover:text-lake" href="{p}">{e(n)}</a>')
    return f'<nav aria-label="Breadcrumb" class="text-xs text-muted">{" / ".join(parts)}</nav>'


PROVIDER = {"@type": "LocalBusiness", "@id": DOMAIN + "/#business", "name": BRAND, "telephone": "+1-574-395-7859", "url": DOMAIN + "/"}

# ---------------------------------------------------------------- SERVICE PAGES
def build_service(s):
    path = f"/{s['slug']}/"
    year_round = s["season"] == "year"
    other_season = "winter" if s["season"] == "summer" else "summer"
    if year_round:
        kicker = '<p class="text-xs font-semibold uppercase tracking-[0.2em] text-sage">Year-round lake home care</p>'
        offnote = f'<p class="mt-6 max-w-xl rounded-xl border border-hairline bg-white p-4 text-sm text-ink">{e(s["offseason_note"])}</p>'
    else:
        kicker = (f'<p data-season-only="{s["season"]}" hidden class="text-xs font-semibold uppercase tracking-[0.2em] text-sage">In season now</p>\n'
                  f'          <p data-season-only="{other_season}" hidden class="text-xs font-semibold uppercase tracking-[0.2em] text-sage">Booking ahead now</p>')
        offnote = f'<p data-season-only="{other_season}" hidden class="mt-6 max-w-xl rounded-xl border border-hairline bg-white p-4 text-sm text-ink">{e(s["offseason_note"])}</p>'
    includes = "".join(f"""
          <div class="rounded-2xl border border-hairline bg-white p-6"><h3 class="display text-2xl">{e(t)}</h3><p class="mt-2 text-muted">{e(d)}</p></div>""" for t, d in s["includes"])
    costs = "".join(f"""
            <div class="flex items-baseline justify-between gap-6 py-3"><dt class="text-muted">{e(t)}</dt><dd class="display text-2xl tabular-nums">{e(v)}</dd></div>""" for t, v in s["costs"])
    lake_links = "".join(f'<li><a class="inline-block rounded-full border border-hairline bg-white px-4 py-2 text-sm hover:border-lake hover:text-lake" href="/lakes/{l["slug"]}/">{e(l["name"])}</a></li>' for l in LAKES)
    body = f"""    <section class="mx-auto max-w-6xl px-4 pb-14 pt-10 md:pb-20 md:pt-16">
      {crumbs([("Home", "/"), (s["nav"].capitalize(), path)])}
      <div class="mt-6 grid items-start gap-12 lg:grid-cols-12">
        <div class="lg:col-span-7">
          {kicker}
          <h1 class="display mt-3 text-6xl leading-[.92] md:text-8xl">{e(s["h1"])}</h1>
          <p class="mt-6 max-w-xl text-lg leading-relaxed text-muted">{e(s["intro"])}</p>
          {offnote}
          <div class="mt-8 flex flex-col gap-3 sm:flex-row">
            <a href="#quote" class="rounded-full bg-lake px-7 py-4 text-center font-semibold text-white hover:bg-lakedeep">Get a Fast Photo Estimate</a>
            <a href="tel:{PHONE_TEL}" class="rounded-full border border-hairline bg-white px-7 py-4 text-center font-semibold tabular-nums hover:border-lake">Call {PHONE_DISPLAY}</a>
          </div>
        </div>
        <div class="lg:col-span-5">
          {lead_form(service=s["form_service"])}
        </div>
      </div>
    </section>

    <section class="mx-auto max-w-6xl px-4 pb-14">
      <h2 class="display text-4xl leading-none md:text-6xl">What the pro can handle</h2>
      <div class="mt-6 grid gap-4 md:grid-cols-2">{includes}
      </div>
    </section>

    <section class="border-y border-hairline bg-white">
      <div class="mx-auto grid max-w-6xl gap-10 px-4 py-14 md:grid-cols-12">
        <div class="md:col-span-5">
          <h2 class="display text-4xl leading-none md:text-6xl">Planning ranges</h2>
          <p class="mt-3 text-muted">{e(s["cost_note"])}</p>
          <p class="mt-3 text-xs text-muted">For planning only. Your independent provider sets the actual price.</p>
        </div>
        <dl class="divide-y divide-hairline border-y border-hairline md:col-span-7">{costs}
        </dl>
      </div>
    </section>

    <section class="mx-auto max-w-6xl px-4 py-14">
      <h2 class="display text-4xl leading-none md:text-6xl">How it works</h2>
      <ol class="mt-6 grid gap-4 md:grid-cols-3">
        <li class="rounded-2xl border border-hairline bg-white p-6"><p class="display text-4xl text-lake tabular-nums">1</p><p class="mt-2 font-medium">Send a photo and a few details</p><p class="mt-1 text-sm text-muted">About a minute on your phone.</p></li>
        <li class="rounded-2xl border border-hairline bg-white p-6"><p class="display text-4xl text-lake tabular-nums">2</p><p class="mt-2 font-medium">One local pro gets it</p><p class="mt-1 text-sm text-muted">Not ten. Matched by your lake and the work you need.</p></li>
        <li class="rounded-2xl border border-hairline bg-white p-6"><p class="display text-4xl text-lake tabular-nums">3</p><p class="mt-2 font-medium">They call you with a ballpark</p><p class="mt-1 text-sm text-muted">You decide if and when to book. Free for homeowners.</p></li>
      </ol>
      <h2 class="display mt-14 text-2xl">Serving every major lake in Kosciusko County</h2>
      <ul class="mt-4 flex flex-wrap gap-2">{lake_links}</ul>
    </section>

{faq_block(s["faqs"])}"""
    schema = [
        {"@context": "https://schema.org", "@type": "Service", "name": s["nav"].capitalize(), "serviceType": s["nav"],
         "url": DOMAIN + path, "provider": PROVIDER, "description": s["meta"],
         "areaServed": [{"@type": "AdministrativeArea", "name": "Kosciusko County, Indiana"}] + [{"@type": "LakeBodyOfWater", "name": l["name"]} for l in LAKES]},
        faq_schema(s["faqs"]),
        crumbs_schema([("Home", "/"), (s["nav"].capitalize(), path)]),
    ]
    page(path, s["title"], s["meta"], body, schema)


# ---------------------------------------------------------------- LAKE PAGES
def build_lake(l):
    path = f"/lakes/{l['slug']}/"
    def svc_cards(season):
        return "".join(f"""
            <a href="/{s['slug']}/" class="group rounded-2xl border border-hairline bg-white p-5 hover:border-lake"><p class="display text-2xl group-hover:text-lake">{e(s['nav'].capitalize())}</p><p class="mt-1 text-sm text-muted">{e(l['short'])} {e(s['nav'].lower())} →</p></a>""" for s in SERVICES if s["season"] == season)
    notes = "".join(f'<li class="flex gap-3"><span class="text-lake" aria-hidden="true">—</span><span>{e(n)}</span></li>' for n in l["notes"])
    others = "".join(f'<li><a class="inline-block rounded-full border border-hairline bg-white px-4 py-2 text-sm hover:border-lake hover:text-lake" href="/lakes/{o["slug"]}/">{e(o["name"])}</a></li>' for o in LAKES if o is not l)
    faqs = [
        (f"Who will call me about work on {l['name']}?",
         f"One independent local provider who already works on {l['name']} and covers the service you picked. Your request is not shared with a list of contractors."),
        (f"Do I need a DNR permit for a seawall on {l['name']}?",
         f"Most seawall replacements and stone work on {l['name']} need an Indiana DNR permit or must fit a general license, because it is a public freshwater lake. Your provider normally handles the paperwork. We do not file permits or give legal advice."),
    ]
    body = f"""    <section class="mx-auto max-w-6xl px-4 pb-14 pt-10 md:pb-20 md:pt-16">
      {crumbs([("Home", "/"), ("Lakes", "/#quote"), (l["name"], path)])}
      <div class="mt-6 grid items-start gap-12 lg:grid-cols-12">
        <div class="lg:col-span-7">
          <p class="text-xs font-semibold uppercase tracking-[0.2em] text-sage">{e(l['name'])} · {e(l['towns'])}</p>
          <h1 class="display mt-3 text-6xl leading-[.92] md:text-8xl">{e(l['name'])} seawall, pier and lake home services</h1>
          <p class="mt-6 max-w-xl text-lg leading-relaxed text-muted">{e(l['intro'])}</p>
          <h2 class="mt-10 text-xs font-semibold uppercase tracking-[0.2em] text-sage">Local notes</h2>
          <ul class="mt-3 max-w-xl space-y-3 text-ink">{notes}</ul>
        </div>
        <div class="lg:col-span-5">
          {lead_form(lake=l["form_lake"], heading=f"Get a free estimate on {l['short']}")}
        </div>
      </div>
    </section>

    <section class="mx-auto max-w-6xl px-4 pb-14">
      <div class="grid gap-10 md:grid-cols-2 lg:grid-cols-3">
        <div><h2 class="display text-4xl leading-none">Summer shoreline work</h2><div class="mt-5 grid gap-3">{svc_cards("summer")}
        </div></div>
        <div><h2 class="display text-4xl leading-none">Winter protection</h2><div class="mt-5 grid gap-3">{svc_cards("winter")}
        </div></div>
        <div><h2 class="display text-4xl leading-none">Lake home care</h2><div class="mt-5 grid gap-3">{svc_cards("year")}
        </div></div>
      </div>
      <h2 class="display mt-14 text-2xl">Other lakes we cover</h2>
      <ul class="mt-4 flex flex-wrap gap-2">{others}</ul>
    </section>

{faq_block(faqs)}"""
    schema = [
        {"@context": "https://schema.org", "@type": "WebPage", "name": f"{l['name']} lakefront services", "url": DOMAIN + path,
         "about": {"@type": "LakeBodyOfWater", "name": l["name"], "containedInPlace": {"@type": "AdministrativeArea", "name": "Kosciusko County, Indiana"}},
         "publisher": PROVIDER},
        faq_schema(faqs),
        crumbs_schema([("Home", "/"), (l["name"], path)]),
    ]
    page(path, f"{l['name']} Seawall, Pier & Lake Home Services | {BRAND}",
         f"Seawall repair, piers, boat lifts, house opening and closing, rental cleaning, winterization and home watch on {l['name']}. Get matched with one vetted local pro. Free photo estimate.",
         body, schema)


# ---------------------------------------------------------------- SUPPORTING PAGES
def prose(title, h1, inner, path, meta, noindex=False):
    body = f"""    <section class="mx-auto max-w-3xl px-4 py-14 md:py-20">
      <h1 class="display text-6xl leading-[.92] md:text-8xl">{h1}</h1>
      <div class="prose-ksp mt-8 space-y-5 text-lg leading-relaxed text-muted">{inner}</div>
    </section>"""
    page(path, title, meta, body, noindex=noindex)


def build_how_it_works():
    prose(f"How It Works | {BRAND}", "How it works",
          f"""<p>{BRAND} connects lakefront homeowners in Kosciusko County with one vetted, independent local provider for the work they need: seawalls, piers, boat lifts, winterization, snow removal, home watch, house opening and closing, rental cleaning and other lake home care.</p>
          <h2>For homeowners</h2>
          <p><strong>1. Tell us what you need.</strong> Pick your lake and service, add a photo if you have one, and send it. Or call {PHONE_DISPLAY}.</p>
          <p><strong>2. One provider gets it.</strong> We send your request to a single local provider who covers your lake and that service. We never sell your number to a list.</p>
          <p><strong>3. You deal directly with them.</strong> The provider calls you, gives you a price, and does the work if you hire them. Our service is free to homeowners.</p>
          <h2>What we are, and what we are not</h2>
          <p>We are an independent referral and marketing service. Providers pay us to receive requests. We do not perform work, hold contractor licenses, file permits, or guarantee any provider's pricing, schedule or workmanship.</p>
          <p>Please check any provider's insurance, references and written estimate before you hire them, just as you would with anyone else.</p>
          <p><a class="font-semibold text-lake underline underline-offset-4" href="/#quote">Start a request</a></p>""",
          "/how-it-works/", "How CedarTide matches lakefront homeowners with one vetted local provider, and what we do and don't do.")


def build_contractors():
    body = f"""    <section class="mx-auto max-w-6xl px-4 pb-14 pt-12 md:pb-20 md:pt-20">
      <div class="grid items-start gap-12 lg:grid-cols-12">
        <div class="lg:col-span-7">
          <p class="text-xs font-semibold uppercase tracking-[0.2em] text-sage">For marine contractors, caretakers, cleaners and home-service pros</p>
          <h1 class="display mt-3 text-6xl leading-[.92] md:text-8xl">Exclusive lakefront calls on your lakes. Nobody else gets them.</h1>
          <p class="mt-6 max-w-xl text-lg leading-relaxed text-muted">Homeowners on Wawasee, Syracuse, Tippecanoe, Webster, Dewart, the Barbee chain and the rest of the county's lakes find us when they need a seawall, a pier, a lift, a house opened or closed, a rental cleaned or a winter check. We send each request to one contractor only: the one who holds that lake and service.</p>
          <ul class="mt-8 max-w-xl space-y-4">
            <li class="rounded-2xl border border-hairline bg-white p-5"><p class="font-medium">Pre-qualified calls and photo quotes</p><p class="mt-1 text-sm text-muted">Lake, service, notes and a photo arrive by email (and text, if you want) before you call back.</p></li>
            <li class="rounded-2xl border border-hairline bg-white p-5"><p class="font-medium">Exclusive by lake and service</p><p class="mt-1 text-sm text-muted">One contractor per territory. No bidding against four other crews for the same homeowner.</p></li>
            <li class="rounded-2xl border border-hairline bg-white p-5"><p class="font-medium">Both seasons</p><p class="mt-1 text-sm text-muted">Seawall, pier and lift work in summer. Shrink-wrap, storage, snow and home watch in winter. House opening and closing, rental cleaning, hot tub, septic and pest work all year.</p></li>
            <li class="rounded-2xl border border-hairline bg-white p-5"><p class="font-medium">Simple terms</p><p class="mt-1 text-sm text-muted">Flat monthly territory fee or pay per lead. Month to month. Ask what's open on your lake.</p></li>
          </ul>
        </div>
        <div class="lg:col-span-5">
          <div id="quote" class="scroll-mt-24">
          <form data-lead-form="partner" novalidate class="rounded-2xl border border-hairline bg-white p-5 md:p-7">
            <h2 class="display text-4xl leading-none">Check your lake's availability</h2>
            <p class="mt-1 text-sm text-muted">We'll call you within one business day.</p>
            <div class="mt-5 space-y-4">
              <div><label class="mb-1 block text-sm font-medium" for="p-company">Company</label><input id="p-company" name="company" autocomplete="organization" class="field"></div>
              <div><label class="mb-1 block text-sm font-medium" for="p-name">Your name</label><input id="p-name" name="name" autocomplete="name" class="field"></div>
              <div><label class="mb-1 block text-sm font-medium" for="p-phone">Phone</label><input id="p-phone" name="phone" type="tel" autocomplete="tel" class="field tabular-nums"></div>
              <div><label class="mb-1 block text-sm font-medium" for="p-email">Email</label><input id="p-email" name="email" type="email" autocomplete="email" class="field"></div>
              <div><label class="mb-1 block text-sm font-medium" for="p-services">Services you offer</label><input id="p-services" name="services" class="field" placeholder="e.g. seawalls, piers, snow removal"></div>
              <div><label class="mb-1 block text-sm font-medium" for="p-lakes">Lakes you cover</label><input id="p-lakes" name="lakes" class="field" placeholder="e.g. Wawasee, Syracuse"></div>
              <div><label class="mb-1 block text-sm font-medium" for="p-notes">Anything else</label><textarea id="p-notes" name="notes" rows="3" class="field" placeholder="Crew size, how many more jobs you can take this season"></textarea></div>
              <div class="hp" aria-hidden="true"><label for="p-hp">Company website</label><input id="p-hp" name="company_website" tabindex="-1" autocomplete="off"></div>
              <div class="flex items-start gap-2 text-sm"><input id="p-consent" name="consent" type="checkbox" class="mt-1 h-4 w-4 accent-[#1F303D]"><label for="p-consent" class="text-muted">OK to call or text me about partnering. Reply STOP to opt out.</label></div>
            </div>
            <button type="submit" data-idle="Check availability" class="mt-6 flex w-full items-center justify-center gap-2 rounded-full bg-lake px-6 py-3.5 font-semibold text-white hover:bg-lakedeep disabled:opacity-70"><span data-spinner class="spinner hidden" aria-hidden="true"></span><span data-label>Check availability</span></button>
            <p data-status class="mt-3 text-sm" role="status" aria-live="polite"></p>
          </form>
          <div data-thank-you tabindex="-1" class="hidden rounded-2xl border border-hairline bg-white p-8 text-center"><h2 class="display text-4xl leading-none">Thanks. We'll call you.</h2><p class="mt-2 text-muted">Usually within one business day.</p></div>
          </div>
        </div>
      </div>
    </section>"""
    page("/for-contractors/", f"Exclusive Lakefront Leads for Contractors | {BRAND}",
         "Exclusive, pre-qualified seawall, pier, boat lift, winterization, lake house opening and closing, and rental cleaning calls on Kosciusko County lakes. One provider per lake and service.", body)


def build_legal():
    today = datetime.date.today().strftime("%B %-d, %Y")
    prose(f"Privacy Policy | {BRAND}", "Privacy policy", f"""<p>Last updated {today}.</p>
      <h2>What we collect</h2><p>When you send a request we collect your name, phone number, email, lake, the service you need, your notes, any photo you upload, and the page you sent it from. When you call our 574 number, the call may be recorded.</p>
      <h2>How we use it</h2><p>We send your request to one independent local provider so they can contact you about the work. We may contact you ourselves to confirm details or follow up. We do not sell your information to lists or to multiple contractors.</p>
      <h2>Texts and calls</h2><p>By checking the consent box you agree that we and the one provider we match you with may call or text you about your request. Message and data rates may apply. Reply STOP to opt out at any time.</p>
      <h2>Photos</h2><p>Photos are stored in our Google Drive and shared with the provider through a view-only link and an email attachment.</p>
      <h2>How long we keep it</h2><p>We keep request records for billing and quality purposes and delete them on request.</p>
      <h2>Contact</h2><p>To see or delete your information, call {PHONE_DISPLAY}.</p>""",
          "/privacy/", "How CedarTide collects and uses homeowner request information.")
    prose(f"Terms of Use | {BRAND}", "Terms of use", f"""<p>Last updated {today}.</p>
      <h2>Referral service only</h2><p>{DISCLAIMER}</p>
      <h2>No guarantees</h2><p>We do not guarantee that a provider will be available, or any provider's price, schedule, licensing, insurance or workmanship. Planning ranges shown on this site are general ballparks, not quotes.</p>
      <h2>Your responsibility</h2><p>Check any provider's insurance, references and written estimate before you hire them. Any contract is between you and the provider.</p>
      <h2>Limitation of liability</h2><p>To the fullest extent allowed by law, {BRAND} is not liable for any work, damage, delay or dispute between a homeowner and a provider.</p>""",
          "/terms/", "Terms of use for CedarTide, an independent referral service.")


def build_404():
    page("/404.html", f"Page not found | {BRAND}", "Page not found.",
         f"""    <section class="mx-auto max-w-3xl px-4 py-24 text-center">
      <h1 class="display text-6xl">That page drifted off.</h1>
      <p class="mt-4 text-muted">Try the <a class="text-lake underline" href="/">homepage</a> or call <a class="font-semibold text-lake tabular-nums" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p>
    </section>""", noindex=True)


def build_sitemap():
    today = datetime.date.today().isoformat()
    paths = ["/"] + [f"/{s['slug']}/" for s in SERVICES] + [f"/lakes/{l['slug']}/" for l in LAKES] + \
            ["/how-it-works/", "/for-contractors/", "/privacy/", "/terms/"]
    urls = "".join(f"  <url><loc>{DOMAIN}{p}</loc><lastmod>{today}</lastmod></url>\n" for p in paths)
    with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    with open(os.path.join(OUT, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")


def relativize_links():
    """Rewrite root links (href="/x/") to relative ones so the site works on any host or sub-path.
    404.html keeps root links because GitHub Pages serves it at any depth."""
    import re
    for root, _, files in os.walk(OUT):
        for fn in files:
            if not fn.endswith(".html") or (fn == "404.html" and root == OUT):
                continue
            fp = os.path.join(root, fn)
            depth = len(os.path.relpath(root, OUT).split(os.sep)) if os.path.relpath(root, OUT) != "." else 0
            prefix = "../" * depth or "./"
            with open(fp) as f:
                t = f.read()
            t2 = re.sub(r'(href|src)="/(?!/)', lambda m: f'{m.group(1)}="{prefix}', t)
            if t2 != t:
                with open(fp, "w") as f:
                    f.write(t2)


if __name__ == "__main__":
    for s in SERVICES: build_service(s)
    for l in LAKES: build_lake(l)
    build_how_it_works(); build_contractors(); build_legal(); build_404(); build_sitemap()
    relativize_links()
    print("Built into", os.path.abspath(OUT))
