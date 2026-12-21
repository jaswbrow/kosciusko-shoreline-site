# Kosciusko Shoreline Pros: Setup (about 25 minutes, once)

Files:
- The website now lives in `/site/` (see `/site-src/README.md`). The homepage is `site/index.html`.
- `Code.gs`: the Apps Script lead router.
- `appsscript.json`: the script manifest. It sets Eastern time and a public web app.

## 1. Sheet + script
1. Create a Google Sheet named **KSP Leads**. Use the same Google account that will send the lead emails.
2. Go to **Extensions > Apps Script**. Paste in all of `Code.gs`, and set `ADMIN_EMAIL` to your own address.
3. Optional: under **Project Settings**, turn on "Show appsscript.json" and paste in `appsscript.json`.
4. Run `setupSheets` and approve the permissions it asks for (Sheets, Gmail send, Drive). This step creates:
   - the **Leads** tab: `Timestamp | Season | Service | Lake | Name | Phone | Email | Notes | Photo_URL | Assigned_Partner | Status`
   - the **Partners** tab: `Company | Contact | Email | SMS_Phone | Active_Season | Services | Lakes | Status`
   - dropdowns for Status and Active_Season, plus one paused example partner
   - a Drive folder named `Kosciusko_Lead_Photos`
5. Run `testRouter`, then check the Leads tab and your inbox. Delete the test rows when you're done.

## 2. Deploy
1. Go to **Deploy > New deployment > Web app**. Set **Execute as: Me** and **Who has access: Anyone**.
2. Copy the `/exec` URL and paste it into `APPS_SCRIPT_URL` in `site/assets/site.js` (one place for every page).
3. **After every code edit**, go to **Deploy > Manage deployments > pencil > New version > Deploy**. If you skip this, your edits stay offline.
4. Host the whole `site/` folder anywhere static: Netlify, Cloudflare Pages, GitHub Pages, or Replit. Point `kosciuskoshoreline.com` at it.

## 3. Filling in the Partners tab
- **Services:** list them separated by commas. You can use keys or plain names:
  `seawall, pier-dock, boat-lift, rip-rap, winterization, snow-removal, home-watch, spring-prebook, open-close, rental-cleaning, hot-tub, septic, pest-control`, or `all`. Year-round providers (cleaners, caretakers, septic, pest) should use `Year-Round` in Active_Season.
- **Lakes:** list them separated by commas. You can use keys or plain names, such as "Wawasee, Tippecanoe":
  `lake-wawasee, syracuse-lake, tippecanoe-lake, webster-lake, chapman-lake, winona-lake, dewart-lake, barbee-lakes, james-lake, oswego-lake, pike-lake, center-lake, other-kosciusko`, or `all`
- Lake names must match in full, so "Tippecanoe" will not match "Little Tippecanoe."
- A lead goes to a partner only when all of these are true: Status is `Active`, Active_Season is `Year-Round` or the current season, and both the service and the lake are in that partner's cells.
- **Each lead goes to one partner only.** If several partners match, the one with the fewest leads this month gets it. Ties go to whoever is listed higher on the tab.
- A lead with no service or no lake is marked `Needs Review` and comes only to you. A lead that no partner matches is marked `UNCLAIMED` and also goes to you, as a cold-outreach lead.

## 4. Optional SMS (Twilio)
Add `TWILIO_SID`, `TWILIO_TOKEN`, and `TWILIO_FROM` (`+1574XXXXXXX`) under **Project Settings > Script Properties**, then fill in a partner's SMS_Phone. SMS is sent only for leads that matched a partner.

## 5. Linking from the permanent pages
Every service page and lake page should link to the form with the right choice already filled in:
- `/seawall-repair/` → `/?service=seawall#quote`
- `/lakefront-snow-removal/` → `/?service=snow-removal#quote`
- `/lakes/lake-wawasee/` → `/?lake=lake-wawasee#quote`
- Add `?season=summer` or `?season=winter` to preview either mode on any device.

## Before going live
- **Replace these placeholders:** `(574) 395-7859` / `+15743957859` (it appears in the header, hero, thank-you message, footer and schema), `APPS_SCRIPT_URL`, and `ADMIN_EMAIL`.
- **Confirm the sample-estimate ranges** in the `PREVIEW` block of `index.html` with your partners. They are labeled as planning ballparks, but a homeowner will still hold a contractor to them.
- **Photo links are set to "anyone with the link,"** so partners can open them without a Google account. The photo is also attached to the partner's email. To keep photos private, set `PHOTO_LINK_SHARING = false`.
- **Email limits.** A free Gmail account can send about 100 emails a day. If you run low, the lead is still logged, and you get an email asking you to forward it by hand.
- **Partner spam folders.** Ask each partner to whitelist your sending address during onboarding.
- **Call recording.** Many callers come from Chicago, and Illinois requires everyone on a call to consent to recording. Turn on a "this call may be recorded" greeting in CallRail or Twilio on the 574 number.
- **Google Business Profile.** Google's rules don't allow profiles for lead-generation or referral businesses that don't do the work themselves. Expect to rank in organic results, not the Map Pack. Map Pack rankings come through the partner's own profile once they rent the site.
- **Tailwind CDN** is fine for launch. If PageSpeed scores matter later, swap it for a compiled CSS file.
