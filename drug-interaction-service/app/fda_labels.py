"""Look for a drug pair in the official FDA drug labels (open.fda.gov, public domain)."""
import re
from functools import lru_cache

import requests

URL = "https://api.fda.gov/drug/label.json"
FIELDS = ("boxed_warning", "contraindications", "drug_interactions", "do_not_use", "ask_doctor_or_pharmacist", "ask_doctor", "warnings")
# FDA labels use the US name
US_NAMES = {"paracetamol": "acetaminophen", "salbutamol": "albuterol", "rifampicin": "rifampin", "glibenclamide": "glyburide",
            "ciclosporin": "cyclosporine", "adrenaline": "epinephrine", "frusemide": "furosemide", "aciclovir": "acyclovir"}


class LabelsUnavailable(Exception):
    pass


def us_name(drug: str) -> str:
    name = re.sub(r"[^a-z0-9 \-]", "", drug.lower()).strip()
    return US_NAMES.get(name, name)


@lru_cache(maxsize=500)
def label_text(name: str) -> str | None:
    """Interaction-related text of a drug's labels. None when the FDA has no label for that name."""
    if not name:
        return None
    try:
        res = requests.get(URL, timeout=8, params={"search": f'openfda.generic_name:"{name}" OR openfda.brand_name:"{name}"', "limit": 25})
    except requests.RequestException as e:
        raise LabelsUnavailable from e
    if res.status_code == 404:
        return None
    if res.status_code != 200:
        raise LabelsUnavailable
    results = res.json()["results"]
    single = [r for r in results if not re.search(r",| and ", " ".join(r["openfda"].get("generic_name", [])), re.I)]  # skip combination products
    found = [" ".join(label[f]) for label in single or results for f in FIELDS if f in label]
    return " ".join(dict.fromkeys(found))


def quote(text: str, name: str) -> str | None:
    hit = re.search(rf"\b{re.escape(name)}\b", text, re.I)
    if not hit:
        return None
    start = max(text.rfind(". ", 0, hit.start()) + 2, hit.start() - 160) if ". " in text[:hit.start()] else max(0, hit.start() - 160)
    if start and text[start - 1] != " ":
        start = text.find(" ", start) + 1  # do not begin or end inside a word
    end = text.find(". ", hit.end())
    end = min(end + 1 if end != -1 else len(text), hit.end() + 180)
    if end < len(text) and text[end] != " ":
        end = text.rfind(" ", 0, end)
    return ("" if start == 0 or text[start - 2:start] == ". " else "…") + text[start:end].strip() + ("" if text[:end].endswith(".") else "…")


def check_pair(a: str, b: str) -> dict:
    x, y = us_name(a), us_name(b)
    try:
        texts = {x: label_text(x), y: label_text(y)}
    except LabelsUnavailable:
        return {"a": a, "b": b, "status": "unavailable"}
    missing = [d for d, n in ((a, x), (b, y)) if texts[n] is None]
    if missing:
        return {"a": a, "b": b, "status": "unknown", "missing": missing}
    for label_of, text, other in ((a, texts[x], y), (b, texts[y], x)):
        if found := quote(text, other):
            return {"a": a, "b": b, "status": "mentioned", "label_of": label_of, "quote": found}
    return {"a": a, "b": b, "status": "not_mentioned"}
