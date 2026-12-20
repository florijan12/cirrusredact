# Windows build (lokalno, brez namestitve strežnika)

Ta mapa vsebuje orodja za pripravo samostojnega lokalnega Windows builda aplikacije Cirrus Redact.
Build je **popolnoma lokalen**: model, Tesseract OCR in uporabniški vmesnik so v paketu, backend
posluša samo na `127.0.0.1`, ni licenciranja, analitike ali spletnih storitev.

## Vsebina

- `launcher_local.py` — zaganjalnik: nastavi okoljske spremenljivke (HF_HOME, offline način, PATH za
  Tesseract), zažene FastAPI backend na loopback naslovu in odpre UI v privzetem brskalniku.
- `build_local.spec` — PyInstaller spec (onedir) z vsemi odvisnostmi in viri.

## Priprava builda

V delovno mapo (ob `build_local.spec`) skopiraj:

```
app.py                  # iz korena projekta
static/                 # iz korena projekta
hf_cache/               # lokalni HF predpomnilnik z modelom martinkorelic/rudar-gliner2-sl-pii
tesseract-bin/          # tesseract.exe + tessdata (slv, eng)
```

Nato v okolju z nameščenimi odvisnostmi (glej `../LOCAL_WINDOWS_SETUP.md`):

```bat
python -m PyInstaller --noconfirm build_local.spec
```

Rezultat: `dist\CirrusRedact\` (mapa z `CirrusRedact.exe` in `_internal`; približno 2,2 GB).

## Uporaba

Dovolj je zagnati `CirrusRedact.exe`. Prvi zagon naloži model (1–3 minute), nato se v brskalniku
odpre http://127.0.0.1:8000/. Za konec zapri konzolsko okno (Ctrl+C).

Celotno mapo `dist\CirrusRedact\` lahko preneseš na drug Windows 10/11 računalnik (x64) in jo
zaženeš brez interneta in brez nameščanja Pythona.

Preverjeno z E2E testom: zagon exe, `GET /`, `POST /redact/text` (psevdonimizacija) in
`POST /analyze/pdf/batch` s pravim modelom iz paketa.
