# Cirrus Redact — Microsoft Store Submission Package (osnutek / draft)

> Status: DRAFT — to fill JSON/info below must only be SUBMITTED after the developer
> account + real code-signing cert exist (see Store-readiness checklist at the end).
> All app facts; account + cert are the hard gate. Author: preparation for florijan12.

Live site & existing materials to reuse for the listing:
- Website: https://cirrusredact.com (index.html, politika-zasebnosti.html, screenshots/)
- Privacy policy: https://cirrusredact.com/politika-zasebnosti.html
- Source (AGPL-3.0): https://github.com/florijan12/cirrusredact
- Support email: info@cirrusredact.com

---

## 1) Package (technical) facts to enter in Partner Center

| Field | Value to enter |
|---|---|
| **Package name** | CirrusRedact.Desktop (final name assigned by Store on first upload; keep Name/Publisher identity from the MSIX manifest) |
| **Publisher (identity)** | Set to the authenticated Partner Center account's verified publisher — REPLACES `CN=CirrusRedactDev`. Do NOT submit the dev cert identity. |
| **OS min version** | Windows 10 Version 1809 (10.0.17763.0) — already the manifest `TargetDeviceFamily MinVersion` |
| **Architecture** | x64 |
| **Version** | 0.1.x.x (bump per build — never reuse an installed version) |
| **Language** | sl-SI (primary), also add en-US |
| **Package type** | Desktop (win32, via Desktop Bridge) — `APP_TYPE="Centennial"`, `runFullTrust` |

**Store submission URL shapes:** the listing lives under your account:
`apps.microsoft.com` → your product page (Slovenian + English stores).

## 2) Listing — store description

### Name (display)
```
Cirrus Redact
```

### Short description (up to 100 chars)
```
SL: Anonimizacija in psevdonimizacija osebnih podatkov v PDF-jih — 100 % na vaši napravi.
EN: Anonymize & pseudonymize personal data in PDFs — 100 % on your device.
```

### Long description (Slovenian — primary; paste into the sl-SI listing)
```
Cirrus Redact je namizna aplikacija za trajno anonimizacijo ali psevdonimizacijo
osebnih podatkov v slovenskih PDF dokumentih in besedilu. Vsa obdelava poteka
LOKALNO na vaši napravi — vsebina dokumentov se nikoli ne pošlje na naš strežnik.

Kaj zazna in obdela (prilagojeno slovenskim podatkom):
• EMŠO, davčna številka, IBAN, telefonska številka
• ime in priimek, naslovi, registrske tablice
• e-poštni naslovi in druge vrste osebnih podatkov
• OCR za skenirane dokumente (deluje brez internetne povezave)

Dva načina obdelave:
• Trajna anonimizacija – odstrani podatke.
• Psevdonimizacija [OSEBA_1] – nadomesti podatke z oznakami, izvirnike pa
  shranite v GDPR ključ (.json), s katerim lahko obnovite vrednosti, kadar
  je to pravno utemeljeno.

Pred končno uporabo lahko vsak zaznan podatek pregledate in odkljukate na
seznamu, dodate lastne besede in odstranite metapodatke PDF.

Zakaj Cirrus Redact?
• 100 % lokalno in offline — brez oblaka, brez nalaganja dokumentov.
• Slovenski identifikatorji in slovenski jezik.
• Ročni pregled pred končno uporabo.
• Brezplačna, prosta programska oprema pod licenco AGPL-3.0

Pred distribucijo občutljivih dokumentov preverite zakonito obdelavo in
ustrezno pravno podlago; model in OCR lahko izpustita podatke, zato pred
končno uporabo vedno ročno preverite celoten dokument.
```

### Long description (English — en-US)
```
Cirrus Redact is a desktop app that permanently anonymizes or pseudonymizes
personal data in Slovenian PDF documents and text. Everything runs LOCALLY on
your device — document contents are never sent to our server.

Detects and processes Slovenian-specific data:
• EMŠO (national ID), tax number, IBAN, phone numbers
• name and surname, street addresses, license plates
• email addresses and other personal-data types
• OCR for scanned documents (works fully offline)

Two processing modes:
• Permanent anonymization – removes data.
• Pseudonymization [OSEBA_1] – replaces data with labels and saves a GDPR key
  (.json) that lets you restore the original values when legally justified.

Review every detected item, toggle it, add your own words, and strip PDF
metadata before creating the final document.

Why Cirrus Redact?
• 100 % local and offline — no cloud, no file uploads.
• Slovenian identifiers and language.
• Manual review before final use.
• Free, open source under AGPL-3.0.

Users are responsible for lawful processing and a valid legal basis; the model
and OCR can miss data, so always review the full document before final use.
```

## 3) What's new (release notes, v0.1.0.4)
```
SL: Prva različica: anonimizacija/psevdonimizacija PDF in besedila, OCR za
skenirane dokumente, GDPR ključ za psevdonimizacijo, obnova iz ključa, ročni
pregled, odstranjevanje metapodatkov PDF.
EN: Initial release: PDF & text anonymization/pseudonymization, OCR for
scanned docs, GDPR pseudonymization key with restore, manual review, PDF
metadata removal.
```

## 4) Category & age rating

| Field | Value |
|---|---|
| **Primary category** | Utilities → File management (or "Office productivity"); pick per Partner Center options at time of upload |
| **Privacy URL** | https://cirrusredact.com/politika-zasebnosti.html |
| **Support URL** | https://cirrusredact.com/ |
| **Age rating** | 3+ (no violent/adult content; no user-generated content served) |
| **Paid/Free** | Free (matches AGPL-commercial "free to use"; monetize later if ever needed) |
| **Contacts** | support florijan12's verified account email; public email info@cirrusredact.com |
| **Website** | https://cirrusredact.com |
| **System requirements** | Windows 10 1809+ x64; ~2.5 GB disk (model bundle); 8 GB RAM recommended |
| **Also available on** (brand/listing field) | cirrusredact.com |

## 5) Capabilities & notes (Partner Center / package)
Manifest declares: `runFullTrust`, `privateNetworkClientServer`, `internetClient`.
- The app runs a localhost (127.0.0.1) backend for its UI (WebView2 window).
  This is loopback-local and does NOT open inbound network ports. Document under
  **"Notes for certification"**: internal loopback HTTP only, bound to 127.0.0.1.
- `runFullTrust`: required because the app is a win32/Desktop-Bridge app and
  executes the bundled CPython runtime. Include a short justification line:
  "Desktop app with self-contained local ML/OCR runtime; no elevated privileges."

## 6) Assets to prepare (before upload)
Store requires: 1 logo 300x300 (PNG), 1 box art 3000x3000 or ~1240x600 (PNG),
9+ screenshots 1366x768 (or 1920x1080), optional trailers.

Existing screenshots in repo (captured from the real app, fake PII):
`website/screenshots/1-izbira-datotek.png`, `2-analiza-entitete.png`,
`3-rezultat-predogled.png`, `4-besedilo-rezultat.png` (PNG). Use these 4 as
the core; crop each to 1366x768 and export new PNGs under `store/assets/`.
Add 1 screenshot of the PDF restore (Obnovitev PDF) view. Generate package
logo 300x300 from `website/logo.svg`/`logo.svg`.

---

## 7) Store-readiness checklist (what still blocks SUBMIT)

Required before submission (account-level, only user can do):
- [ ] **Microsoft Partner/Developer account** (verified; ~USD 19 one-time) for florijan12/entity
- [ ] **Real code-signing cert** (OV/EV from a Microsoft-trusted CA) OR submit
      an unsigned package and let the Store sign it on first upload; then keep the
      manifest Publisher = the account's verified publisher (NOT `CN=CirrusRedactDev`)
- [ ] Privacy-policy URL is live (already at cirrusredact.com/politika-zasebnosti.html) — verify domain serves it
- [ ] Support URL live (cirrusredact.com)
- [ ] Choose the actual Microsoft Store product **Name** (display + package identity)

Recommended before submission (code-level, I can do):
- [ ] Re-run appcert on the FINAL signed package (dev-cert build already = OVERALL PASS;
      final cert shouldn't change the FAIL state)
- [ ] Optionally try to clear the single optional "Blocked executables" WACK warning
      by pruning unused stdlib/test files + binary-string patching — LOW priority
      (test is OPTIONAL; report already OVERALL PASS)
- [ ] Generate Store-size assets (see §6) into store/assets/
- [ ] Decide final listing language set (sl-SI + en-US)

## 8) Legal notes
- Licensed **AGPL-3.0**, commercial use allowed; source at github.com/florijan12/cirrusredact.
- **AGPL + Store**: the Store's App Store Agreement and AGPL can interact oddly
  (the "Corresponding Source" offer vs. store terms). Have a quick legal check
  before monetizing; free distribution is the safe default.
- Data controller is the user; app is a tool. The privacy policy covers the site +
  newsletter consent (Cloudflare processor). The desktop app processes locally,
  so it's "no personal data processed by the publisher" — match privacy policy wording.

---
_Generated 2026-12-29. Deliberately DRAFT — do not submit identity/listing until the
developer account + real signing are in place._