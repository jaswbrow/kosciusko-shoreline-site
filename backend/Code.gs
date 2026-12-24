/**
 * CedarTide — Lead Logger & Dual-Season Router (v2)
 * Google Sheets + Apps Script. $0/mo. Replaces Make.com / Zapier.
 *
 * Sheet tabs:
 *   Leads:    Timestamp | Season | Service | Lake | Name | Phone | Email | Notes | Photo_URL | Assigned_Partner | Status
 *   Partners: Company | Contact | Email | SMS_Phone | Active_Season | Services | Lakes | Status
 *
 * Fixes over v1:
 *  1. Blank/unknown service or lake never matches a partner (goes to admin as "Needs Review").
 *  2. Accepts text/plain JSON (what index.html sends) so there is no CORS preflight.
 *  3. Formula-injection guard on every value written to the sheet.
 *  4. Whole-name matching on comma-separated partner cells ("Tippecanoe" != "Little Tippecanoe").
 *  5. Honeypot + time-trap + duplicate filter + daily mail-quota guard.
 *  6. SMS only fires when a partner actually matched and Twilio is configured.
 *
 * Extras: photo saved to Drive (link in the sheet, also attached to the email), lead IDs,
 * Eastern-time season switch, fair rotation when several partners cover the same lake and service,
 * one-click setupSheets() and testRouter().
 */

// ======================= CONFIG =======================
const SHEET_LEADS = 'Leads';
const SHEET_PARTNERS = 'Partners';
const ADMIN_EMAIL = 'your-email@domain.com';        // <-- CHANGE: gets unclaimed/review leads + alerts
const BRAND = 'CedarTide';
const TZ = 'America/Indiana/Indianapolis';          // Kosciusko County is Eastern time
const PHOTO_FOLDER_NAME = 'Kosciusko_Lead_Photos';  // Drive folder, auto-created on first run
const PHOTO_LINK_SHARING = true;                    // "Anyone with the link can view", so partners can open it
const MAX_PHOTOS = 1;
const DUPLICATE_WINDOW_MIN = 30;                    // same phone + service within 30 min = duplicate
const MIN_FILL_SECONDS = 4;                         // bots submit instantly
const MAIL_QUOTA_RESERVE = 5;                       // keep a few sends for admin alerts

// Canonical services. Keys are what the form sends. Partner cells can use keys, labels or aliases.
const SERVICES = {
  // Summer
  'seawall':        { label: 'Seawall Repair',                 aliases: ['seawall repair', 'seawalls', 'seawall rebuild', 'seawall repair rebuilds'] },
  'pier-dock':      { label: 'Pier / Dock Install',            aliases: ['piers', 'docks', 'pier', 'dock', 'pier install', 'dock install', 'piers docks', 'piers docks conversions'] },
  'boat-lift':      { label: 'Boat Lift Service',              aliases: ['boat lift', 'boat lifts', 'lifts', 'hydraulic boat lifts'] },
  'rip-rap':        { label: 'Rip-Rap / Erosion',              aliases: ['riprap', 'rip rap', 'erosion', 'erosion control', 'shoreline erosion'] },
  // Winter
  'winterization':  { label: 'Boat Winterization / Storage',   aliases: ['winterization', 'boat winterization', 'winterize', 'shrink-wrap', 'shrink wrap', 'storage', 'boat storage', 'heated storage', 'cold storage'] },
  'snow-removal':   { label: 'Snow Removal',                   aliases: ['snow', 'snow plowing', 'plowing', 'lakefront snow removal'] },
  'home-watch':     { label: 'Winter Home Watch',              aliases: ['home watch', 'house watch', 'vacant home watch', 'vacant home checks'] },
  'spring-prebook': { label: 'Spring Pier / Seawall Pre-Book', aliases: ['pre-book', 'prebook', 'pre-booking', 'spring pre-book', 'spring prebook'] },
  // Year-round lake home care (partners usually set Active_Season = Year-Round)
  'open-close':      { label: 'Lake House Opening / Closing',   aliases: ['opening', 'closing', 'open close', 'opening closing', 'house opening', 'house closing', 'lake house opening closing', 'plumbing winterization', 'house winterization'] },
  'rental-cleaning': { label: 'Vacation Rental Cleaning',       aliases: ['cleaning', 'turnover', 'turnover cleaning', 'rental cleaning', 'airbnb cleaning', 'vacation rental cleaning', 'house cleaning'] },
  'hot-tub':         { label: 'Hot Tub Service',                aliases: ['hot tub', 'hot tubs', 'spa', 'spa service', 'hot tub service'] },
  'septic':          { label: 'Sewer Hookup / Septic',          aliases: ['septic', 'sewer', 'sewer hookup', 'sewer connection', 'septic tank closing', 'septic pumping', 'septic inspection', 'septic service'] },
  'pest-control':    { label: 'Pest Control',                   aliases: ['pest', 'pests', 'pest control', 'exterminator'] }
};

// Canonical lakes (keys match the permanent /lakes/ URLs). "all" in a partner cell = whole county.
const LAKES = {
  'lake-wawasee':    { label: 'Lake Wawasee',    aliases: ['wawasee'] },
  'syracuse-lake':   { label: 'Syracuse Lake',   aliases: ['syracuse'] },
  'tippecanoe-lake': { label: 'Tippecanoe Lake', aliases: ['tippecanoe', 'tippy', 'lake tippecanoe'] },
  'webster-lake':    { label: 'Webster Lake',    aliases: ['webster'] },
  'chapman-lake':    { label: 'Chapman Lake',    aliases: ['chapman', 'big chapman', 'little chapman'] },
  'winona-lake':     { label: 'Winona Lake',     aliases: ['winona'] },
  'dewart-lake':     { label: 'Dewart Lake',     aliases: ['dewart'] },
  'barbee-lakes':    { label: 'Barbee Lakes chain', aliases: ['barbee', 'barbee lake', 'barbee chain', 'big barbee', 'little barbee', 'sechrist', 'kuhn', 'banning', 'irish lake', 'sawmill', 'shoe lake'] },
  'james-lake':      { label: 'James Lake',      aliases: ['james', 'lake james'] },
  'oswego-lake':     { label: 'Oswego Lake',     aliases: ['oswego'] },
  'pike-lake':       { label: 'Pike Lake',       aliases: ['pike', 'little pike'] },
  'center-lake':     { label: 'Center Lake',     aliases: ['center'] },
  'other-kosciusko': { label: 'Other',           aliases: ['other lake', 'other kosciusko county lake'] }
};

// Column order matters: the script writes and reads by position.
const LEAD_HEADERS = ['Timestamp', 'Season', 'Service', 'Lake', 'Name', 'Phone', 'Email', 'Notes',
                      'Photo_URL', 'Assigned_Partner', 'Status'];
const PARTNER_HEADERS = ['Company', 'Contact', 'Email', 'SMS_Phone', 'Active_Season', 'Services', 'Lakes', 'Status'];

// ======================= ENTRY POINTS =======================
function doGet() {
  return json_({ status: 'ok', service: BRAND + ' lead router' });
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(20000);
    const data = parseBody_(e);

    // --- Spam filters: silently "succeed" so bots learn nothing ---
    if (data.company_website) return json_({ status: 'success' });   // honeypot
    const elapsed = Number(data.elapsed_ms || 0) / 1000;
    if (elapsed && elapsed < MIN_FILL_SECONDS) return json_({ status: 'success' });

    // --- Contractor applications from /for-contractors/ ---
    if (data.form === 'partner') return handlePartnerApplication_(data);

    // --- Normalize + validate ---
    const lead = normalizeLead_(data);
    const problems = validateLead_(lead);
    if (problems.length) return json_({ status: 'error', message: problems.join(' ') });
    if (isDuplicate_(lead)) return json_({ status: 'success', duplicate: true });

    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const season = currentSeason_();
    const leadId = 'CT-' + Utilities.formatDate(new Date(), TZ, 'yyMMdd-HHmm') + '-' +
                   Math.random().toString(36).slice(2, 5).toUpperCase();

    // --- Photo (optional). Form sends `photo`; `photos` array also accepted. ---
    const photos = savePhotos_(data.photo ? [data.photo] : data.photos, leadId);

    // --- Route ---
    const partner = (lead.serviceKey && lead.lakeKey) ? findPartner_(ss, season, lead) : null;
    const assignedName = partner ? partner.company : 'UNCLAIMED';
    const leadStatus = partner ? 'Sent - Exclusive'
                     : (lead.serviceKey && lead.lakeKey ? 'Unclaimed - Outreach Queue' : 'Needs Review - Missing Info');

    // --- Log (lead ID goes at the front of Notes for billing/disputes) ---
    ss.getSheetByName(SHEET_LEADS).appendRow([
      new Date(), season, lead.serviceLabel, lead.lakeLabel, lead.name, lead.phone, lead.email,
      `[${leadId}] ${lead.notes}`.trim(), photos.map(p => p.url).join('\n'), assignedName, leadStatus
    ].map(safeCell_));

    // --- Notify ---
    sendLeadEmail_(lead, leadId, season, partner, photos);
    if (partner && partner.smsPhone) {
      sendTwilioSMS_(partner.smsPhone,
        `${BRAND}: new exclusive ${lead.lakeLabel} lead (${lead.serviceLabel}). ` +
        `${lead.name} ${lead.phone}. Lead ${leadId}. Details in your email.`);
    }

    return json_({ status: 'success', leadId: leadId });
  } catch (err) {
    console.error(err && err.stack ? err.stack : err);
    try { MailApp.sendEmail(ADMIN_EMAIL, `[${BRAND}] Router error`, String(err && err.stack || err)); } catch (_) {}
    return json_({ status: 'error', message: 'Something went wrong on our end.' });
  } finally {
    try { lock.releaseLock(); } catch (_) {}
  }
}

// ======================= CONTRACTOR APPLICATIONS =======================
const SHEET_APPLICATIONS = 'Partner Applications';
const APPLICATION_HEADERS = ['Timestamp', 'Company', 'Name', 'Phone', 'Email', 'Services', 'Lakes', 'Notes', 'Status'];

function handlePartnerApplication_(d) {
  const app = {
    company: clean_(d.company, 120), name: clean_(d.name, 80), phone: formatPhone_(d.phone),
    email: clean_(d.email, 120).toLowerCase(), services: clean_(d.services, 300),
    lakes: clean_(d.lakes, 300), notes: clean_(d.notes, 1500)
  };
  if (!app.name || app.phone.replace(/\D/g, '').length !== 10) {
    return json_({ status: 'error', message: 'Please add your name and a 10-digit phone number.' });
  }
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(SHEET_APPLICATIONS);
  if (!sh) {
    sh = ss.insertSheet(SHEET_APPLICATIONS);
    sh.getRange(1, 1, 1, APPLICATION_HEADERS.length).setValues([APPLICATION_HEADERS]).setFontWeight('bold');
    sh.setFrozenRows(1);
  }
  sh.appendRow([new Date(), app.company, app.name, app.phone, app.email, app.services, app.lakes, app.notes, 'New']
    .map(safeCell_));
  if (MailApp.getRemainingDailyQuota() > 0) {
    MailApp.sendEmail({
      to: ADMIN_EMAIL, name: BRAND, replyTo: app.email || ADMIN_EMAIL,
      subject: `[${BRAND}] New contractor application: ${app.company || app.name}`,
      body: Object.keys(app).map(k => `${k}: ${app[k] || '-'}`).join('\n')
    });
  }
  return json_({ status: 'success' });
}

// ======================= PARSING / VALIDATION =======================
function parseBody_(e) {
  if (!e) return {};
  if (e.postData && e.postData.contents) {
    try { return JSON.parse(e.postData.contents); } catch (_) { /* fall through to form params */ }
  }
  return e.parameter || {}; // application/x-www-form-urlencoded fallback
}

function clean_(v, max) {
  return String(v == null ? '' : v).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '').trim().slice(0, max || 500);
}

function normalizeLead_(d) {
  const serviceKey = resolveKey_(d.service, SERVICES);
  const lakeKey = resolveKey_(d.lake, LAKES);
  return {
    serviceKey, lakeKey,
    serviceLabel: serviceKey ? SERVICES[serviceKey].label : clean_(d.service, 80),
    lakeLabel: lakeKey ? LAKES[lakeKey].label : clean_(d.lake, 80),
    name: clean_(d.name, 80),
    phone: formatPhone_(d.phone),
    email: clean_(d.email, 120).toLowerCase(),
    notes: clean_(d.notes, 1500),
    source: clean_(d.source, 200),
    consent: d.consent === true || String(d.consent) === 'true' || d.consent === 'on'
  };
}

function validateLead_(l) {
  const p = [];
  if (!l.name) p.push('Name is required.');
  if (l.phone.replace(/\D/g, '').length !== 10) p.push('A 10-digit phone number is required.');
  if (l.email && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(l.email)) p.push('Email looks invalid.');
  if (!l.consent) p.push('Please agree to be contacted.');
  // Missing service/lake does NOT reject: it logs as "Needs Review" and goes to admin only.
  return p;
}

function formatPhone_(v) {
  let digits = String(v || '').replace(/\D/g, '');
  if (digits.length === 11 && digits[0] === '1') digits = digits.slice(1);
  if (digits.length !== 10) return clean_(v, 20);
  return `(${digits.slice(0, 3)}) ${digits.slice(3, 6)}-${digits.slice(6)}`;
}

/** Turn "Lake Wawasee", "wawasee", "lake-wawasee" into the canonical key, or '' if unknown/blank. */
function resolveKey_(value, dict) {
  const t = norm_(value);
  if (!t) return '';
  for (const key in dict) {
    if (t === norm_(key) || t === norm_(dict[key].label) || dict[key].aliases.some(a => norm_(a) === t)) return key;
  }
  return '';
}

function norm_(v) {
  return String(v == null ? '' : v).toLowerCase().replace(/&/g, ' ').replace(/[^a-z0-9]+/g, ' ').trim();
}

/** Prevent =, +, -, @ (and tab/CR) values from becoming live formulas. */
function safeCell_(v) {
  if (v instanceof Date || typeof v === 'number') return v;
  const s = String(v == null ? '' : v);
  return /^[=+\-@\t\r]/.test(s) ? "'" + s : s;
}

function isDuplicate_(lead) {
  const cache = CacheService.getScriptCache();
  const key = 'dup_' + lead.phone.replace(/\D/g, '') + '_' + (lead.serviceKey || 'x');
  if (cache.get(key)) return true;
  cache.put(key, '1', DUPLICATE_WINDOW_MIN * 60);
  return false;
}

// ======================= ROUTING =======================
function currentSeason_() {
  const month = Number(Utilities.formatDate(new Date(), TZ, 'M')); // 1–12, Eastern time
  return (month >= 3 && month <= 9) ? 'Summer' : 'Winter';
}

/** Split a partner cell on commas/semicolons/newlines and resolve each token to a canonical key. */
function cellKeys_(cell, dict) {
  const tokens = String(cell || '').split(/[,;\n]/).map(s => s.trim()).filter(Boolean);
  if (tokens.some(t => norm_(t) === 'all')) return ['*'];
  return tokens.map(t => resolveKey_(t, dict)).filter(Boolean);
}

/**
 * Exclusive routing. A partner matches when Status is Active, Active_Season is Year-Round or the
 * current season, and both the Services and Lakes cells include the lead's service and lake.
 * If several match, the one with the fewest leads this calendar month gets it.
 * Ties go to the partner listed higher on the tab, so put your best-paying partner first.
 */
function findPartner_(ss, season, lead) {
  const rows = ss.getSheetByName(SHEET_PARTNERS).getDataRange().getValues();
  const matches = [];
  for (let i = 1; i < rows.length; i++) {
    const [company, contact, email, smsPhone, activeSeason, services, lakes, status] = rows[i];
    if (String(status).trim().toLowerCase() !== 'active') continue;
    if (!String(email).trim() || !String(company).trim()) continue;
    const s = String(activeSeason).trim().toLowerCase();
    if (!(s === 'year-round' || s === season.toLowerCase())) continue;
    const svc = cellKeys_(services, SERVICES);
    const lk = cellKeys_(lakes, LAKES);
    if (!(svc.includes('*') || svc.includes(lead.serviceKey))) continue;
    if (!(lk.includes('*') || lk.includes(lead.lakeKey))) continue;
    matches.push({ company: String(company).trim(), contact: String(contact), email: String(email).trim(),
                   smsPhone: String(smsPhone || '').trim() });
  }
  if (matches.length <= 1) return matches[0] || null;

  const counts = leadsThisMonthByPartner_(ss);
  let best = matches[0];
  matches.forEach(m => { if ((counts[m.company] || 0) < (counts[best.company] || 0)) best = m; });
  return best;
}

/** Counts this month's leads per Assigned_Partner from the most recent 2,000 Leads rows. */
function leadsThisMonthByPartner_(ss) {
  const sh = ss.getSheetByName(SHEET_LEADS);
  const last = sh.getLastRow();
  const counts = {};
  if (last < 2) return counts;
  const start = Math.max(2, last - 1999);
  const monthKey = Utilities.formatDate(new Date(), TZ, 'yyyy-MM');
  sh.getRange(start, 1, last - start + 1, 10).getValues().forEach(r => {   // columns A..J
    const ts = r[0] instanceof Date ? r[0] : new Date(r[0]);
    if (isNaN(ts) || Utilities.formatDate(ts, TZ, 'yyyy-MM') !== monthKey) return;
    const name = String(r[9]).trim();
    if (name && name !== 'UNCLAIMED') counts[name] = (counts[name] || 0) + 1;
  });
  return counts;
}

// ======================= PHOTOS =======================
function savePhotos_(photos, leadId) {
  if (!Array.isArray(photos) || !photos.length) return [];
  const folder = getPhotoFolder_();
  const out = [];
  photos.filter(Boolean).slice(0, MAX_PHOTOS).forEach((p, i) => {
    const m = /^data:(image\/(jpeg|png|webp));base64,(.+)$/.exec(String(p.data || p));
    if (!m) return;
    const bytes = Utilities.base64Decode(m[3]);
    if (bytes.length > 8 * 1024 * 1024) return; // 8 MB cap (the form resizes to ~300 KB)
    const ext = m[2] === 'jpeg' ? 'jpg' : m[2];
    const blob = Utilities.newBlob(bytes, m[1], `${leadId}${MAX_PHOTOS > 1 ? '-' + (i + 1) : ''}.${ext}`);
    const file = folder.createFile(blob);
    if (PHOTO_LINK_SHARING) {
      // Some Workspace domains block public links. The photo is still attached to the email.
      try { file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW); } catch (err) { console.warn(err); }
    }
    out.push({ blob: blob, url: file.getUrl() });
  });
  return out;
}

function getPhotoFolder_() {
  const props = PropertiesService.getScriptProperties();
  const id = props.getProperty('PHOTO_FOLDER_ID');
  if (id) { try { return DriveApp.getFolderById(id); } catch (_) {} }
  const existing = DriveApp.getFoldersByName(PHOTO_FOLDER_NAME);
  const folder = existing.hasNext() ? existing.next() : DriveApp.createFolder(PHOTO_FOLDER_NAME);
  props.setProperty('PHOTO_FOLDER_ID', folder.getId());
  return folder;
}

// ======================= NOTIFICATIONS =======================
function sendLeadEmail_(lead, leadId, season, partner, photos) {
  const quota = MailApp.getRemainingDailyQuota();
  if (quota <= 0) return;
  if (quota <= MAIL_QUOTA_RESERVE && partner) {
    // Out of headroom: the lead is already logged. Alert admin once instead of emailing the partner.
    MailApp.sendEmail(ADMIN_EMAIL, `[${BRAND}] Mail quota low`,
      `Lead ${leadId} was logged but not emailed to ${partner.company} (${partner.email}). Forward it manually.`);
    return;
  }

  const subject = partner
    ? `[${BRAND}] New Exclusive Lead [${lead.lakeLabel}]: ${lead.serviceLabel} (${leadId})`
    : `[${BRAND}] UNCLAIMED Lead [${lead.lakeLabel || '?'}]: ${lead.serviceLabel || '?'} — Send Cold Outreach (${leadId})`;

  const body = [
    `New Lakefront Estimate Request (${season} Mode)`,
    `Lead ID: ${leadId}`,
    '---------------------------------------------',
    `Lake: ${lead.lakeLabel || '(missing)'}`,
    `Service: ${lead.serviceLabel || '(missing)'}`,
    `Homeowner: ${lead.name}`,
    `Phone: ${lead.phone}`,
    `Email: ${lead.email || '(not given)'}`,
    `Notes: ${lead.notes || '(none)'}`,
    `Photo: ${photos.length ? photos.map(p => p.url).join(' ') + ' (also attached)' : '(none)'}`,
    `Assigned To: ${partner ? partner.company : 'UNCLAIMED'}`,
    '',
    partner ? 'This lead is exclusive to you. Please call the homeowner within 1 business hour.' : `Source: ${lead.source}`,
    '',
    `${BRAND} is an independent referral service, not a contractor. Indiana DNR permits, pricing, ` +
    'and workmanship are solely between the homeowner and the selected provider.'
  ].join('\n');

  MailApp.sendEmail({
    to: partner ? partner.email : ADMIN_EMAIL,
    subject: subject,
    body: body,
    replyTo: lead.email || ADMIN_EMAIL,
    name: BRAND,
    attachments: photos.map(p => p.blob)
  });
}

/**
 * Optional Twilio SMS. Add these in Project Settings > Script Properties:
 *   TWILIO_SID, TWILIO_TOKEN, TWILIO_FROM (your 574 number, +1574XXXXXXX)
 * Does nothing if any are missing. Never throws into doPost.
 */
function sendTwilioSMS_(toPhone, message) {
  try {
    const p = PropertiesService.getScriptProperties();
    const sid = p.getProperty('TWILIO_SID'), token = p.getProperty('TWILIO_TOKEN'), from = p.getProperty('TWILIO_FROM');
    if (!sid || !token || !from || !toPhone) return;
    let digits = String(toPhone).replace(/\D/g, '');
    if (digits.length === 10) digits = '1' + digits;
    UrlFetchApp.fetch(`https://api.twilio.com/2010-04-01/Accounts/${sid}/Messages.json`, {
      method: 'post',
      headers: { Authorization: 'Basic ' + Utilities.base64Encode(sid + ':' + token) },
      payload: { To: '+' + digits, From: from, Body: message.slice(0, 320) },
      muteHttpExceptions: true
    });
  } catch (err) {
    console.error('Twilio failed: ' + err);
  }
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

// ======================= ONE-TIME SETUP & TESTS =======================
/** Run once from the editor: creates both tabs with headers and dropdowns, and the photo folder. */
function setupSheets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  ss.setSpreadsheetTimeZone(TZ);

  const leads = ss.getSheetByName(SHEET_LEADS) || ss.insertSheet(SHEET_LEADS);
  leads.getRange(1, 1, 1, LEAD_HEADERS.length).setValues([LEAD_HEADERS]).setFontWeight('bold');
  leads.setFrozenRows(1);
  leads.getRange('A2:A').setNumberFormat('yyyy-mm-dd hh:mm');
  leads.getRange('K2:K').setDataValidation(SpreadsheetApp.newDataValidation()
    .requireValueInList(['Sent - Exclusive', 'Unclaimed - Outreach Queue', 'Needs Review - Missing Info',
                         'Contacted', 'Quoted', 'Won', 'Lost', 'Not Billable', 'Spam / Invalid'], true).build());

  const partners = ss.getSheetByName(SHEET_PARTNERS) || ss.insertSheet(SHEET_PARTNERS);
  partners.getRange(1, 1, 1, PARTNER_HEADERS.length).setValues([PARTNER_HEADERS]).setFontWeight('bold');
  partners.setFrozenRows(1);
  partners.getRange('E2:E').setDataValidation(SpreadsheetApp.newDataValidation()
    .requireValueInList(['Summer', 'Winter', 'Year-Round'], true).build());
  partners.getRange('H2:H').setDataValidation(SpreadsheetApp.newDataValidation()
    .requireValueInList(['Active', 'Paused', 'Trial', 'Churned'], true).build());
  if (partners.getLastRow() < 2) {
    partners.getRange(2, 1, 1, PARTNER_HEADERS.length).setValues([[
      'EXAMPLE Marine LLC (delete me)', 'Pat Example', ADMIN_EMAIL, '', 'Summer',
      'seawall, rip-rap, pier-dock, boat-lift', 'lake-wawasee, syracuse-lake', 'Paused'
    ]]);
  }

  getPhotoFolder_(); // creates the folder and triggers the Drive permission prompt
  console.log('Setup done. Mail quota left today: ' + MailApp.getRemainingDailyQuota());
}

/** Simulates form posts. Run from the editor, then check the Leads tab and your inbox. */
function testRouter() {
  const fake = (o) => ({ postData: { contents: JSON.stringify(o) } });
  const base = { name: 'Test Homeowner', phone: '574-555-0100', email: 'test@example.com',
                 notes: 'TEST LEAD — ignore', source: 'testRouter', consent: true, elapsed_ms: 9000 };
  CacheService.getScriptCache().removeAll(['dup_5745550100_snow-removal', 'dup_5745550100_x', 'dup_5745550100_home-watch']);
  console.log(doPost(fake(Object.assign({}, base, { service: 'snow-removal', lake: 'lake-wawasee' }))).getContent()); // routed or UNCLAIMED
  console.log(doPost(fake(Object.assign({}, base, { service: '', lake: '' }))).getContent());                         // Needs Review
  console.log(doPost(fake(Object.assign({}, base, { company_website: 'spam.biz' }))).getContent());                   // dropped silently
  console.log(doPost(fake(Object.assign({}, base, { name: '=HYPERLINK("http://x","y")', service: 'home-watch', lake: 'winona' }))).getContent()); // saved as text
}
