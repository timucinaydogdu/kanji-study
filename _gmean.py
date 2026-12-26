import re, glob, os

base = "/Users/timucin/Documents/DevelopmentGithub/kanji-study/grammar"
files = sorted([f for f in glob.glob(os.path.join(base, "N*.html")) if "sinav" not in os.path.basename(f)])

extur_re = re.compile(r'class="ex-turkish">(.*?)</div>')
# mean question line: contains "tp":"mean" and "ans":"..."
mean_re = re.compile(r'"tp":"mean".*?"ans":"(.*?)"\s*,\s*"opts"')

mismatches = []
total_mean = 0
for f in files:
    c = open(f, encoding="utf-8").read()
    extur_m = extur_re.search(c)
    FULL = extur_m.group(1).strip() if extur_m else ""
    for line in c.split("\n"):
        if '"tp":"mean"' not in line:
            continue
        m = mean_re.search(line)
        if not m:
            continue
        total_mean += 1
        ans = m.group(1)
        if FULL and ans != FULL:
            mismatches.append((os.path.basename(f), ans[:55], "FULL=" + FULL[:55]))

print("TOPLAM MEAN SORU:", total_mean)
print("ANS != EX-TURKISH:", len(mismatches))
for m in mismatches:
    print(m)