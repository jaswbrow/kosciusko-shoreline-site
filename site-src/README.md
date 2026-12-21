# CedarTide: website

`/docs/` is the finished static site. Upload that whole folder to any static host. There's no build step to go live.

```
site/
  index.html                          homepage (hand-edited: season toggle, estimate preview)
  assets/site.js                      shared form + photo + season code. APPS_SCRIPT_URL lives here
  seawall-repair/ piers-docks-boat-lifts/ winterization-shrink-wrap-storage/
  lakefront-snow-removal/ winter-home-watch/            permanent service pages
  lake-house-opening-closing/ vacation-rental-cleaning/ lake-home-maintenance/   year-round lake home care
  lakes/{lake-wawasee,syracuse-lake,tippecanoe-lake,webster-lake,chapman-lake,winona-lake,
         dewart-lake,barbee-lakes,james-lake,oswego-lake,pike-lake,center-lake}/
  how-it-works/ for-contractors/ privacy/ terms/ 404.html
  sitemap.xml robots.txt
```

## Editing pages
- **Homepage:** edit `docs/index.html` directly.
- **Service, lake and supporting pages:** edit the text in `site-src/content.py` or the templates in `site-src/build.py`, then run `python3 build.py`. That rebuilds every page except the homepage. It also sets the phone number in one place.
- **Form endpoint:** set `APPS_SCRIPT_URL` in `docs/assets/site.js`.
- **Backend:** `/lead-router/Code.gs`. It handles both homeowner leads and contractor applications. Applications go to a "Partner Applications" tab, which is created automatically.

## Before launch
- Replace `(574) 395-7859`. It appears in `content.py` (rebuild afterward), in `docs/index.html`, and in `docs/assets/site.js`.
- Confirm the planning price ranges, in `content.py` (`costs`) and in the homepage `PREVIEW` block.
- The privacy and terms pages are plain-English starters, not legal advice. Have someone review them before you run ads.
- Submit `sitemap.xml` in Google Search Console after launch.
- Each page has its own form with the service or lake already selected. Every form posts to the same router.

## Homepage hero
- `site-src/hero/render.py` renders the lake house model (one key light, real ground shadow) into `docs/assets/hero-*.webp`. Rerun it only to change the model; its header lists the setup. If you change the camera or the boat, copy the printed `HERO_GEO` into `docs/assets/hero.js`.
- `docs/assets/hero.js` moves the water and rocks the boat. It is the site's only animation, and it stays still for visitors who ask for reduced motion.
- One typeface everywhere: Archivo. Headlines use its 900 weight at 62% width.
