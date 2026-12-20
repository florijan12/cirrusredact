# Spletna stran Cirrus Redact (osnutek)

Statična pristajalna stran v enakem vizualnem slogu kot aplikacija. Namen: prenos edinega
(osebnega/lokalnega) builda + prijava na e-novice za preverjanje zanimanja.

## Vsebina

- `index.html` — celotna stran (hero, kako deluje, posnetki delovanja, prenos, obrazec za e-novice, FAQ, noga)
- `sky-bg.png` — ozadje v enakem slogu kot aplikacija
- `screenshots/` — 4 dejanski posnetki delujoče aplikacije (zajeti s Playwright ob resnični obdelavi
  testnih PDF-jev; vsi osebni podatki na posnetkih so izmišljeni)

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
