"""Find the real header in a Meta Ads Manager export and read the rows.

Meta puts summary lines above the header, and the header may be English or
Arabic. The header is the first line that matches at least three known columns.
Numbers arrive with currency symbols, thousands separators, Arabic-Indic digits
and dashes for "not available", so every number goes through one parser.
"""
import csv
import io
import re

from columns import ALIASES, MIN_HEADER_HITS

EMPTY_TOKENS = {"", "-", "—", "--", "n/a", "na", "غير متاح", "لا يوجد", "لايوجد", "0", "٠"}


def _norm(s):
    s = (s or "").strip().strip('"').lower()
    s = s.replace("\u200f", "").replace("\ufeff", "")
    s = re.sub(r"\s+", " ", s)
    return s


def num(v):
    """Parse a Meta number: '1,234.50 EGP', '١٢٣٤٫٥', '—', '' -> float or None."""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if _norm(s) in EMPTY_TOKENS:
        return 0.0 if _norm(s) in {"0", "٠"} else None
    s = s.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩٫", "0123456789."))
    s = s.replace(",", "").replace("\u00a0", " ")
    s = re.sub(r"[^\d.\-]", "", s)
    if s in ("", "-", "."):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def find_header(lines):
    """Return (index, {field: column_index}) for the real header line."""
    for i, line in enumerate(lines[:25]):
        cells = next(csv.reader([line]))
        norm = [_norm(c) for c in cells]
        mapping = {}
        for field, aliases in ALIASES.items():
            for j, cell in enumerate(norm):
                if cell in aliases and field not in mapping:
                    mapping[field] = j
                    break
        if len(mapping) >= MIN_HEADER_HITS and "campaign" in mapping and ("spend" in mapping or "results" in mapping):
            return i, mapping
    return None, None


def read_export(path_or_text, is_text=False):
    if is_text:
        text = path_or_text
        source = "<text>"
    else:
        source = path_or_text
        with open(path_or_text, encoding="utf-8-sig", errors="replace") as f:
            text = f.read()
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        raise ValueError("EMPTY_FILE")
    idx, mapping = find_header(lines)
    if idx is None:
        raise ValueError("HEADER_NOT_FOUND")
    header_cells = next(csv.reader([lines[idx]]))
    body = "\n".join(lines[idx:])
    rows = []
    skipped = 0
    for raw in csv.DictReader(io.StringIO(body)):
        if None in raw or len(raw) != len(header_cells):
            # a row whose commas were not quoted shifts every column after it
            skipped += 1
            continue
        rec = {}
        for field, j in mapping.items():
            key = header_cells[j]
            rec[field] = raw.get(key)
        rows.append(rec)
    preamble = lines[:idx]
    return {"source": source, "preamble": preamble, "header_line": idx + 1,
            "columns": {f: header_cells[j] for f, j in mapping.items()}, "rows": rows,
            "skipped_rows": skipped}
