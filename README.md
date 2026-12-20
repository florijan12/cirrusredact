# Cirrus Redact

Lokalna aplikacija za trajno anonimizacijo ali psevdonimizacijo osebnih podatkov (PII) v slovenskih PDF dokumentih in besedilu. Namenjena **osebni/lokalni uporabi** — ni namenjena komercialni uporabi, distribuciji ali prodaji.

## Struktura projekta

```
├── app.py                        # FastAPI backend (analiza + anonimizacija/psevdonimizacija)
├── static/
│   ├── index.html                # uporabniški vmesnik (PDF / Besedilo / O aplikaciji)
│   └── sky-bg.png
├── requirements.txt              # neposredne Python odvisnosti (osnovni seznam)
├── Dockerfile                    # razvojni kontejner (Tesseract, vsi paketi)
├── docker-compose.yml
├── DEPENDENCY_LICENSES.md        # inventory licenc neposrednih odvisnosti in modelov
├── THIRD_PARTY_NOTICES.md        # licence tretjih oseb (PyMuPDF AGPLv3, modeli Apache-2.0)
├── PRIVACY_POLICY_TEMPLATE.md    # predloga politike zasebnosti (izpolnite [PLACEHOLDER] polja)
├── LOCAL_WINDOWS_SETUP.md        # načrt lokalne Windows namestitve in zagon (preverjeno v E2E)
└── PERSONAL_LOCAL_SETUP.md       # najpreprostejša zakonita osebna/lokalna različica
```

## Zagon (lokalno, Windows)

```bat
set PYTHONIOENCODING=utf-8
set HF_HOME=<pot do lokalnega hf_cache z modelom>
set PATH=<pot do tesseract-bin>;%PATH%
venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Nato odprite http://127.0.0.1:8000/. Podrobnosti in E2E preverjanje: glejte `LOCAL_WINDOWS_SETUP.md`.

## Licence

- PyMuPDF: **AGPLv3** (izbrana licenca) — glejte `THIRD_PARTY_NOTICES.md`.
- Modeli GLiNER2 (`martinkorelic/rudar-gliner2-sl-pii`, `rudar-gliner2-sl-base`, `fastino/gliner2-multi-v1`): **Apache-2.0**.
- Popoln inventory: `DEPENDENCY_LICENSES.md`.

Vsebina teh dokumentov so splošne smernice, **ne pravno mnenje**. Pred distribucijo preverite vse licenčne obveznosti in se po potrebi posvetujte s pravnikom.
