# Spletna stran Cirrus Redact (osnutek)

Statična pristajalna stran v enakem vizualnem slogu kot aplikacija. Namen: prenos edinega
(osebnega/lokalnega) builda + prijava na e-novice za preverjanje zanimanja.

## Vsebina

- `index.html` — celotna stran (hero, kako deluje, posnetki delovanja, prenos, obrazec za e-novice, FAQ, noga)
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
- **`robots.txt` + `sitemap.xml`** — pred objavo zamenjaj `[DOMENA]`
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

## Kaj je treba urediti pred objavo (TODO v kodi)

1. **Prenos**: v to mapo postavite `CirrusRedact-windows.zip` (stisnjena mapa
   `slo-pii-build/local-win/dist/CirrusRedact/`) — povezava v gumbu že kaže na to ime.
2. **Obrazec**: pot `/api/subscribe` je treba implementirati na strežniku
   (shranjevanje e-pošte + privolitve, double opt-in, odjava). Do takrat obrazec prikaže
   obvestilo, da še ni povezan. Glej `../WEBSITE_PROPOSAL.md` (pravne točke za zbiranje e-pošte).
3. **Politika zasebnosti**: pripravite `politika-zasebnosti.html` (osnova:
   `../PRIVACY_POLICY_TEMPLATE.md`) — obvezna, ker obrazec zbira e-pošto.
4. **Kontakt**: zamenjajte `[KONTAKTni-E-POŠTA]` v nogi.
5. **Gostovanje**: poljuben statični hosting (GitHub Pages, Cloudflare Pages …);
   stran potrebuje HTTPS.

## Lokalni predogled

Dovolj je odpreti `index.html` v brskalniku (obrazec in prenos takrat ne delujeta —
to je pričakovano za statični osnutek).
