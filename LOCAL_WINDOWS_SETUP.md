# Načrt lokalne Windows namestitve — Cirrus Redact

Splošni tehnični načrt za lokalno namestitev. To ni pravno mnenje.

## Cilj

Pripraviti lokalno Windows aplikacijo, v kateri se dokumenti obdelajo na uporabnikovi napravi in ne pošiljajo na zunanji strežnik aplikacije. Lokalni backend sme biti dostopen samo prek `127.0.0.1`/`localhost`.

## Priporočena arhitektura

```text
Windows UI
    → lokalni FastAPI backend na 127.0.0.1
        → lokalni GLiNER2/spaCy modeli
        → lokalni Tesseract OCR
        → lokalno shranjevanje začasnih datotek
```

Docker lahko uporabite za razvoj. Za končno lokalno namestitev pripravite samostojno Windows namestitev ali MSIX paket.

## Koraki

1. **Priprava okolja**
   - Izberite podprto Windows 10/11 okolje.
   - Določite način pakiranja Python backenda: samostojen executable, vgrajeno Python okolje ali drug preverjen pristop.
   - Preizkusite native odvisnosti, zlasti Torch, Transformers, PyMuPDF in Tesseract.

2. **Vključevanje modelov in OCR**
   - V namestitev vključite potrebne GLiNER2/spaCy modele in slovenski Tesseract jezikovni paket.
   - Za offline delovanje preprečite runtime prenos modelov.
   - Preverite, ali fallback spaCy model ustreza vašim potrebam.

3. **Paketiranje backenda**
   - Preizkusite PyInstaller/onedir ali drugo preverjeno rešitev za vaše native odvisnosti.
   - Ne predpostavljajte, da enostavno PyInstaller pakiranje deluje brez dodatnih hooks in testov.
   - Backend naj posluša samo na `127.0.0.1`.

4. **UI in statične datoteke**
   - Vključite `static/index.html`, slike in vse ostale potrebne datoteke.
   - Preverite PDF in besedilni potek, več PDF-jev, ZIP prenos in ročni pregled.

5. **Windows/MSIX paket**
   - Pripravite namestitveni paket, aplikacijsko identiteto, založnika in potrebna dovoljenja.
   - Podpišite paket z ustreznim certifikatom.
   - Preizkusite namestitev na čisti Windows napravi.

6. **Varnost**
   - Backend ne sme biti izpostavljen v omrežju.
   - Osebnih podatkov ne zapisujte v dnevnike ali analitiko.
   - GDPR ključe shranjujte ločeno in varno.
   - Če dodate spletno preverjanje naročnine, uporabite TLS.

7. **Zasebnost in licence**
   - Pripravite lokalno politiko zasebnosti in jo pred objavo v Store vnesite kot URL v Partner Center.
   - Uporabljajte PyMuPDF pod AGPLv3 in pred distribucijo preverite obveznosti ter priložite licenco.
   - Pripravite seznam odvisnosti in licenc ter Apache-2.0 obvestila za modele.

8. **Testiranje**
   - Preizkusite digitalne in skenirane PDF-je.
   - Preverite več PDF-jev, batch omejitve in ZIP izhod.
   - Preverite metapodatke, priponke, anotacije in skriti tekst v obdelanih dokumentih.
   - Preizkusite delovanje brez internetne povezave, če je to cilj.

## Pomembne opombe za trenutni projekt

- `Dockerfile` trenutno zažene Uvicorn z `--host 0.0.0.0`. Tega ukaza ne uporabite za končno popolnoma lokalno namestitev. Pri Docker razvoju omejite host port na `127.0.0.1`; za samostojno lokalno aplikacijo pa backend vežite neposredno na loopback.
- `requirements.txt` ne vsebuje vseh paketov, ki jih namesti `Dockerfile`. Inventarz licenc pripravite na podlagi dejanske namestitve.

## Zagon lokalno na Windows (preverjeno v E2E testu)

### Možnost A: pripravljen samostojni build (priporočeno)

Pripravljen je lokalni Windows build brez namestitve Pythona in brez interneta:

- Mapa: `slo-pii-build\local-win\dist\CirrusRedact\` (približno 2,2 GB; vsebuje `CirrusRedact.exe`, model, Tesseract in UI).
- Uporaba: zaženi `CirrusRedact.exe` → počakaj 1–3 minute (nalaganje modela) → UI se odpre v brskalniku na `http://127.0.0.1:8000/`.
- Za konec zapri konzolsko okno (Ctrl+C). Backend posluša samo na `127.0.0.1`.
- Celotno mapo lahko preneseš na drug Windows 10/11 (x64) računalnik.
- Preverjeno z E2E testom na tem računalniku: zagon exe, `GET /`, `POST /redact/text` in `POST /analyze/pdf/batch` s pravim modelom iz paketa.
- Orodja za ponovno pripravo builda: `windows-build/` v tem repozitoriju (launcher + PyInstaller spec + navodila).

### Možnost B: zagon iz vira (razvoj)

Pri lokalnem zagonu nastavite tri okoljske spremenljivke, sicer aplikacija ne deluje pravilno:

1. `PYTHONIOENCODING=utf-8` — privzeta konzola Windows (cp1252) sicer prekine izpis znakov iz dnevnika (npr. emoji), kar ustavi zagon.
2. `HF_HOME` — pot do lokalnega skladišča modelov Hugging Face (npr. mapa `stage\hf_cache` s prednaloženim modelom `martinkorelic/rudar-gliner2-sl-pii`); priporočeno tudi `HF_HUB_OFFLINE=1`, če želite delovanje brez omrežja.
3. `PATH` mora vsebovati mapo s `tesseract.exe` in `tessdata` (npr. `tesseract-bin`), sicer OCR (`pytesseract`) ne najde programa.

Primer zagona iz mape projekta:

```bat
set PYTHONIOENCODING=utf-8
set HF_HOME=C:\Users\User\Desktop\slo-pii-build\stage\hf_cache
set PATH=C:\Users\User\Desktop\slo-pii-build\tesseract-bin;%PATH%
venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

## Merila za uspešno lokalno namestitev

- Čista Windows namestitev deluje.
- Dokumenti ne zapuščajo naprave.
- Lokalni backend ni dostopen iz omrežja.
- PDF in besedilni potek delujeta.
- Ročni pregled in opozorila o ključih so vidna.
- Politika zasebnosti in licence so pripravljene za distribucijo.
