from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

import pandas as pd
import pdfplumber


SOURCE = Path(r"C:\Users\swind\Downloads\upload\upload")
DATA = SOURCE / "nsch_2023_ml_ready_full.csv"
DIRECTORY = SOURCE / "Complete Variable Names.pdf"
OUT = Path("outputs/column_catalog/catalog_data.json")

df = pd.read_csv(DATA, low_memory=False)
columns = list(df.columns)

DOCUMENTED = {}
with pdfplumber.open(DIRECTORY) as pdf:
    for page in pdf.pages:
        for table in page.extract_tables():
            for row in table:
                cells = [(item or "").replace("\n", " ").strip() for item in row]
                for item in cells:
                    if re.fullmatch(r"[A-Za-z][A-Za-z0-9 _-]*_(?:23|2122)", item):
                        label = next((v for v in cells[6:] if v and v != item), "")
                        if label and item not in DOCUMENTED:
                            DOCUMENTED[item] = label


def derived_domain(index: int) -> str:
    boundaries = [
        (390, 406, "Demografi ve hane"),
        (407, 512, "Fiziksel sağlık ve işlevsellik"),
        (513, 540, "Duygusal ve zihinsel sağlık"),
        (541, 549, "Sağlık sigortası"),
        (550, 624, "Sağlık hizmetlerine erişim"),
        (625, 683, "Okul ve topluluk"),
        (684, 749, "Aile ve hane koşulları"),
        (750, 761, "Mahalle ve güvenlik"),
        (762, 772, "Bütüncül risk endeksi"),
        (773, 797, "Ulusal performans ölçüleri"),
        (798, 806, "Ulusal sonuç ölçüleri"),
        (807, 810, "Standartlaştırılmış ölçüler"),
    ]
    return next(name for lo, hi, name in boundaries if lo <= index <= hi)


def raw_domain(name: str) -> str:
    upper = name.upper()
    patterns = [
        (r"AGE|SEX|RACE|HISP|FPL|FAM|HH|BIRTH|GRADE|TENURE|LANGUAGE|FORMTYPE|TOTKIDS|BORNUSA|MILITARY|TOTCSHCN|TOTNONSHCN|TOTMALE|TOTFEMALE|HOUSE_GEN|SC_ENGLISH|SC_ASIAN|SC_AIAN|SC_NHPI|CBSAFP|METRO|MPC|HRSAREG|HEIGHT", "Demografi ve hane"),
        (r"DENT|TOOTH|CAVIT|EYE|VISION|BLIND|WEIGHT|BMI|ALLERG|ASTHMA|BREATH|SWALLOW|STOMACH|PAIN|HANDS|COORD|WALK|DRESS|DIABET|HEART|AUTIS|ADHD|BLOOD|CYST|SEIZ|HEADACHE|CONCUSS|FASD|PHYS|SLEEP|GUMBLEED|AUTOIMMUNE|DOWNSYN|OUTDOORS|BREASTFED|FRSTFORMULA|FRSTSOLIDS", "Fiziksel sağlık ve işlevsellik"),
        (r"BULL|MENT|EMOTION|ANXI|DEPRESS|BEHAV|ENGAGE|FOCUS|TEMPER|HURTSAD|CALMDOWN|FRIEND|FLOURISH|SMILE|STRENGTH|HOPE", "Duygusal ve zihinsel sağlık"),
        (r"COV|INS|TRICARE|OUTOFPOCKET", "Sağlık sigortası"),
        (r"CARE|DOCTOR|MED|HOSPITAL|SICK|VISIT|TREAT|SERVICE|HEALTH|REFERR|DECISION|PLAN|EVAL|DOC|HCCOV|DISCUSSOPT|RAISECONC|BESTFORCHILD|USUALGO|ARRANGEHC|HCABILITY|HCEXTENT|SESCURRSVC|SPCSERVMO|HOWMUCH", "Sağlık hizmetlerine erişim"),
        (r"SCHOOL|SCHL|READ|LEARN|RECOG|WRITE|COUNT|ADD|RHYME|SPORT|CLUB|VOLUNTEER|MENTOR|HOMEWORK|PLAY|TOY|DRAW|BOUNCE", "Okul ve topluluk"),
        (r"ACE|FOOD|EMPLOY|JOB|WORK|SMOK|VAPE|PARENT|A1_|A2_|HOME|RENT|MORTGAGE|SSI|WIC|CASH|MEAL|SCREENTIME|BEDTIME|TALKABOUT|WKTOSOLVE|CUTHOURS|GOFORHELP", "Aile ve hane koşulları"),
        (r"NEIGH|NBHD|PARK|LIBRARY|SIDEWALK|VANDAL|LITTER|HOUSING", "Mahalle ve güvenlik"),
    ]
    matched = next((domain for pattern, domain in patterns if re.search(pattern, upper)), None)
    if matched:
        return matched
    prefix = re.match(r"^(K\d+Q|S\d+Q|C\d+Q|SC_K\d+Q)", upper)
    return f"Ham soru kodları: {prefix.group(1)}" if prefix else "Ham anket: konu doğrulanacak"


# Group exact copies by observed values. This is evidence of duplication in this file,
# not proof that two variables have the same intended definition in other releases.
groups = defaultdict(list)
for name in columns:
    groups[tuple(df[name].astype(str))].append(name)
duplicate_groups = [names for names in groups.values() if len(names) > 1]
dup_lookup = {}
for number, names in enumerate(duplicate_groups, 1):
    for name in names:
        dup_lookup[name] = (number, names)

EXPLICIT = {"K6Q71_R", "K7Q84_R", "K7Q85_R", "K7Q82_R", "K7Q83_R", "FWC", "STRATUM", "FIPSST"}
TARGET_NEAR = re.compile(r"flourish|flrish|flrsh|curious6to17|finishes|resil6to17|cares_23|homework_23|schlengage", re.I)

rows = []
for index, name in enumerate(columns):
    series = df[name]
    unique_count = int(series.nunique(dropna=True))
    blank_count = int(series.astype(str).str.fullmatch(r"\s*").sum())
    code_counts = {str(code): int(series.eq(code).sum()) for code in [90, 95, 96, 97, 98, 99, 999]}
    # One column is text, so numeric comparisons above don't find its numeric-looking strings.
    if str(series.dtype).startswith("str") or str(series.dtype) == "object":
        code_counts = {str(code): int(series.astype(str).eq(str(code)).sum()) for code in [90, 95, 96, 97, 98, 99, 999]}
    dup = dup_lookup.get(name)
    if name == "flourishing_all4":
        domain = "Hedef değişken"
        domain_evidence = "Proje tanımı"
        layer = "Hedef"
    elif index >= 390:
        domain = derived_domain(index)
        domain_evidence = "CSV blok sırası; PDF eşleşmesi varsa kontrol edildi"
        layer = "Türetilmiş gösterge"
    elif name in {"child_id", "FWC", "STRATUM", "FIPSST", "YEAR"}:
        domain = "Kimlik, tasarım ve meta veri"
        domain_evidence = "Sütun adı ve proje tanımı"
        layer = "Teknik alan"
    else:
        matched = [v for v in dup[1] if columns.index(v) >= 390] if dup else []
        if matched:
            domain = derived_domain(columns.index(matched[0]))
            domain_evidence = f"Birebir eş değer: {matched[0]}"
        else:
            domain = raw_domain(name)
            domain_evidence = "Sütun adı tahmini; kod kitabıyla doğrula"
        layer = "Ham anket veya kaynak alan"

    if name == "flourishing_all4":
        decision, reason = "Hedef", "Tahmin girdisi olamaz"
    elif name in EXPLICIT:
        decision, reason = "Çıkar: yönerge", "Proje tanımında açıkça çıkarılıyor"
    elif name == "child_id":
        decision, reason = "Çıkar: kimlik", "Çocuk kimliği"
    elif unique_count <= 1:
        decision, reason = "Çıkar: sabit", "Bu dosyada değişkenlik yok"
    elif TARGET_NEAR.search(name):
        decision, reason = "İncele: hedefe yakın", "Flourishing veya hedef bileşeniyle ilişkili ad"
    elif name == "ASDDrType_23":
        decision, reason = "İncele: anomali", "Hedef ile olağan dışı güçlü gözlemsel ilişki"
    elif dup:
        decision, reason = "İncele: birebir kopya", "Aynı değerlere sahip sütun grubundan tek temsilci seç"
    else:
        decision, reason = "Aday; kod doğrulaması gerekli", "Özel kod ve değişken anlamını doğrula"

    rows.append({
        "Sıra": index + 1,
        "Sütun": name,
        "Katman": layer,
        "Konu grubu": domain,
        "Grup kanıtı": domain_evidence,
        "PDF açıklaması (kısa)": DOCUMENTED.get(name, ""),
        "Veri türü": str(series.dtype),
        "Farklı değer": unique_count,
        "Boş hücre": int(series.isna().sum()),
        "Boşluk metni": blank_count,
        "Değer 90": code_counts["90"],
        "Değer 95": code_counts["95"],
        "Değer 96": code_counts["96"],
        "Değer 97": code_counts["97"],
        "Değer 98": code_counts["98"],
        "Değer 99": code_counts["99"],
        "Değer 999": code_counts["999"],
        "Kopya grubu": f"D{dup[0]:03d}" if dup else "",
        "Kopya sütunlar": ", ".join(dup[1]) if dup else "",
        "Ön karar": decision,
        "Gerekçe / kontrol": reason,
    })

dup_rows = [{"Grup": f"D{i:03d}", "Sütun sayısı": len(names), "Sütunlar": ", ".join(names)} for i, names in enumerate(duplicate_groups, 1)]
summary = pd.DataFrame(rows).groupby("Konu grubu", sort=False).size().reset_index(name="Sütun sayısı").to_dict("records")
payload = {
    "source": str(DATA),
    "reference": str(DIRECTORY),
    "row_count": len(df),
    "column_count": len(columns),
    "documented_count": sum(bool(row["PDF açıklaması (kısa)"]) for row in rows),
    "duplicate_group_count": len(duplicate_groups),
    "rows": rows,
    "duplicates": dup_rows,
    "summary": summary,
}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {OUT}: {len(rows)} columns, {len(summary)} groups, {len(dup_rows)} duplicate groups")
print(pd.DataFrame(summary).to_string(index=False))
print(pd.DataFrame(rows)["Ön karar"].value_counts().to_string())
