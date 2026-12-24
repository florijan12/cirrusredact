# Spletna stran Cirrus Redact (osnutek)

Statična pristajalna stran v enakem vizualnem slogu kot aplikacija. Namen: prenos edinega
(osebnega/lokalnega) builda + prijava na e-novice za preverjanje zanimanja.

## Vsebina

- `index.html` — celotna stran (hero, kako deluje, posnetki delovanja, prenos, obrazec za e-novice, FAQ, noga)
- `logo.svg` — logotip v navigaciji in ikona strani
- `sky-bg.png` — ozadje v enakem slogu kot aplikacija
- `screenshots/` — 4 dejanski posnetki delujoče aplikacije (zajeti s Playwright ob resnični obdelavi
  testnih PDF-jev; vsi osebni podatki na posnetkih so izmišljeni) + 5 posnetkov postopka namestitve
  (`namestitev-*`: prenos, razpakiranje, zagon exe, brskalnik, konzola). Vse slike imajo WebP
  različice (`<picture>` s PNG fallbackom).

## SEO (vgrajeno v index.html)

- **Title** (60 znakov): »Cirrus Redact — anonimizacija PDF brez oblaka, 100 % lokalno«
- **Meta description** (161 znakov) z naštetim PII tipi (EMŠO, davčna, IBAN …) in poudarkom na lokalnosti
- **Meta keywords**, **Open Graph** (og:locale sl_SI, og:image = posnetek analize), **Twitter card**
- **JSON-LD** `SoftwareApplication` s featureList (lokalnost + PII tipi) za bogate rezultate iskanja
- **`robots.txt` + `sitemap.xml`** — produkcijska domena `https://cirrusredact.com`
- Vsebinski poudarki za iskalnike: razdelek »Katere osebne podatke zazna?« (12 PII tipov),
  trust-strip »100 % lokalno — brez oblaka / deluje brez interneta« v heroju

Ključne besede (raziskava): anonimizacija PDF, odstranjevanje osebnih podatkov iz PDF, EMŠO,
davčna številka, IBAN, psevdonimizacija, redakcija PDF, GDPR orodje, lokalna obdelava / brez oblaka /
offline, PII removal, local PDF redaction. Konkurenca v SI (Dataofficer, NIO, anonym.legal) cilja
splošno »anonimizacijo« — naša razlika je **povsem lokalna obdelava + slovenski identifikatorji**.

## UI audit (axe-core, WCAG 2.2 AA + best-practice, Chromium desktop + mobile)

Rezultat po popravkih: **0 kršitev** (45 uspešnih pravil). Implementirano:
- hero kot landmark (`aria-labelledby="heroTitle"`)
- `role="group"` na vseh treh značkah z `aria-label`
- skip-link »Preskoči na vsebino« + `id="main-content"` na `<main>`
- `aria-describedby="formStatus"` na e-pošti in soglasju
- galerija v `<picture>`: **WebP (~158 KB skupaj) s PNG fallbackom** — prej ~2,2 MB PNG
  (PNG ostane za polno velikost in og:image, ker nekatera omrežja WebP ne podpirajo)
- opomba v kodi: strežnik mora sam validirati obrazec (JS validacija ni zanesljiva)

Kontrast ročno preverjen (axe čez gradient ne more): 10,35:1 / 6,38:1 / 17,74:1 / ~4,8:1 — vse nad AA.

## Objava na Cloudflare (Worker + Static Assets + D1 + R2)

Arhitektura: Worker `cirrus-redact` (koda `../worker.js`, konfiguracija `../wrangler.jsonc`) streže
static assets iz te mape, API pot `POST /api/subscribe` (shranjevanje prijav v D1) in prenosa
`GET /CirrusRedact.rar` (pretočno iz R2 — RAR je prevelik za Static Assets). Prejšnji
`GET /CirrusRedact-windows.zip` ostane na voljo za združljivost.

Koraki objave (iz korena projekta):

```bat
npx wrangler login                        REM enkratna prijava v brskalniku (Allow)
npx wrangler d1 create cirrus-redact-db   REM prepiši database_id v wrangler.jsonc
npx wrangler d1 execute cirrus-redact-db --command "CREATE TABLE IF NOT EXISTS signups (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL UNIQUE, consent_given INTEGER NOT NULL DEFAULT 1, confirmed INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL DEFAULT (datetime('now')))"
npx wrangler r2 bucket create cirrus-redact-downloads
npx wrangler r2 object put cirrus-redact-downloads/CirrusRedact.rar --file=<pot>\CirrusRedact.rar
npx wrangler deploy
```

Produkcijska domena je `https://cirrusredact.com`; canonical, `robots.txt` in `sitemap.xml` so nastavljeni
na to domeno. Pregled prijav: Cloudflare dashboard → D1 → `cirrus-redact-db` → tabela `signups`
(ali SQL poizvedba). RAR se nalaga ločeno v R2 bucket `cirrus-redact-downloads`.
SHA-256 objavljenega arhiva: `528e353e478baf5ac102974ea88ac9b59414edb30bc6f334616ce797a5325c75`.

Javni kontakt je `info@cirrusredact.com`; Cloudflare Email Routing ga preusmeri v potrjeni Gmail naslov
upravljavca. Politika zasebnosti je v `politika-zasebnosti.html`; domači naslov upravljavca namenoma
ni javno objavljen.

## Morebitne nadgradnje

1. **Double opt-in**: dodaj potrditveno e-pošto pred aktivacijo prijave.
2. **Odjava**: dodaj varen samooposlužni postopek odjave in brisanja naslova.
3. **Proti spamu**: ob večjem obsegu dodaj Turnstile ali drugo zaščito obrazca.

## Lokalni predogled

Dovolj je odpreti `index.html` v brskalniku (obrazec in prenos takrat ne delujeta —
to je pričakovano za statični osnutek).
