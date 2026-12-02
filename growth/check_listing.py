#!/usr/bin/env python3
"""Check the localized App Store listing drafts against Apple's limits and this repo's rules.

App Store Connect only complains about a field that is too long when you press Save, one
field at a time, and it never checks the rules in CLAUDE.md (health copy, no em dashes,
no "HealthKit"). This script reads the A2 draft and checks every field at once, then
checks that the metadata JSON the upload scripts read is built from the same text.

    python3 -I growth/check_listing.py              # check (exits 1 on any problem)
    python3 -I growth/check_listing.py --build      # rewrite the JSON from the draft, then check
    python3 -I growth/check_listing.py --self-test  # feed each rule a known-bad value

Reads:   growth/drafts/A2-listing-es-pt-fr.md   (the source of truth, for people)
Builds:  growth/drafts/A2-metadata-2.1.2.json   (the same text, for scripts)

What it checks, per locale:
  - Apple's limits: name and subtitle 30 characters, promotional text 170, description
    and What's New 4000, keywords 100 bytes in UTF-8 (an accented letter is 2 bytes).
  - Keyword format: commas with no spaces, no empty or repeated entries, no singular
    and plural of the same word, no word that is already in that locale's name or
    subtitle (Apple combines the three fields), no competitor, brand or filler words,
    and none of the words left out on purpose (children, pregnancy, diet, body fat).
  - The name and subtitle don't repeat a word between them.
  - Where two localizations are searched in the same storefront, their keywords don't
    overlap: es-MX, fr-FR and pt-BR against English (U.S.) in the US store, en-AU
    against en-GB in Australia.
  - Health copy (CLAUDE.md): no diagnosis, treatment, cure, prevention, "clinically"
    or medical-advice wording outside the disclaimer sentences; no "HealthKit"; no
    weight-loss promise in the visible text; no shaming words; and every full
    description keeps the screening, adults-only and see-a-professional lines.
  - No em or en dashes, no prices or "sale" words, French no-break spaces before
    : ; ? and !, and decimals written the way each region writes them.
  - Every "(N)" or "(N bytes)" written after a field in the draft is right.
  - The JSON matches the draft exactly.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "growth" / "drafts" / "A2-listing-es-pt-fr.md"
OUTPUT = ROOT / "growth" / "drafts" / "A2-metadata-2.1.2.json"

FULL_LOCALES = ["es-MX", "es-ES", "pt-BR", "fr-FR"]      # every field
KEYWORD_LOCALES = ["en-GB", "en-AU", "en-CA"]           # keywords (+ en-US What's New)
WHATS_NEW_ONLY = ["en-US"]
ALL_LOCALES = FULL_LOCALES + KEYWORD_LOCALES + WHATS_NEW_ONLY

LIMITS = {"Name": 30, "Subtitle": 30, "Promotional Text": 170, "Description": 4000, "What's New": 4000}
KEYWORD_BYTES = 100  # Apple's documented limit; stricter than characters once accents appear

# The English (U.S.) listing as the repo documents it (BMICalculator/SUBMISSION.md §2,
# finalized for 2.0, and the earlier BMICalculator/ASO.md draft). App Store Connect is
# the real source; if the live text differs, update this and re-run.
EN_US_REFERENCE = {
    "names": ["BMI Calculator: Weight Index"],
    "subtitles": ["BMI Tracker & Trend Charts", "Healthy Weight Range Tracker"],
    "keywords": [
        "loss,health,fitness,chart,trend,metric,imperial,height,obesity,widget,muscle,scale,range,asian",
        "loss,health,fitness,asian,chart,metric,imperial,pound,height,obesity,widget,scale,trend,log",
    ],
}

# Localizations searched in the same storefront, so their keywords should not repeat
# each other (Apple's storefront table). (locale, the other side, the storefront).
SHARED_STOREFRONTS = [
    ("es-MX", "en-US", "United States"),
    ("pt-BR", "en-US", "United States"),
    ("fr-FR", "en-US", "United States"),
    ("en-AU", "en-GB", "Australia"),
]

# Words that never belong in this app's keyword field.
BANNED_KEYWORDS = {
    # Apple ignores these, so they only waste room.
    "app", "apps", "iphone", "ipad", "apple", "ios", "free", "gratis", "gratuito", "gratuita",
    "gratuit", "gratuite", "best", "top", "mejor", "melhor", "meilleur",
    # Competitor apps, brands and trademarks (App Review 2.3.7), and "NHS", which also
    # implies an endorsement.
    "leap", "fitter", "myfitnesspal", "loseit", "noom", "weightwatchers", "ww", "fitbit",
    "withings", "garmin", "happyscale", "libra", "healthkit", "nhs", "renpho", "eufy",
    # Left out on purpose: the categories are for adults only, BMI is flagged as
    # inaccurate in pregnancy, and the app has no calorie, diet, body fat or BMR feature.
    "kid", "kids", "child", "children", "nino", "nina", "ninos", "infantil", "crianca",
    "criancas", "enfant", "enfants", "bebe", "baby", "teen", "adolescente", "adolescent",
    "pregnancy", "pregnant", "embarazo", "embarazada", "gravidez", "gravida", "gestante",
    "grossesse", "enceinte", "calorie", "calories", "caloria", "calorias", "kcal",
    "fat", "grasa", "gordura", "graisse", "diet", "dieta", "regime", "bmr", "tdee",
    "diabetes", "diabete", "obese", "obeso", "obesa", "gordo", "gorda", "gros", "grosse",
}

# Words that carry no search meaning on their own; a name and subtitle may share them.
STOP_WORDS = {
    "a", "an", "and", "the", "of", "for", "your", "my", "to", "in", "on", "with", "&",
    "de", "del", "la", "el", "los", "las", "y", "e", "o", "en", "para", "tu", "su", "con",
    "seu", "sua", "da", "do", "das", "dos", "no", "na", "um", "uma", "com",
    "et", "le", "les", "des", "du", "votre", "vos", "pour", "un", "une", "au", "aux",
}

# Health copy. Patterns run on folded text (lowercase, no accents, no apostrophes), in
# every locale, after the disclaimer sentences below are taken out.
MEDICAL_PATTERNS = [
    (r"\bdiagnos\w*", "diagnosis wording"),
    (r"\btreat(s|ed|ing|ment|ments)?\b", "treatment wording"),
    (r"\btratamient\w*|\btratament\w*|\btraitement\w*|\btraiter\b|\btratar\b", "treatment wording"),
    (r"\b(cure|cures|cured|curing|curar|cura|curan|curacion|guerir|guerit|guerison)\b", "cure wording"),
    (r"\bheal(s|ed|ing)?\b", "healing wording"),
    (r"\bmedical[ -]grade\b", "medical-grade claim"),
    (r"\bclinic\w*", "clinical claim"),
    (r"\bdetect\w*", "detection claim"),
    (r"\bpreven\w*", "prevention claim"),
    (r"\bprescri\w*|\bprescre\w*|\bordonnance\w*|\breceta medica\b|\breceita medica\b", "prescription wording"),
    (r"\bmedical advice\b|\bconsejo medico\b|\borientacao medica\b|\bavis medical\b", "medical-advice wording outside the disclaimer"),
    (r"\bhealthkit\b", "say Apple Health (or the app's word for it), never HealthKit"),
]
# The disclaimer sentences the patterns above must not trip on (folded on use).
DISCLAIMER_ALLOWLIST = [
    "not a diagnosis", "not a substitute for professional medical advice",
    "no es un diagnóstico", "no sustituye el consejo médico profesional",
    "não é um diagnóstico", "não substitui a orientação médica profissional",
    "ce n'est pas un diagnostic", "ne remplace pas un avis médical professionnel",
]
# Visible copy describes the app; only the hidden keyword field may carry these.
WEIGHT_LOSS_PROMISES = (r"\blose weight\b|\bweight loss\b|\bbajar de peso\b|\badelgaz\w*|\bperder peso\b|"
                        r"\bemagre\w*|\bperder peso\b|\bmaigri\w*|\bperdre du poids\b|\bminceur\b")
SHAMING = r"\bfat\b|\bfatty\b|\bgord[oa]s?\b|\bgordit[oa]s?\b|\bgros\b|\bgrosse\b|\bobes[oa]s?\b"
PRICE = r"[$€£¥₩]|\bR\$|\b(sale|discount|oferta|ofertas|rebaja|rebajas|descuento|desconto|promocao|promocion|soldes|reduction|promo)\b"
DASHES = {"\u2014": "em dash", "\u2013": "en dash"}

# Lines every full description keeps (CLAUDE.md health copy), by language.
REQUIRED_HEALTH_LINES = {
    "es": [("herramienta de detección", "BMI is a screening measure"),
           ("no es un diagnóstico", "not a diagnosis"),
           ("solo para adultos", "adults only"),
           ("OMS/CDC", "WHO/CDC categories"),
           ("no sustituye el consejo médico profesional", "not medical advice"),
           (r"consulta (a|con) un profesional", "talk to a professional")],
    "pt": [("ferramenta de triagem", "BMI is a screening measure"),
           ("não é um diagnóstico", "not a diagnosis"),
           ("apenas para adultos", "adults only"),
           ("OMS/CDC", "WHO/CDC categories"),
           ("não substitui a orientação médica profissional", "not medical advice"),
           ("consulte um profissional", "talk to a professional")],
    "fr": [("outil de dépistage", "BMI is a screening measure"),
           ("ce n'est pas un diagnostic", "not a diagnosis"),
           ("uniquement aux adultes", "adults only"),
           ("OMS/CDC", "WHO/CDC categories"),
           ("ne remplace pas un avis médical professionnel", "not medical advice"),
           ("consultez un professionnel", "talk to a professional")],
}

# How each region writes a decimal: Mexico 23.0, Spain, Brazil and France 23,0.
DECIMAL_COMMA = {"es-ES", "pt-BR", "fr-FR"}
DECIMAL_POINT = {"es-MX"}


# MARK: - Small helpers

def language(locale):
    return locale.split("-")[0]


def fold(s):
    """Lowercase, no accents, no apostrophes: 'Índice' and 'indice' compare equal."""
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.replace("'", "").replace("’", "")


def words(s):
    return {w for w in re.split(r"[^\w&]+", fold(s)) if w}


def twins(w):
    """A word with its plural forms (and singular, if it ends in s or x)."""
    out = {w, w + "s", w + "es", w + "x"}
    if w.endswith("es"):
        out.add(w[:-2])
    if w.endswith("s") or w.endswith("x"):
        out.add(w[:-1])
    return out


def count_label(text, keyword=False):
    n = len(text)
    b = len(text.encode("utf-8"))
    if keyword:
        return f"{b} bytes" + (f", {n} chars" if b != n else "")
    return f"{n}" + (f" ({b} bytes)" if b != n else "")


# MARK: - Rules

def length_problems(label, kind, text):
    limit = LIMITS[kind]
    return [f"{label}: {kind} is {len(text)} characters (limit {limit})"] if len(text) > limit else []


def dash_problems(label, text):
    return [f"{label}: contains an {name}" for ch, name in DASHES.items() if ch in text]


def keyword_problems(label, field, name, subtitle):
    out = []
    size = len(field.encode("utf-8"))
    if size > KEYWORD_BYTES:
        out.append(f"{label}: keywords are {size} bytes (limit {KEYWORD_BYTES})")
    if re.search(r"\s", field):
        out.append(f"{label}: keywords contain a space (commas only, and one word per entry reads best)")
    terms = field.split(",")
    if any(not t for t in terms):
        out.append(f"{label}: keywords have an empty entry (double or trailing comma)")
    folded = [fold(t) for t in terms if t]
    for i, t in enumerate(folded):
        for u in folded[i + 1:]:
            if u in twins(t) or t in twins(u):
                out.append(f"{label}: keywords repeat '{t}' / '{u}' (same word, or singular and plural)")
    for t in folded:
        if t.replace(" ", "") in BANNED_KEYWORDS:
            out.append(f"{label}: banned keyword '{t}'")
    title_words = words(name + " " + subtitle) - STOP_WORDS
    for t in folded:
        for w in t.split():
            hit = twins(w) & title_words
            if hit:
                out.append(f"{label}: keyword '{t}' repeats '{sorted(hit)[0]}' from the name or subtitle")
    out += dash_problems(label + " keywords", field)
    return out


def title_problems(label, name, subtitle):
    shared = (words(name) - STOP_WORDS) & {x for w in words(subtitle) - STOP_WORDS for x in twins(w)}
    return [f"{label}: name and subtitle both say '{w}'" for w in sorted(shared)]


def strip_disclaimers(folded_text):
    for phrase in DISCLAIMER_ALLOWLIST:
        folded_text = folded_text.replace(fold(phrase), " ")
    return folded_text


def health_problems(label, text, visible=True):
    out = []
    folded = strip_disclaimers(fold(text))
    for pattern, why in MEDICAL_PATTERNS:
        m = re.search(pattern, folded)
        if m:
            out.append(f"{label}: '{m.group(0)}' ({why})")
    if visible:
        m = re.search(WEIGHT_LOSS_PROMISES, folded)
        if m:
            out.append(f"{label}: '{m.group(0)}' reads as a weight-loss promise (keywords only)")
        m = re.search(SHAMING, folded)
        if m:
            out.append(f"{label}: '{m.group(0)}' is not the app's non-shaming wording")
    m = re.search(PRICE, text) or re.search(PRICE, folded)
    if m:
        out.append(f"{label}: '{m.group(0)}' (no prices or sale wording)")
    return out


def required_line_problems(label, locale, description):
    out = []
    folded = fold(description)
    for needle, why in REQUIRED_HEALTH_LINES.get(language(locale), []):
        if not re.search(fold(needle), folded):
            out.append(f"{label}: description lost the '{why}' line ({needle})")
    return out


def typography_problems(label, locale, text):
    out = []
    if language(locale) == "fr":
        for m in re.finditer(r"[:;?!]", text):
            before = text[m.start() - 1] if m.start() else ""
            if before not in (" ", " "):
                out.append(f"{label}: French needs a no-break space before '{m.group(0)}' "
                           f"(...{text[max(0, m.start() - 12):m.start() + 1]!r})")
    if locale in DECIMAL_COMMA:
        m = re.search(r"\d\.\d", text)
        if m:
            out.append(f"{label}: '{m.group(0)}' uses a decimal point; this region writes a comma")
    if locale in DECIMAL_POINT:
        m = re.search(r"\d,\d", text)
        if m:
            out.append(f"{label}: '{m.group(0)}' uses a decimal comma; Mexico writes a point")
    return out


# MARK: - Reading the draft

def sections(md):
    """{locale: body} for headings like '## Spanish (Mexico) [es-MX]'."""
    parts = re.split(r"^## [^\n]*\[([A-Za-z]{2}-[A-Za-z]{2})\]\s*$", md, flags=re.M)
    found = {}
    for i in range(1, len(parts), 2):
        found.setdefault(parts[i], []).append(parts[i + 1])
    return found


INLINE = r"^\*\*{}:\*\*\s*`([^`]*)`(?:\s*\((\d+)( bytes)?\))?"


def inline_field(body, name):
    m = re.search(INLINE.format(re.escape(name)), body, flags=re.M)
    if not m:
        return None, None
    stated = (int(m.group(2)), bool(m.group(3))) if m.group(2) else None
    return m.group(1), stated


def fenced_field(body, name):
    m = re.search(r"^\*\*" + re.escape(name) + r":\*\*[^\n]*\n```[a-z]*\n(.*?)\n```", body, flags=re.M | re.S)
    return m.group(1) if m else None


def read_draft(text):
    """(fields per locale, stated counts, problems)."""
    problems, data, stated = [], {}, {}
    found = sections(text)
    for loc, bodies in found.items():
        if len(bodies) > 1:
            problems.append(f"draft: locale {loc} appears {len(bodies)} times")
        if loc not in ALL_LOCALES:
            problems.append(f"draft: unexpected locale {loc}")
    for loc in ALL_LOCALES:
        if loc not in found:
            problems.append(f"draft: no section for {loc}")
            continue
        body = found[loc][0]
        fields, counts = {}, {}
        if loc in FULL_LOCALES:
            inline = ("Name", "Subtitle", "Keywords", "Promotional Text")
            fenced = ("What's New", "Description")
        elif loc in KEYWORD_LOCALES:
            inline, fenced = ("Keywords",), ()
        else:
            inline, fenced = (), ("What's New",)
        for k in inline:
            fields[k], counts[k] = inline_field(body, k)
        for k in fenced:
            fields[k] = fenced_field(body, k)
        for k, v in fields.items():
            if v is None:
                problems.append(f"draft {loc}: missing {k}")
        data[loc] = fields
        stated[loc] = counts
    return data, stated, problems


# MARK: - The checks

def check(data, stated):
    problems = []
    en_us = EN_US_REFERENCE
    en_us_title_words = set().union(*(words(s) for s in en_us["names"] + en_us["subtitles"])) - STOP_WORDS
    en_us_keywords = {fold(t) for field in en_us["keywords"] for t in field.split(",")}

    for loc in ALL_LOCALES:
        fields = data.get(loc)
        if not fields or any(v is None for v in fields.values()):
            continue
        label = loc
        for k, v in fields.items():
            if k == "Keywords":
                continue
            problems += length_problems(label, k, v)
            problems += dash_problems(f"{label} {k}", v)
            problems += health_problems(f"{label} {k}", v)
            problems += typography_problems(f"{label} {k}", loc, v)
        if loc in FULL_LOCALES:
            problems += title_problems(label, fields["Name"], fields["Subtitle"])
            problems += keyword_problems(label, fields["Keywords"], fields["Name"], fields["Subtitle"])
            problems += required_line_problems(label, loc, fields["Description"])
        if loc in KEYWORD_LOCALES:
            # Name and subtitle stay English (U.S.): check against every documented version.
            names = " ".join(en_us["names"] + en_us["subtitles"])
            problems += keyword_problems(label, fields["Keywords"], names, "")
        if "Keywords" in fields:
            problems += health_problems(f"{label} Keywords", fields["Keywords"].replace(",", " "), visible=False)
        for k, s in stated.get(loc, {}).items():
            if s is None or fields.get(k) is None:
                continue
            n, in_bytes = s
            actual = len(fields[k].encode("utf-8")) if in_bytes else len(fields[k])
            if n != actual:
                unit = "bytes" if in_bytes else "characters"
                problems.append(f"draft {loc}: {k} says ({n}{' bytes' if in_bytes else ''}) but is {actual} {unit}")

    for loc, other, store in SHARED_STOREFRONTS:
        if loc not in data or not data[loc].get("Keywords"):
            continue
        mine = {fold(t) for t in data[loc]["Keywords"].split(",")}
        if other == "en-US":
            theirs = en_us_keywords | en_us_title_words
        else:
            theirs = {fold(t) for t in data[other]["Keywords"].split(",")}
        clash = sorted(t for t in mine if twins(t) & theirs)
        if clash:
            problems.append(f"{loc}: keywords {clash} repeat {other}, which is also searched in {store}")
    return problems


def build(data):
    """The JSON the App Store Connect scripts read."""
    def entry(loc):
        f = data[loc]
        out = {}
        for key, field in (("name", "Name"), ("subtitle", "Subtitle"), ("keywords", "Keywords"),
                           ("promotionalText", "Promotional Text"), ("description", "Description"),
                           ("whatsNew", "What's New")):
            if f.get(field) is not None:
                out[key] = f[field]
        if loc in KEYWORD_LOCALES:
            out["whatsNew"] = data["en-US"]["What's New"]
        return out

    return {
        "app": "BMI Calculator",
        "appleId": "1467544257",
        "bundleId": "com.jdr.BMI",
        "version": "2.1.2",
        "build": "8",
        "status": "DRAFT: not entered in App Store Connect. Needs Josiah's OK first.",
        "builtFrom": "growth/drafts/A2-listing-es-pt-fr.md (python3 -I growth/check_listing.py --build)",
        "fieldsGoTo": {
            "appInfoLocalizations": ["name", "subtitle"],
            "appStoreVersionLocalizations": ["description", "keywords", "promotionalText", "whatsNew"],
        },
        "localizations": {loc: entry(loc) for loc in ALL_LOCALES},
        "notes": {
            "es-MX, es-ES, pt-BR, fr-FR": "New localizations: create each with all six fields. Copy privacyPolicyUrl, supportUrl and marketingUrl from en-US.",
            "en-GB, en-AU, en-CA": "Only keywords and whatsNew change. If a localization doesn't exist yet, create it with the en-US name, subtitle, description and promotional text, then these keywords.",
            "en-US": "Only whatsNew changes.",
            "fr-FR": "The space before : ; ? ! is a no-break space (U+00A0), as in the app. Paste it as is.",
            "keywords": "Each keywords value is at most 100 bytes in UTF-8.",
        },
    }


def render(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def table(data):
    rows = [("locale", "field", "length", "value")]
    for loc in ALL_LOCALES:
        for k in ("Name", "Subtitle", "Keywords", "Promotional Text", "What's New", "Description"):
            v = data.get(loc, {}).get(k)
            if v is None:
                continue
            shown = v if k in ("Name", "Subtitle", "Keywords") else v[:48].replace("\n", " ") + "..."
            rows.append((loc, k, count_label(v, keyword=(k == "Keywords")), shown.replace(" ", "␣")))
    widths = [max(len(r[i]) for r in rows) for i in range(3)]
    for r in rows:
        print("  ".join(r[i].ljust(widths[i]) for i in range(3)) + "  " + r[3])


# MARK: - Self-test

def self_test():
    def has(problems, needle):
        return any(needle in p for p in problems)

    def ok(problems):
        return not problems

    es_name, es_sub = "IMC: Índice de Masa Corporal", "Calculadora y control de peso"
    cases = [
        ok(keyword_problems("t", "calcular,estatura,báscula", es_name, es_sub)),
        has(keyword_problems("t", "calcular, estatura", es_name, es_sub), "space"),
        has(keyword_problems("t", "calcular,,estatura", es_name, es_sub), "empty entry"),
        has(keyword_problems("t", "kilo,kilos", es_name, es_sub), "singular and plural"),
        has(keyword_problems("t", "indice,altura", es_name, es_sub), "repeats 'indice'"),
        has(keyword_problems("t", "pesos", es_name, es_sub), "repeats 'peso'"),
        has(keyword_problems("t", "niño,altura", es_name, es_sub), "banned keyword 'nino'"),
        has(keyword_problems("t", "noom,altura", es_name, es_sub), "banned keyword 'noom'"),
        has(keyword_problems("t", "a" * 49 + "," + "é" * 26, "N", "S"), "bytes (limit 100)"),
        ok(keyword_problems("t", "a" * 49 + "," + "b" * 50, "N", "S")),
        has(title_problems("t", "Calculadora de IMC", "IMC y peso"), "both say 'imc'"),
        ok(title_problems("t", "Calculadora de IMC y peso", "Tu índice de masa corporal")),
        has(health_problems("t", "Diagnostica tu salud"), "diagnosis"),
        ok(health_problems("t", "El IMC no es un diagnóstico y no sustituye el consejo médico profesional.")),
        has(health_problems("t", "No es un consejo médico."), "medical-advice"),
        has(health_problems("t", "Syncs with HealthKit"), "HealthKit"),
        has(health_problems("t", "Ajuda a prevenir doenças"), "prevention"),
        has(health_problems("t", "Détecte les risques"), "detection"),
        ok(health_problems("t", "una herramienta de detección")),
        has(health_problems("t", "Te ayuda a bajar de peso"), "weight-loss promise"),
        ok(health_problems("t", "bajar báscula", visible=False)),
        has(health_problems("t", "Solo $0.99"), "no prices"),
        has(health_problems("t", "Oferta por tiempo limitado"), "no prices"),
        has(dash_problems("t", "a \u2014 b"), "em dash"),
        has(dash_problems("t", "a \u2013 b"), "en dash"),
        has(length_problems("t", "Name", "x" * 31), "limit 30"),
        ok(length_problems("t", "Name", "x" * 30)),
        has(typography_problems("t", "fr-FR", "Calcul IMC : poids"), "no-break space"),
        ok(typography_problems("t", "fr-FR", "Calcul IMC : poids")),
        has(typography_problems("t", "es-ES", "un IMC de 22.5"), "decimal point"),
        has(typography_problems("t", "es-MX", "un IMC de 22,5"), "decimal comma"),
        has(required_line_problems("t", "es-MX", "El IMC es útil."), "adults only"),
        fold("Índice") == "indice",
    ]
    failed = [i for i, c in enumerate(cases) if not c]
    if failed:
        print(f"self-test failed: cases {failed}")
        return 1
    print(f"self-test passed ({len(cases)} cases)")
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    data, stated, problems = read_draft(DRAFT.read_text(encoding="utf-8"))
    if not problems:
        problems += check(data, stated)
        built = render(build(data))
        if "--build" in argv:
            OUTPUT.write_text(built, encoding="utf-8")
            print(f"Wrote {OUTPUT.relative_to(ROOT)}")
        if not OUTPUT.exists():
            problems.append(f"{OUTPUT.relative_to(ROOT)} is missing: run with --build")
        elif OUTPUT.read_text(encoding="utf-8") != built:
            problems.append(f"{OUTPUT.relative_to(ROOT)} doesn't match the draft: run with --build")
        table(data)
        print()
    for p in problems:
        print(p)
    if problems:
        print(f"\n{len(problems)} problem(s).")
        return 1
    print("All listing fields pass.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
