import re, glob, os, sys

base = "/Users/timucin/Documents/DevelopmentGithub/kanji-study/grammar"
files = sorted([f for f in glob.glob(os.path.join(base, "N*.html")) if "sinav" not in os.path.basename(f)])

extur_re = re.compile(r'class="ex-turkish">(.*?)</div>')
mean_re = re.compile(r'"tp":"mean".*?"ans":"(.*?)"\s*,\s*"opts"')

APPLY = "--apply" in sys.argv
fixed = 0
report = []
unsafe = []
no_extur = []

for f in files:
    c = open(f, encoding="utf-8").read()
    extur_m = extur_re.search(c)
    FULL = extur_m.group(1).strip() if extur_m else ""
    if not FULL:
        no_extur.append(os.path.basename(f))
        continue
    if '"' in FULL:
        unsafe.append((os.path.basename(f), "FULL_HAS_QUOTE"))
        continue
    lines = c.split("\n")
    changed = False
    for i, line in enumerate(lines):
        if '"tp":"mean"' not in line:
            continue
        m = mean_re.search(line)
        if not m:
            continue
        ans = m.group(1)
        if ans != FULL and '"' not in ans:
            new_line = line.replace('"' + ans + '"', '"' + FULL + '"')
            if new_line != line:
                lines[i] = new_line
                changed = True
                fixed += 1
                report.append((os.path.basename(f), ans[:45], "->", FULL[:50]))
    if changed and APPLY:
        open(f, "w", encoding="utf-8").write("\n".join(lines))

print("MOD:", "APPLY" if APPLY else "DRY-RUN")
print("FIXED:", fixed)
print("UNSAFE (FULL has quote):", len(unsafe))
for u in unsafe:
    print(u)
print("NO_EX_TURKISH:", len(no_extur))
print("--- ILK 25 FIXED ---")
for r in report[:25]:
    print(r)