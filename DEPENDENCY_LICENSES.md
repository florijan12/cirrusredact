# Neposredne odvisnosti in licence — Cirrus Redact

Splošni inventory za pripravo distribucije. To ni pravno mnenje in ni popoln SBOM.

## Neposredne Python odvisnosti

| Paket | Licenca / licenčni izraz | Vir |
|---|---|---|
| `torch` | Apache-2.0, BSD-2-Clause, BSD-3-Clause, BSL-1.0, ISC, MIT, Zlib in druge navedene komponente | https://pypi.org/project/torch/ |
| `gliner2` | Apache-2.0 | https://pypi.org/project/gliner2/ |
| `peft` | Apache-2.0 | https://pypi.org/project/peft/ |
| `transformers` | Apache 2.0 License | https://pypi.org/project/transformers/ |
| `sentencepiece` | Apache-2.0 | https://pypi.org/project/sentencepiece/ |
| `protobuf` | BSD-3-Clause | https://pypi.org/project/protobuf/ |
| `presidio-analyzer` | MIT | https://pypi.org/project/presidio-analyzer/ |
| `presidio-anonymizer` | MIT | https://pypi.org/project/presidio-anonymizer/ |
| `spacy` | MIT | https://pypi.org/project/spacy/ |
| `pymupdf` | AGPLv3 ali Artifex komercialna licenca; v tem projektu je izbrana AGPLv3 | https://pypi.org/project/pymupdf/ and https://pymupdf.io/licensing |
| `pytesseract` | Apache License 2.0 | https://pypi.org/project/pytesseract/ |
| `pillow` | MIT-CMU | https://pypi.org/project/pillow/ |
| `fastapi` | MIT | https://pypi.org/project/fastapi/ |
| `uvicorn` | BSD-3-Clause | https://pypi.org/project/uvicorn/ |
| `python-multipart` | Apache-2.0 | https://pypi.org/project/python-multipart/ |

## Modeli

| Model | Licenca | Vir |
|---|---|---|
| `martinkorelic/rudar-gliner2-sl-pii` | Apache-2.0 | https://huggingface.co/martinkorelic/rudar-gliner2-sl-pii |
| `martinkorelic/rudar-gliner2-sl-base` | Apache-2.0 | https://huggingface.co/martinkorelic/rudar-gliner2-sl-base |
| `fastino/gliner2-multi-v1` | Apache-2.0 | https://huggingface.co/fastino/gliner2-multi-v1 |

Apache-2.0: https://www.apache.org/licenses/LICENSE-2.0

## Sistemske odvisnosti

- `tesseract-ocr` — Apache-2.0 (https://github.com/tesseract-ocr/tesseract/blob/main/LICENSE)
- `tesseract-ocr-slv` — jezikovni podatkovni paket za slovenščino; licenco preverite v uradni dokumentaciji distribucije, ki jo uporabljate.

Licence in obveznosti sistemskih paketov preverite v uradni dokumentaciji distribucije, ki jo uporabljate.

## Posredne odvisnosti

Ta inventory vsebuje neposredne odvisnosti iz `Dockerfile` in `requirements.txt`. Posredne odvisnosti niso popolno popisane.

Pred distribucijo, tudi za osebno uporabo, pridobite popoln seznam iz dejanske namestitve, na primer z orodji `pipdeptree` ali `cyclonedx-py`, in dopolnite licence ter obvestila.

## PyMuPDF — izbrana licenca AGPLv3

Uradna stran PyMuPDF navaja, da lahko AGPLv3 pri mrežni distribuciji zahteva, da uporabniki prejmejo ustrezno izvirno kodo pod AGPL. Za spremenjene različice veljajo AGPL obveznosti, v generiranih PDF-jih pa je treba ohraniti ustrezne avtorske in proizvajalčeve metapodatke.

- PyMuPDF licensing: https://pymupdf.io/licensing
- AGPLv3 besedilo: https://www.gnu.org/licenses/agpl-3.0.html

Pred distribucijo preverite vse obveznosti in po potrebi pridobite pravno mnenje.
