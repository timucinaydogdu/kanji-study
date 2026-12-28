#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_n5craft.py — N5 gramer serisini EL-YAPIMI pedagojik zenginleştirme ile
geliştirir. Mekanik (otomatik sentez) explain-text paragraflarını, konu
başlığına özel derin Türkçe paragraflarla değiştirir.

Kullanım:
  python3 _n5craft.py            # dry-run (önizleme)
  python3 _n5craft.py --apply    # uygula

Mekanizma: her dosyada <p class="explain-text"> paragrafları sırayla
çıkarılır. İlk `keep` paragraf (orijinal giriş) korunur; geri kalan
(mekanik sentez) CONTENT dosyasındaki el-yapımı paragraflarla değiştirilir.
"""
import re, os, sys, json

BASE = os.path.dirname(os.path.abspath(__file__))
GRAM = os.path.join(BASE, "grammar")

# ---------------------------------------------------------------------------
# EL-YAPIMI İÇERİK: dosya adı -> (keep, [paragraflar])
# keep = korunacak orijinal giriş paragraf sayısı
# ---------------------------------------------------------------------------
CONTENT = {
    # N5_023 — 〜ない形 (sade olumsuz kip)
    "N5_023.html": (2, [
        "<strong>〜ない形</strong> Japoncada olumsuzluğun temel taşıdır ve birçok yapı bu formdan türetilir: <em>〜ないで</em> (…madan / …me — iki eylemi bağlar), <em>〜ないでください</em> (nazik yasak), <em>〜ないほうがいい</em> (…maman daha iyi — tavsiye), <em>〜なければならない</em> (…yapmak zorunda). Yani ない形 bilinmeden bu kalıpların hiçbiri kurulamaz; bu yüzden N5'in en kritik fiil çekimidir.",
        "<strong>1) Ru-fiil (2.grup) çekimi:</strong> ます formunun kökü (ます'ı at) + ない. たべる→たべない, みる→まない, ねる→ねない, かえる→かえない, おきる→おきない. Örnek: 「にく を たべない ひと が います」→ Et yemeyen insanlar var. N5 fiillerinin çoğu bu gruptadır.",
        "<strong>2) U-fiil (1.grup) çekimi:</strong> kökün son hejesini <strong>a satırına</strong> çevir + ない. のむ→のまない (む→ま), かく→かかない (く→か), よむ→よまない, あそぶ→あそばない. <strong>Dikkat:</strong> いく→いかない (く→か satırına) — 「いくない」DENİLMEZ. 1.grup fiillerin son heyesi çoğunlukla う satırındadır.",
        "<strong>3) Düzensiz fiiller:</strong> sadece iki tane vardır — する→しない, くる→こない. Kural yok, ezberlenmeli. Örnek: 「むりを しない で ください」→ Kendini zorlamayın lütfen; 「あした は ともだち が こない」→ Yarın arkadaş gelmeyecek.",
        "<strong>ない vs いない — kritik ayrım:</strong> \"yok\" anlamında cansız varlık olumsuz = ない (つくえ に ほん が ない — kitap yok), canlı varlık olumsuz = いない (ねこ が いない — kedi yok). あります→ありません, います→いません şeklinde çekilse de \"bulunmama\" durumunda ない/ıı kullanılır. Bu, N5'in en sık karıştırılan noktasıdır.",
        "<strong>ない形 (sade) ↔ ません (kibar):</strong> aynı anlam, farklı stil. たべない (günlük, sade) ↔ たべません (resmi, kibar). Sade olumsuz bağlaç: 〜ないで (たばこ を すわらないで — sigara içmeden). Kibar yasak: 〜ないでください. Tavsiye kalıbı: 〜ないほうがいい (たばこ を すわないほうがいい — sigara içmemen daha iyi).",
        "<strong>Geçmiş çekimi ve yaygın hatalar:</strong> olumsuz geçmiş sade = なかった (きのう たべなかった), kibar = ませんでした (きのう たべませんでした). い-sıfatlar ない形 almaz: たかい→たかくない (「たかいない」❌). ある fiilinin olumsuzu özel: ある→ない (「あらない」❌ — bu da \"yok\" anlamı katar).",
    ]),
}


def craft(name, keep, paras):
    path = os.path.join(GRAM, name)
    c = open(path, encoding="utf-8").read()
    m = re.search(r'(<div class="card-body" id="lbody">)(.*?)(<div class="test-wrap">)', c, re.S)
    if not m:
        return None, "lbody/test-wrap bulunamadı"
    body = m.group(2)
    # tüm explain-text paragraf span'ları
    spans = [(mm.start(), mm.end()) for mm in re.finditer(r'<p class="explain-text">.*?</p>', body, re.S)]
    if len(spans) <= keep:
        return None, f"sadece {len(spans)} paragraf var (keep={keep}) — mekanik paragraf yok"
    # mekanik blok: paragraf[keep] başlangıcından son paragraf sonuna
    blk_start, blk_end = spans[keep][0], spans[-1][1]
    new_block = "".join(f'<p class="explain-text">{p}</p>' for p in paras)
    new_body = body[:blk_start] + new_block + body[blk_end:]
    new_c = c[:m.start(2)] + new_body + c[m.end(2):]
    return new_c, f"{len(spans)}→{keep + len(paras)} paragraf"


def main():
    apply = "--apply" in sys.argv
    for name, (keep, paras) in CONTENT.items():
        new_c, msg = craft(name, keep, paras)
        if new_c is None:
            print(f"SKIP {name}: {msg}")
            continue
        if apply:
            open(os.path.join(GRAM, name), "w", encoding="utf-8").write(new_c)
            print(f"APPLY {name}: {msg}")
        else:
            print(f"DRY {name}: {msg}")


if __name__ == "__main__":
    main()