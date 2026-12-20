# Tretje osebe in licence

Splošno obvestilo za pripravo aplikacije Cirrus Redact na distribucijo. To ni pravno mnenje.

Podroben inventory neposrednih odvisnosti: [DEPENDENCY_LICENSES.md](DEPENDENCY_LICENSES.md).

## Potrjene licence

- **PyMuPDF — AGPLv3 (izbrana licenca).** Uradna stran navaja, da lahko AGPLv3 pri mrežnem produktu zahteva, da uporabniki prejmejo ustrezno izvirno kodo pod AGPL. Za spremenjene različice veljajo AGPL obveznosti, v generiranih PDF-jih pa je treba ohraniti ustrezne avtorske in proizvajalčeve metapodatke. Pred distribucijo preverite vse obveznosti.  
  https://pymupdf.io/licensing  
  https://www.gnu.org/licenses/agpl-3.0.html
- **Modeli GLiNER2** — `martinkorelic/rudar-gliner2-sl-pii`, `martinkorelic/rudar-gliner2-sl-base` in `fastino/gliner2-multi-v1` so v uradnih model karticah navedeni pod **Apache-2.0**. Pri redistribuciji priložite kopijo licence in ohranite obstoječa avtorskopravna obvestila; če je prisoten NOTICE, upoštevajte tudi njegove zahteve.  
  https://huggingface.co/martinkorelic/rudar-gliner2-sl-pii  
  https://huggingface.co/martinkorelic/rudar-gliner2-sl-base  
  https://huggingface.co/fastino/gliner2-multi-v1  
  https://www.apache.org/licenses/LICENSE-2.0

## Ostale odvisnosti za inventarz licenc

Pred objavo preverite uradno licenco in obveznosti za distribucijo za vse naslednje pakete ter njihove posredne odvisnosti:

- `torch`
- `transformers`
- `sentencepiece`
- `protobuf`
- `gliner2`
- `peft`
- `presidio-analyzer`
- `presidio-anonymizer`
- `spacy`
- `pytesseract`
- `pillow`
- `fastapi`
- `uvicorn`
- `python-multipart`
- `tesseract-ocr`
- `tesseract-ocr-slv`

`Dockerfile` namesti dodatne pakete, ki niso navedeni v `requirements.txt`; inventarz licenc zato pripravite na podlagi dejanske namestitve in ne samo na podlagi datoteke `requirements.txt`.

## Priporočilo pred objavo

Pripravite seznam odvisnosti in licenc (SBOM), shranite kopije licenčnih besedil, kjer je to zahtevano, in preverite, ali je za vašo distribucijo potrebna komercialna licenca ali objava izvorne kode.
