import re, os, sys, glob

BASE = "/Users/timucin/Documents/DevelopmentGithub/kanji-study/grammar"
APPLY = "--apply" in sys.argv

CAT_DESC = {
    "Partikül": "bir partiküldür",
    "Fiil Çekimi": "bir fiil çekimidir",
    "Koşul": "bir koşul kipidir",
    "Bağlaç": "bir bağlaçtır",
    "Zaman": "bir zaman ifadesidir",
    "Birleşim": "bir birleşim/kalıptır",
    "Yardımcı Fiil": "bir yardımcı fiil yapısıdır",
    "Sıfat": "bir sıfat yapısıdır",
    "Olumsuz": "bir olumsuz kalıptır",
    "Karşılaştırma": "bir karşılaştırma yapısıdır",
}

def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s).strip()

def rigid_body(c):
    m = re.search(r'<div class="card-body" id="lbody">(.*?)</div>\s*\n\s*<div class="test-wrap">', c, re.S)
    return m.group(1) if m else ""


def parse_body(c):
    m = re.search(r'<div class="card-body" id="lbody">(.*?)<div class="test-wrap">', c, re.S)
    return m.group(1) if m else ""

def get_data(c, body):
    hj = re.search(r'hero-jp">([^<]+)<', c)
    hb = re.search(r'hero-badge">([^<]+)<', c)
    jp = hj.group(1).strip() if hj else ""
    badge = hb.group(1).strip() if hb else ""
    cat = badge.split("·")[-1].strip() if "·" in badge else ""

    rows = []
    for r in re.findall(r'<div class="formula-row">(.*?)</div>', body, re.S):
        boxes = re.findall(r'<span class="f-box[^"]*">([^<]+)</span>', r)
        result = re.search(r'f-result">([^<]+)<', r)
        rows.append((boxes[0].strip() if boxes else "",
                     boxes[1].strip() if len(boxes) > 1 else "",
                     result.group(1).strip() if result else ""))

    cards = []
    for cd in re.findall(r'<div class="compare-card[^"]*">(.*?)(?=<div class="compare-card|</div></div></div>)', body, re.S):
        lab = re.search(r'compare-label">([^<]+)<', cd)
        jp2 = re.search(r'compare-jp">([^<]+)<', cd)
        desc = re.search(r'compare-desc">([^<]+)<', cd)
        cards.append((lab.group(1).strip() if lab else "",
                      jp2.group(1).strip() if jp2 else "",
                      desc.group(1).strip() if desc else ""))

    examples = []
    for ec in re.findall(r'<div class="ex-card">(.*?)(?=<div class="ex-card|</div></div></div></div>)', body, re.S):
        jp2 = re.search(r'ex-jp">(.*?)</div>', ec, re.S)
        tr = re.search(r'ex-turkish">([^<]+)<', ec)
        examples.append((strip_tags(jp2.group(1)) if jp2 else "",
                         tr.group(1).strip() if tr else ""))

    tips = []
    for t in re.findall(r'<div class="tip tip-\w+"><div class="tip-icon">[^<]*</div><div class="tip-text">(.*?)</div>', body, re.S):
        tips.append(strip_tags(t))

    exps = re.findall(r'<p class="explain-text">(.*?)</p>', body, re.S)
    return jp, cat, rows, cards, examples, tips, exps


def clean_tr(tr):
    tr = tr.strip()
    while tr.endswith('.'):
        tr = tr[:-1]
    return tr.strip()


def find_example(row_res, examples):
    tokens = []
    for seg in re.split(r'[→/]', row_res):
        t = seg.strip()
        if len(t) >= 2 and re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', t):
            tokens.append(t)
    for ex in examples:
        if not ex[0]:
            continue
        for t in tokens:
            if t in ex[0]:
                return ex
    return None


def build_paragraphs(jp, cat, rows, cards, examples, tips, exps):
    paras = []
    cat_desc = CAT_DESC.get(cat, "yapıdır")
    if rows:
        parts = []
        for i, (label, part, res) in enumerate(rows):
            parts.append(f"{i+1}) <strong>{label}</strong> → {res}")
        paras.append(f"<strong>{jp}</strong> {cat_desc} ve {len(rows)} temel kullanımı vardır: " + "; ".join(parts) + ".")
    elif examples:
        paras.append(f"<strong>{jp}</strong> {cat_desc}. Temel örneği: 「{examples[0][0]}」({clean_tr(examples[0][1])}).")
    else:
        paras.append(f"<strong>{jp}</strong> {cat_desc}.")

    for (label, part, res) in rows:
        s = f"<strong>{label}:</strong> {res}" + ("" if res.endswith('.') else ".")
        ex = find_example(res, examples)
        if ex:
            s += f" Örnek: 「{ex[0]}」 → {clean_tr(ex[1])}."
        paras.append(s)

    if len(examples) >= 2:
        segs = []
        for ex in examples[:3]:
            if ex[0]:
                segs.append(f"「{ex[0]}」 → {clean_tr(ex[1])}")
        if segs:
            paras.append("<strong>Örneklerle pekiştirme:</strong> " + "; ".join(segs) + ".")

    if len(cards) >= 2:
        a, b = cards[0], cards[1]
        s = f"<strong>{a[0]} ile {b[0]} ayrımı:</strong> "
        if a[1]:
            s += f"{a[0]} → 「{a[1]}」"
            if a[2]:
                s += f" ({clean_tr(a[2])})"
            s += ". "
        if b[1]:
            s += f"{b[0]} → 「{b[1]}」"
            if b[2]:
                s += f" ({clean_tr(b[2])})"
            s += "."
        paras.append(s)

    if tips:
        paras.append(f"<strong>Pratik not:</strong> {tips[0]}")
    return paras


def process(path):
    c = open(path, encoding="utf-8").read()
    if c.count('<p class="explain-text">') >= 4:
        return None
    if rigid_body(c):
        return None  # normal multi-line structure: already handled/skipped
    body = parse_body(c)
    if not body:
        return None
    jp, cat, rows, cards, examples, tips, exps = get_data(c, body)
    paras = build_paragraphs(jp, cat, rows, cards, examples, tips, exps)
    if not paras:
        return None
    new_html = "".join(f'<p class="explain-text">{p}</p>' for p in paras)
    matches = list(re.finditer(r'<p class="explain-text">.*?</p>', body, re.S))
    if matches:
        pos = matches[-1].end()
    else:
        dm = re.search(r'<div style="margin-bottom', body)
        pos = dm.start() if dm else 0
    new_body = body[:pos] + new_html + body[pos:]
    idx = c.index(body)
    new_c = c[:idx] + new_body + c[idx + len(body):]
    return new_c, paras, jp


if APPLY:
    files = sorted(glob.glob(os.path.join(BASE, "N*.html")))
    files = [f for f in files if "sinav" not in os.path.basename(f)]
    fixed = skipped = 0
    for f in files:
        res = process(f)
        if res is None:
            skipped += 1
            continue
        new_c, paras, jp = res
        open(f, "w", encoding="utf-8").write(new_c)
        fixed += 1
    print("APPLY. FIXED:", fixed, "SKIPPED:", skipped)
else:
    samples = ["N5_023.html", "N4_001.html", "N3_001.html", "N2_001.html", "N1_001.html"]
    for name in samples:
        res = process(os.path.join(BASE, name))
        print("=" * 60)
        print("FILE:", name)
        if res is None:
            print("  (skipped)")
            continue
        new_c, paras, jp = res
        print("  GRAMMAR:", jp)
        for p in paras:
            print("   -", strip_tags(p)[:170])