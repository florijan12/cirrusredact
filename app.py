import io
import json
import os
import tempfile
import re
import zipfile
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import spacy

from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from presidio_analyzer import (
    AnalyzerEngine,
    EntityRecognizer,
    Pattern,
    PatternRecognizer,
    RecognizerResult,
)
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine
from gliner2 import GLiNER2

MODEL_ID = "martinkorelic/rudar-gliner2-sl-pii"

# Strict batch upload limits; override through the environment when needed.
MAX_BATCH_FILES = int(os.getenv("CIRRUS_MAX_BATCH_FILES", "5"))
MAX_PDF_FILE_BYTES = int(os.getenv("CIRRUS_MAX_PDF_FILE_BYTES", str(10 * 1024 * 1024)))
MAX_BATCH_TOTAL_BYTES = int(os.getenv("CIRRUS_MAX_BATCH_TOTAL_BYTES", str(50 * 1024 * 1024)))


# --- 1. Custom Slovenian Rule Recognizers ---
class SlovenianEmsoRecognizer(PatternRecognizer):
    def __init__(self):
        patterns = [
            Pattern(
                name="si_emso",
                regex=r"\b(0[1-9]|[12]\d|3[01])(0[1-9]|1[0-2])\d{3}50\d{4}\b",
                score=0.95,
            )
        ]
        super().__init__(
            supported_entity="SSN",
            patterns=patterns,
            context=["emšo", "emso", "enotna matična"],
            supported_language="sl",
        )


class SlovenianTaxIdRecognizer(PatternRecognizer):
    def __init__(self):
        patterns = [
            Pattern(name="si_davcna_prefix", regex=r"\bSI\s?\d{8}\b", score=0.90),
            Pattern(name="si_davcna_8digits", regex=r"\b\d{8}\b", score=0.65),
        ]
        super().__init__(
            supported_entity="TAX_ID",
            patterns=patterns,
            context=["davčna", "davcna", "dš", "tax", "identifikacijska"],
            supported_language="sl",
        )


class SlovenianIbanRecognizer(PatternRecognizer):
    def __init__(self):
        patterns = [
            Pattern(
                name="si_iban",
                regex=r"\bSI56(?:\s?\d{4}){3}\s?\d{3}\b",
                score=0.95,
            )
        ]
        super().__init__(
            supported_entity="IBAN_CODE",
            patterns=patterns,
            context=["trr", "iban", "račun", "racun", "nakazilo"],
            supported_language="sl",
        )


class SlovenianLicensePlateRecognizer(PatternRecognizer):
    def __init__(self):
        patterns = [
            Pattern(
                name="si_plate",
                regex=r"\b(LJ|MB|CE|KR|KP|GO|NM|MS|SG|KK|PO)\s?[A-Z0-9]{2}-[A-Z0-9]{3}\b",
                score=0.90,
            )
        ]
        super().__init__(
            supported_entity="LICENSE_PLATE",
            patterns=patterns,
            context=["registrska", "tablica", "vozilo", "avto"],
            supported_language="sl",
        )


class SlovenianPhoneRecognizer(PatternRecognizer):
    def __init__(self):
        patterns = [
            Pattern(
                name="si_phone_intl",
                regex=r"(?:\+386|00386)[\s\-./]?(?:\(0\))?[\s\-./]?\d{1,2}[\s\-./]?\d{3}[\s\-./]?\d{2,3}\b",
                score=0.92,
            ),
            Pattern(
                name="si_phone_local",
                regex=r"\b0[1-7]\d?[\s\-./]?\d{3}[\s\-./]?\d{2,3}\b",
                score=0.85,
            ),
        ]
        super().__init__(
            supported_entity="PHONE_NUMBER",
            patterns=patterns,
            context=["tel", "telefon", "gsm", "mob", "kontakt"],
            supported_language="sl",
        )


class SlovenianStreetAddressRecognizer(PatternRecognizer):
    def __init__(self):
        patterns = [
            Pattern(
                name="si_street_address",
                regex=r"\b[A-ZČŠŽ][a-zčšžA-ZČŠŽ\-]+(?:\s+[a-zčšžA-ZČŠŽ\-]+){0,3}\s+(?:ulica|cesta|trg|pot|nabrežje|avenija|drevored|naselje)\s+\d+[a-zA-Z]?(?:/\d+)?\b",
                score=0.88,
            )
        ]
        super().__init__(
            supported_entity="LOCATION_ADDRESS",
            patterns=patterns,
            context=["naslov", "ulica", "cesta", "stanujoč", "prebivališče"],
            supported_language="sl",
        )


# --- 2. Fine-Tuned GLiNER2 Recognizer ---
class RudarGliner2Recognizer(EntityRecognizer):
    LABELS = [
        "NAME_GIVEN",
        "NAME_FAMILY",
        "SSN",
        "DATE_OF_BIRTH",
        "PHONE_NUMBER",
        "EMAIL_ADDRESS",
        "LOCATION_ADDRESS",
        "LOCATION_CITY",
        "LOCATION_ZIP",
        "ORGANIZATION",
    ]

    def __init__(self, model_id: str = MODEL_ID):
        super().__init__(
            supported_entities=self.LABELS,
            supported_language="sl",
            name="RudarGliner2Recognizer",
        )
        self.model = GLiNER2.from_pretrained(model_id)

    def load(self) -> None:
        pass

    def analyze(self, text: str, entities: list[str], nlp_artifacts=None):
        results = []
        if not text.strip():
            return results

        target_labels = [e for e in entities if e in self.LABELS] or self.LABELS
        predictions = self.model.extract_entities(text, target_labels)

        entities_dict = predictions.get("entities", predictions) if isinstance(predictions, dict) else {}
        if isinstance(entities_dict, dict):
            for label, items in entities_dict.items():
                if label not in target_labels:
                    continue
                for item in items:
                    if isinstance(item, dict):
                        span_text = item.get("text", "")
                        score = float(item.get("score", 0.85))
                        start = item.get("start")
                        end = item.get("end")
                    else:
                        span_text = str(item)
                        score = 0.85
                        start = None
                        end = None

                    if not span_text:
                        continue

                    if start is not None and end is not None:
                        results.append(
                            RecognizerResult(
                                entity_type=label,
                                start=start,
                                end=end,
                                score=score,
                            )
                        )
                    else:
                        for match in re.finditer(r"\b" + re.escape(span_text) + r"\b", text):
                            results.append(
                                RecognizerResult(
                                    entity_type=label,
                                    start=match.start(),
                                    end=match.end(),
                                    score=score,
                                )
                            )
        return results


# --- 3. Initialize Presidio Analyzer & Anonymizer ---
def build_engine():
    try:
        spacy.load("sl_core_news_sm")
        model_name = "sl_core_news_sm"
    except OSError:
        # Fallback: build a blank Slovene pipeline from a writable, platform-correct
        # temp location. A hardcoded POSIX "/tmp" does not exist on a clean Windows
        # install, so use the OS temp dir and create parents (works on Win+POSIX).
        nlp = spacy.blank("sl")
        blank_dir = os.path.join(tempfile.gettempdir(), "cirrusredact_sl_blank")
        os.makedirs(blank_dir, exist_ok=True)
        nlp.to_disk(blank_dir)
        model_name = blank_dir

    configuration = {
        "nlp_engine_name": "spacy",
        "models": [{"lang_code": "sl", "model_name": model_name}],
        "ner_model_configuration": {
            "model_to_presidio_entity_mapping": {"PER": "PERSON"},
            "labels_to_ignore": ["O"],
        },
    }
    provider = NlpEngineProvider(nlp_configuration=configuration)
    nlp_engine = provider.create_engine()

    analyzer = AnalyzerEngine(nlp_engine=nlp_engine, supported_languages=["sl"])
    analyzer.registry.add_recognizer(RudarGliner2Recognizer(MODEL_ID))
    analyzer.registry.add_recognizer(SlovenianEmsoRecognizer())
    analyzer.registry.add_recognizer(SlovenianTaxIdRecognizer())
    analyzer.registry.add_recognizer(SlovenianIbanRecognizer())
    analyzer.registry.add_recognizer(SlovenianLicensePlateRecognizer())
    analyzer.registry.add_recognizer(SlovenianPhoneRecognizer())
    analyzer.registry.add_recognizer(SlovenianStreetAddressRecognizer())

    anonymizer = AnonymizerEngine()
    return analyzer, anonymizer


# tldextract (used by Presidio's EmailRecognizer.validate_result to verify TLDs of
# email domains) caches the public-suffix list into its package dir
# (Lib/site-packages/tldextract/.suffix_cache) by default. Inside the read-only MSIX
# sandbox that write fails with PermissionError -> HTTP 500 on any email-bearing input.
# Point the cache to a writable per-user temp dir so email detection works offline too.
try:
    import tldextract as _tld
    import tldextract.tldextract as _tld_sub
    _cache = os.path.join(tempfile.gettempdir(), "cirrusredact_tld_cache")
    os.makedirs(_cache, exist_ok=True)
    # IMPORTANT: tldextract.extract() reads the module-global TLD_EXTRACTOR from the
    # *submodule* tldextract.tldextract — NOT from the package namespace. Reassigning
    # tldextract.TLD_EXTRACTOR (as an earlier attempt did) creates a dead attribute and
    # leaves the real extractor still caching into the read-only package dir. Reassign
    # the submodule global instead so email detection works inside the read-only MSIX.
    _extractor = _tld_sub.TLDExtract(
        cache_dir=_cache,
        fallback_to_snapshot=True,
        suffix_list_urls=None,
    )
    _tld_sub.TLD_EXTRACTOR = _extractor
    _tld.TLD_EXTRACTOR = _extractor
except Exception:
    pass  # tldextract not present -> email recognizer just won't verify TLDs

analyzer, anonymizer = build_engine()

# --- 4. Pseudonymization & Stemming Helpers ---
ENTITY_LABELS_SL = {
    "PERSON": "OSEBA",
    "NAME_GIVEN": "OSEBA",
    "NAME_FAMILY": "OSEBA",
    "SSN": "EMSO",
    "TAX_ID": "DAVCNA",
    "IBAN_CODE": "TRR",
    "PHONE_NUMBER": "TELEFON",
    "EMAIL_ADDRESS": "E_POSTA",
    "LOCATION_ADDRESS": "NASLOV",
    "LOCATION_CITY": "KRAJ",
    "LOCATION_ZIP": "POSTA",
    "DATE_OF_BIRTH": "DATUM_ROJSTVA",
    "LICENSE_PLATE": "REGISTRSKA",
    "ORGANIZATION": "ORGANIZACIJA",
    "ROČNO": "PODATEK",
}

FORM_LABEL_STOPWORDS = {
    "naslov", "ime", "priimek", "stranka", "vlagatelj", "emšo", "trr",
    "telefon", "telefonska", "številka", "datum", "rojstva", "kraj",
    "podpis", "pripravil", "pregledala", "odobril", "vozilo", "priloga",
    "priloga a", "priloga b", "priloga c", "priloga d", "seznam",
    "seznam udeležencev", "evidenčni list", "brez oznak polj", "podpisi",
    "roj", "oi", "dš", "tel", "e-pošta", "ulica", "cesta", "trg",
}

STREET_KEYWORDS_RE = re.compile(
    r"\b(?:ulica|ulici|cesta|cesti|trg|trgu|pot|poti|nabrežje|avenija|drevored|naselje)\b",
    re.IGNORECASE,
)


def sanitize_entity_type(snip: str, etype: str) -> str:
    """Popravi napačno razvrstitev pri kratkih vrsticah (npr. 'Urška Kovač' brez številk ne more biti LOCATION_ADDRESS)."""
    if etype == "LOCATION_ADDRESS":
        if not re.search(r"\d", snip) and not STREET_KEYWORDS_RE.search(snip):
            return "PERSON"
    if etype in ("NAME_GIVEN", "NAME_FAMILY"):
        return "PERSON"
    return etype


def is_stopword_heading(snip: str) -> bool:
    low = re.sub(r"\s+", " ", snip.strip().lower())
    if low in FORM_LABEL_STOPWORDS:
        return True
    if low.startswith("priloga ") or low.startswith("seznam "):
        return True
    if snip.isupper() and len(snip.split()) >= 2 and not re.search(r"\d", snip):
        return True
    return False


def slovenian_stem_key(text: str, entity_type: str) -> str:
    cleaned = re.sub(r"\s+", " ", text.strip().lower())
    norm_type = "PERSON" if entity_type in ("PERSON", "NAME_GIVEN", "NAME_FAMILY") else entity_type
    if norm_type in ("PERSON", "LOCATION_CITY"):
        parts = re.split(r"[\s\-]+", cleaned)
        stems = [p[:5] if len(p) > 5 else (p[:4] if len(p) > 4 else p) for p in parts if p]
        return f"{norm_type}:{'_'.join(stems)}"
    return f"{norm_type}:{cleaned}"


def build_pseudonym_mapping(items: list[dict]) -> dict[str, dict]:
    stem_to_alias: dict[str, str] = {}
    counters: dict[str, int] = {}
    text_mapping: dict[str, dict] = {}

    for item in items:
        raw_text = item["text"].strip()
        etype = sanitize_entity_type(raw_text, item.get("entity_type", "PODATEK"))
        s_key = slovenian_stem_key(raw_text, etype)
        if s_key not in stem_to_alias:
            prefix = ENTITY_LABELS_SL.get(etype, "PODATEK")
            counters[prefix] = counters.get(prefix, 0) + 1
            stem_to_alias[s_key] = f"[{prefix}_{counters[prefix]}]"

        text_mapping[raw_text] = {
            "alias": stem_to_alias[s_key],
            "entity_type": etype,
        }
    return text_mapping


def pseudonymize_plain_text(text: str, results: list[RecognizerResult]) -> tuple[str, dict]:
    sorted_by_span = sorted(results, key=lambda r: (r.start, -(r.end - r.start), -r.score))
    non_overlapping: list[RecognizerResult] = []
    for r in sorted_by_span:
        if any(r.start < prev.end and r.end > prev.start for prev in non_overlapping):
            continue
        non_overlapping.append(r)

    ordered_items = [
        {
            "text": text[r.start:r.end],
            "entity_type": sanitize_entity_type(text[r.start:r.end], r.entity_type),
        }
        for r in non_overlapping
    ]
    mapping = build_pseudonym_mapping(ordered_items)

    output = text
    for r in sorted(non_overlapping, key=lambda x: x.start, reverse=True):
        raw_val = text[r.start:r.end]
        alias = mapping[raw_val]["alias"]
        output = output[:r.start] + alias + output[r.end:]

    return output, {k: v["alias"] for k, v in mapping.items()}


# --- 5. FastAPI Application & Static UI ---
app = FastAPI(title="Cirrus Redact — Slovenian Hybrid PII Redactor")

os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", include_in_schema=False)
async def serve_ui():
    return FileResponse("static/index.html")


class TextRedactRequest(BaseModel):
    text: str
    score_threshold: float = 0.60
    mode: str = "redact"


@app.post("/redact/text")
async def redact_text(req: TextRedactRequest):
    results = analyzer.analyze(
        text=req.text,
        language="sl",
        score_threshold=req.score_threshold,
    )
    if req.mode == "pseudonymize":
        pseudo_text, mapping = pseudonymize_plain_text(req.text, results)
        return {
            "redacted_text": pseudo_text,
            "mapping": mapping,
            "entities": [r.to_dict() for r in results],
        }

    anonymized = anonymizer.anonymize(text=req.text, analyzer_results=results)
    return {
        "redacted_text": anonymized.text,
        "mapping": {},
        "entities": [r.to_dict() for r in results],
    }


def collect_detected_items(text: str, results: list[RecognizerResult]) -> dict[str, dict]:
    items = {}
    for r in results:
        snip = text[r.start:r.end].strip()
        if len(snip) < 2 or is_stopword_heading(snip):
            continue
        clean_type = sanitize_entity_type(snip, r.entity_type)
        if snip not in items or r.score > items[snip]["score"]:
            items[snip] = {
                "text": snip,
                "entity_type": clean_type,
                "score": round(float(r.score), 2),
            }

        if clean_type == "PERSON":
            prefix = text[max(0, r.start - 40):r.start]
            m = re.search(r"([A-ZČŠŽ][a-zčšž]+(?:-[A-ZČŠŽ][a-zčšž]+)?)\s+$", prefix)
            if m:
                first_name = m.group(1)
                if not is_stopword_heading(first_name) and len(first_name) >= 2:
                    full_name = f"{first_name} {snip}"
                    if full_name not in items:
                        items[full_name] = {
                            "text": full_name,
                            "entity_type": "PERSON",
                            "score": round(float(r.score), 2),
                        }
    return items


def analyze_text_with_line_fallback(text: str, score_threshold: float) -> dict[str, dict]:
    found: dict[str, dict] = {}
    normalized_text = re.sub(r"\s*\n+\s*", ", ", text)

    candidates = [text, normalized_text]
    for raw_line in text.splitlines():
        clean_line = re.sub(r"^\s*\d+[\.\)]\s*", "", raw_line).strip()
        if len(clean_line) >= 4 and not is_stopword_heading(clean_line):
            candidates.append(clean_line)

    for candidate in candidates:
        results = analyzer.analyze(
            text=candidate,
            language="sl",
            score_threshold=score_threshold,
        )
        for k, v in collect_detected_items(candidate, results).items():
            if k not in found:
                found[k] = v
            elif v["score"] > found[k]["score"]:
                found[k]["score"] = v["score"]

    return found


def validate_batch_files(files: list[UploadFile]) -> None:
    if not files:
        raise HTTPException(status_code=400, detail="Izberite vsaj eno PDF datoteko.")
    if len(files) > MAX_BATCH_FILES:
        raise HTTPException(
            status_code=413,
            detail=f"Na voljo je največ {MAX_BATCH_FILES} PDF datotek na zahtevo.",
        )
    if any(not file.filename.lower().endswith(".pdf") for file in files):
        raise HTTPException(status_code=400, detail="Podprte so samo datoteke PDF.")


async def read_batch_pdf(file: UploadFile, total_bytes: int) -> tuple[bytes, int]:
    pdf_bytes = await file.read(MAX_PDF_FILE_BYTES + 1)
    if len(pdf_bytes) > MAX_PDF_FILE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Datoteka {file.filename} presega dovoljeno velikost {MAX_PDF_FILE_BYTES // (1024 * 1024)} MB.",
        )

    new_total = total_bytes + len(pdf_bytes)
    if new_total > MAX_BATCH_TOTAL_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Skupna velikost datotek presega dovoljenih {MAX_BATCH_TOTAL_BYTES // (1024 * 1024)} MB.",
        )
    return pdf_bytes, new_total


def analyze_pdf_bytes(pdf_bytes: bytes, filename: str, score_threshold: float) -> dict:
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        detected_map: dict[str, dict] = {}
        is_scanned = False

        for page in doc:
            p_text = page.get_text("text")
            if p_text.strip():
                for k, v in analyze_text_with_line_fallback(p_text, score_threshold).items():
                    if k not in detected_map:
                        detected_map[k] = v
                    elif v["score"] > detected_map[k]["score"]:
                        detected_map[k]["score"] = v["score"]
            else:
                is_scanned = True
                pix = page.get_pixmap(dpi=250)
                img = Image.open(io.BytesIO(pix.tobytes("png")))
                ocr_text = pytesseract.image_to_string(img, lang="slv")
                for k, v in analyze_text_with_line_fallback(ocr_text, score_threshold).items():
                    if k not in detected_map:
                        detected_map[k] = v
                    elif v["score"] > detected_map[k]["score"]:
                        detected_map[k]["score"] = v["score"]

        page_count = len(doc)
    finally:
        doc.close()

    all_keys = list(detected_map.keys())
    filtered_items = []
    for k in all_keys:
        is_sub = any(k != other and k in other and len(other) > len(k) for other in all_keys)
        if not is_sub:
            filtered_items.append(detected_map[k])

    filtered_items.sort(key=lambda x: (-x["score"], x["text"]))
    mapping = build_pseudonym_mapping(filtered_items)
    for item in filtered_items:
        item["alias"] = mapping[item["text"]]["alias"]

    return {
        "filename": filename,
        "pages": page_count,
        "is_scanned": is_scanned,
        "items": filtered_items,
    }


@app.post("/analyze/pdf")
async def analyze_pdf(file: UploadFile = File(...), score_threshold: float = 0.60):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Podprte so samo datoteke PDF.")

    pdf_bytes = await file.read()
    return analyze_pdf_bytes(pdf_bytes, file.filename, score_threshold)


@app.post("/analyze/pdf/batch")
async def analyze_pdf_batch(
    files: list[UploadFile] = File(...),
    score_threshold: float = 0.60,
):
    validate_batch_files(files)

    results = []
    total_bytes = 0
    for file in files:
        pdf_bytes, total_bytes = await read_batch_pdf(file, total_bytes)
        try:
            results.append(analyze_pdf_bytes(pdf_bytes, file.filename, score_threshold))
        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail=f"Ni mogoče obdelati PDF datoteke: {file.filename}",
            ) from exc

    return {"results": results}


def rects_overlap(r1: fitz.Rect, r2: fitz.Rect) -> bool:
    inter = r1 & r2
    if inter.is_empty:
        return False
    min_area = min(r1.get_area(), r2.get_area())
    return min_area > 0 and (inter.get_area() / min_area) > 0.25


def apply_redactions_to_pdf(pdf_bytes: bytes, items: list[dict], mode: str = "redact", clean_metadata: bool = False) -> io.BytesIO:
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    clean_items = [i for i in items if i.get("text") and len(i["text"].strip()) >= 2]
    # Najdaljše nize obdelamo najprej, da se podnizi nikoli ne prekrivajo čez njih
    clean_items.sort(key=lambda x: -len(x["text"].strip()))
    mapping = build_pseudonym_mapping(clean_items)

    for page in doc:
        page_text = page.get_text("text")
        if not page_text.strip():
            pix = page.get_pixmap(dpi=250)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            ocr_data = pytesseract.image_to_data(
                img, lang="slv", output_type=pytesseract.Output.DICT
            )
            sensitive_tokens = set()
            for it in clean_items:
                for tok in it["text"].split():
                    if len(tok) >= 2:
                        sensitive_tokens.add(tok.strip(",.;:()[]"))

            scale_x = page.rect.width / pix.width
            scale_y = page.rect.height / pix.height

            for i, word in enumerate(ocr_data["text"]):
                cleaned_word = word.strip(",.;:()[]")
                if cleaned_word and cleaned_word in sensitive_tokens:
                    x0 = ocr_data["left"][i] * scale_x
                    y0 = ocr_data["top"][i] * scale_y
                    x1 = (ocr_data["left"][i] + ocr_data["width"][i]) * scale_x
                    y1 = (ocr_data["top"][i] + ocr_data["height"][i]) * scale_y
                    page.add_redact_annot(fitz.Rect(x0, y0, x1, y1), fill=(0, 0, 0))
            page.apply_redactions()
            continue

        used_rects: list[fitz.Rect] = []
        for it in clean_items:
            snippet = it["text"].strip()
            alias = mapping[snippet]["alias"]
            for rect in page.search_for(snippet):
                if any(rects_overlap(rect, u) for u in used_rects):
                    continue
                used_rects.append(rect)

                if mode == "pseudonymize":
                    fsize = max(6.5, min(9.5, rect.height * 0.68))
                    page.add_redact_annot(
                        rect,
                        text=alias,
                        fontname="helv",
                        fontsize=fsize,
                        align=fitz.TEXT_ALIGN_LEFT,
                        fill=(0.95, 0.97, 1.0),
                        text_color=(0.07, 0.22, 0.45),
                    )
                else:
                    page.add_redact_annot(rect, fill=(0, 0, 0))
        page.apply_redactions()

    if clean_metadata:
        # Izbriši dokumentne metapodatke (Info slovar: avtor, naslov, datumi …)
        # in XMP metapodatke, da v izhodnem PDF-ju ne ostanejo sledi o izvoru.
        empty_meta = {k: "" for k in (
            "title", "author", "subject", "keywords", "creator",
            "producer", "creationDate", "modDate", "trapped",
        )}
        doc.set_metadata(empty_meta)
        try:
            doc.del_xml_metadata()
        except Exception:
            pass  # dokument nima XMP metapodatkov

    out_stream = io.BytesIO()
    doc.save(out_stream, garbage=4, deflate=True)
    doc.close()
    out_stream.seek(0)
    return out_stream


@app.post("/redact/pdf/custom")
async def redact_pdf_custom(
    file: UploadFile = File(...),
    items_json: str = Form(...),
    mode: str = Form("redact"),
    clean_metadata: bool = Form(False),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Podprte so samo datoteke PDF.")
    try:
        items = json.loads(items_json)
        if not isinstance(items, list):
            raise ValueError()
    except Exception:
        raise HTTPException(status_code=400, detail="Neveljaven seznam entitet.")

    pdf_bytes = await file.read()
    if mode not in {"redact", "pseudonymize"}:
        raise HTTPException(status_code=400, detail="Neveljaven način obdelave.")
    out_stream = apply_redactions_to_pdf(pdf_bytes, items, mode=mode, clean_metadata=clean_metadata)
    suffix = "_psevdonimizirano.pdf" if mode == "pseudonymize" else "_anonimizirano.pdf"
    out_filename = safe_content_disposition(file.filename.rsplit(".", 1)[0] + suffix)
    return StreamingResponse(
        out_stream,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{out_filename}"'},
    )


def safe_content_disposition(filename: str) -> str:
    """Build a header-safe Content-Disposition value (strip path, quotes, CR/LF)."""
    name = (filename or "document.pdf").replace("\\", "/").split("/")[-1]
    name = name.replace('"', "").replace("\r", "").replace("\n", "").strip()
    return name or "document.pdf"


def safe_batch_filename(filename: str) -> str:
    return filename.replace("\\", "/").split("/")[-1] or "document.pdf"


def unique_batch_name(filename: str, used_names: set[str]) -> str:
    if filename not in used_names:
        used_names.add(filename)
        return filename

    base, extension = os.path.splitext(filename)
    counter = 2
    while True:
        candidate = f"{base}_{counter}{extension}"
        if candidate not in used_names:
            used_names.add(candidate)
            return candidate
        counter += 1


def build_pseudonym_key(items: list[dict]) -> dict:
    clean_items = [i for i in items if i.get("text") and len(i["text"].strip()) >= 2]
    clean_items.sort(key=lambda x: -len(x["text"].strip()))
    mapping = build_pseudonym_mapping(clean_items)
    return {mapping[item["text"]]["alias"]: item["text"] for item in clean_items}


# --- Pseudonymization restore (de-pseudonymize with the GDPR key) ---

def restore_pseudonymized_text(text: str, key: dict) -> tuple[str, int]:
    """Replace alias markers (e.g. [OSEBA_1]) with the originals from the GDPR key.

    Reverses build_pseudonym_key: key is {alias: original}. Longest/earliest aliases
    are replaced first so [OSEBA_1] inside a longer token handling stays correct.
    Returns (restored_text, count_of_replaced_aliases).
    """
    if not key:
        return text, 0
    # Sort aliases so longer ones are replaced first (avoids partial overlaps).
    aliases = sorted(key.keys(), key=lambda a: -len(a))
    result = text
    count = 0
    for alias in aliases:
        original = key[alias]
        if not original or not alias:
            continue
        n = result.count(alias)
        if n:
            result = result.replace(alias, original)
            count += n
    return result, count


def restore_pseudonymized_pdf(pdf_bytes: bytes, key: dict) -> io.BytesIO:
    """Find each alias marker in the PDF and overwrite it with the original value."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    # Process longest aliases first so short markers don't clobber longer ones.
    for alias in sorted(key.keys(), key=lambda a: -len(a), reverse=False):
        original = key[alias]
        if not alias or not original:
            continue
        for page in doc:
            used: list[fitz.Rect] = []
            for rect in page.search_for(alias):
                if any(rects_overlap(rect, u) for u in used):
                    continue
                used.append(rect)
                fsize = max(6.5, min(9.5, rect.height * 0.72))
                page.add_redact_annot(
                    rect,
                    text=original,
                    fontname="helv",
                    fontsize=fsize,
                    align=fitz.TEXT_ALIGN_LEFT,
                    fill=(1, 1, 1),       # restore over the previous highlighted box
                    text_color=(0.1, 0.1, 0.1),
                )
            page.apply_redactions()
    out_stream = io.BytesIO()
    doc.save(out_stream, garbage=4, deflate=True)
    doc.close()
    out_stream.seek(0)
    return out_stream


class RestoreTextRequest(BaseModel):
    text: str
    key: dict


@app.post("/restore/text")
async def restore_text(req: RestoreTextRequest):
    """De-pseudonymize text using a GDPR key: {alias: original}."""
    restored, count = restore_pseudonymized_text(req.text, req.key or {})
    return {"restored_text": restored, "replaced": count}


@app.post("/restore/pdf")
async def restore_pdf(
    file: UploadFile = File(...),
    key_json: str = Form(...),
):
    """De-pseudonymize a PDF using a GDPR key file."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Podprte so samo datoteke PDF.")
    try:
        key = json.loads(key_json)
        if not isinstance(key, dict):
            raise ValueError()
    except Exception:
        raise HTTPException(status_code=400, detail="Neveljaven GDPR ključ (pričakujemo JSON objekt).")
    pdf_bytes = await file.read()
    out_stream = restore_pseudonymized_pdf(pdf_bytes, key)
    out_filename = safe_content_disposition(file.filename.rsplit(".", 1)[0] + "_obnovljeno.pdf")
    return StreamingResponse(
        out_stream,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{out_filename}"'},
    )


@app.post("/redact/pdf/custom/batch")
async def redact_pdf_custom_batch(
    files: list[UploadFile] = File(...),
    items_json: str = Form(...),
    mode: str = Form("redact"),
    clean_metadata: bool = Form(False),
):
    validate_batch_files(files)
    if mode not in {"redact", "pseudonymize"}:
        raise HTTPException(status_code=400, detail="Neveljaven način obdelave.")

    try:
        batch_items = json.loads(items_json)
        if not isinstance(batch_items, list) or len(batch_items) != len(files):
            raise ValueError()
        if any(not isinstance(items, list) for items in batch_items):
            raise ValueError()
    except Exception:
        raise HTTPException(status_code=400, detail="Neveljavne entitete za več datotek.")

    zip_buffer = io.BytesIO()
    used_names: set[str] = set()
    total_bytes = 0
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for file, items in zip(files, batch_items):
            pdf_bytes, total_bytes = await read_batch_pdf(file, total_bytes)
            try:
                out_stream = apply_redactions_to_pdf(pdf_bytes, items, mode=mode, clean_metadata=clean_metadata)
            except Exception as exc:
                raise HTTPException(
                    status_code=400,
                    detail=f"Ni mogoče obdelati PDF datoteke: {file.filename}",
                ) from exc

            suffix = "_psevdonimizirano.pdf" if mode == "pseudonymize" else "_anonimizirano.pdf"
            base_name = safe_batch_filename(file.filename).rsplit(".", 1)[0]
            out_filename = unique_batch_name(base_name + suffix, used_names)
            archive.writestr(out_filename, out_stream.getvalue())

            if mode == "pseudonymize":
                key_obj = build_pseudonym_key(items)
                # Keep recovery keys in a separate sub-folder so they are easy to
                # store apart from the pseudonymized documents (do not distribute
                # together with the PDFs).
                key_filename = unique_batch_name("kljuci/" + base_name + "_kljuc.json", used_names)
                archive.writestr(
                    key_filename,
                    json.dumps(key_obj, ensure_ascii=False, indent=2).encode("utf-8"),
                )

        if mode == "pseudonymize":
            archive.writestr(
                "kljuci/PREBERI-PRED-UPORABO.txt",
                (
                    "Ključi za obnovitev niso šifrirani in vsebujejo izvirne osebne podatke.\n"
                    "Hranite jih ločeno od psevdonimiziranih dokumentov in jih ne "
                    "posredujte nepooblaščenim osebam.\n"
                ).encode("utf-8"),
            )

    zip_buffer.seek(0)
    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": 'attachment; filename="redacted_pdfs.zip"'},
    )
