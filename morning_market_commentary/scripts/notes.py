"""Parse notes.txt (plain text, no quoting or escaping) into the dict build.py uses.
A bad line never breaks the file: it is reported with its line number and skipped."""
import re

ROWS = {"sum.takeaways", "sum.developments", "sum.catalysts", "sum.risks", "macro.answers", "fx.currencies",
        "fx.cny_test", "cross.scorecard", "cross.scenarios", "cap.rows", "views.rows", "risk.calendar",
        "eq.a_sentiment", "eq.us_sentiment", "eq.etf_flows"}
NUMS = {"eq.us_sectors": 1, "eq.cn_themes": 1, "ficn.credit_spreads": 1, "macro.activity": 2, "cap.ipo": 2}
LINKS = (5, 4, 3, 4, 4)

def num(x): return float(x.replace(",", "").replace("%", "").replace("+", "").strip())
def parts(s): return [p.strip() for p in s.split("|")]
def pair(s):
    p = parts(s)
    if len(p) != 2 or not all(p): raise ValueError("expected: English | 中文")
    return p

PRIORITY = {"high": "高", "medium": "中", "low": "低", "高": "高", "中": "中", "低": "低"}
WIDTH = {"sum.takeaways": 2, "sum.developments": 4, "sum.catalysts": 2, "sum.risks": 2, "macro.answers": 1, "fx.currencies": 2,
         "fx.cny_test": 2, "cross.scorecard": 3, "cross.scenarios": 2, "cap.rows": 2, "views.rows": 4, "eq.a_sentiment": 3, "eq.us_sentiment": 3, "eq.etf_flows": 3, "risk.calendar": 5}
EN = {v: k.title() for k, v in PRIORITY.items() if k.isascii()}

def cell(s):
    """One table cell. Forgiving: a lone word such as High or EU is used for both languages."""
    p = [x for x in parts(s) if x]
    if not p or len(p) > 2: raise ValueError("expected: English | 中文")
    if len(p) == 2: return p
    w = p[0]
    if w.lower() in PRIORITY: return [EN[PRIORITY[w.lower()]], PRIORITY[w.lower()]]
    return [w, w]

def row(line, width):
    cells = [c for c in line.strip("| ").split("||") if c.strip()]
    flat = [x for x in parts(line.strip("| ")) if x]
    if len(cells) != width and len(flat) == 2 * width:  # written with single | throughout
        cells = [f"{a} | {b}" for a, b in zip(flat[::2], flat[1::2])]
    if len(cells) == width + 1 and width in (2, 3, 4): cells = cells[1:]  # row label repeated by the writer
    if len(cells) != width: raise ValueError(f"needs {width} cells joined by ||, got {len(cells)}")
    return [cell(c) for c in cells]

def parse(text):
    blocks, errors, cur = {}, [], None
    for n, line in enumerate(text.replace("｜", "|").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("```"): continue
        m = re.fullmatch(r"\[([a-z0-9_.]+)\]", line)
        if m: cur = blocks.setdefault(m.group(1), []); continue
        if cur is None: errors.append(f"line {n}: text before the first [key]"); continue
        cur.append((n, line))
    N, cards, chains = {}, {}, [[] for _ in LINKS]
    for key, lines in blocks.items():
        meta, rows = {}, []
        for n, line in lines:
            try:
                m = re.match(r"(source|labels|a|b):\s*(.*)", line)
                if m and (key in NUMS or key == "ficn.credit_curve"): meta[m[1]] = m[2]
                elif key in ROWS: rows.append(row(line, WIDTH[key]))
                elif key in NUMS:
                    p = parts(line); k = NUMS[key]
                    rows.append(p[:-k] + [num(x) for x in p[-k:]])
                    if len(p) != 2 + k: rows.pop(); raise ValueError(f"expected: English | 中文 | {k} number(s)")
                elif key == "ficn.credit_curve":
                    en, zh, v = parts(line); rows.append([en, zh, [num(x) for x in v.split(",")]])
                elif key == "quotes":
                    k, v, prev, date, src = parts(line)
                    N.setdefault("quotes", {})[k] = [num(v), None if prev in ("", "-") else num(prev), date, src]
                elif key == "cross.chains":
                    i, status, en, zh = parts(line.replace("||", "|"))
                    i = re.sub(r"\D", "", i)
                    status = {"confirmed": "y", "partial": "p", "not yet": "n"}.get(status.lower(), status.lower())
                    if status not in ("y", "p", "n"): raise ValueError("status must be y, p or n")
                    chains[int(i) - 1].append([status, en, zh])
                else: rows.append(pair(line))
            except (ValueError, IndexError) as e:
                errors.append(f"line {n} [{key}]: {e}")
        if key in ("sum.card1", "sum.card2"):
            if rows: cards[key] = {"title": rows[0], "steps": rows[1:]}
        elif key in NUMS or key == "ficn.credit_curve":
            block = {"source": meta.get("source", ""), "rows": rows}
            if key == "ficn.credit_curve":
                block = {"source": block["source"], "series": rows, "labels": [x.strip() for x in meta.get("labels", "").split(",")]}
            if key == "cap.ipo": block.update({k: (parts(meta.get(k, "")) + [""])[:2] for k in "ab"})
            N[key] = block
        elif key in ROWS: N[key] = rows
        elif key not in ("quotes", "cross.chains") and rows:
            N[key] = [" ".join(r[0] for r in rows), "".join(r[1] for r in rows)]
    if len(cards) == 2: N["sum.cards"] = [cards["sum.card1"], cards["sum.card2"]]
    if any(chains): N["cross.chains"] = chains
    return N, errors
