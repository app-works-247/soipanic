#!/usr/bin/env python3
"""Builds the panic-code pages, the demo results and sitemap.xml from the app's rule bundle.

Usage: python3 tools/build_site.py [path/to/initial_rules_bundle.json]

The text comes from the bundle, so rerun this after every rule update.
Do not edit ma-loi/, codes/, js/demo-data.js or sitemap.xml by hand.
"""

import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUNDLE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "soipanic/soipanic/Resources/initial_rules_bundle.json"
SITE = "https://app-works-247.github.io/soipanic"
STORE = "https://apps.apple.com/app/id6824146332"
DIRS = {"vi": "ma-loi", "en": "codes"}

HEX_CODES = ["0x800", "0x1000", "0x80000", "0x100000", "0x200000", "0x400000"]
SENSORS = ["prs0", "mic1", "tg0b"]
WATCHDOG = "thermalmonitord"

SOURCES = {
    "checkpanicfull": ("checkpanicfull.com", "https://checkpanicfull.com"),
    "ifixit_wiki": ("iFixit Wiki: iPhone Kernel Panics", "https://www.ifixit.com/Wiki/iPhone_Kernel_Panics"),
    "ipadrehab": ("iPad Rehab: Troubleshooting iPhone Reboot Problems", None),
    "ifixit_answers": ("iFixit Answers", "https://www.ifixit.com/Answers"),
}

T = {
    "vi": {
        "home": "Trang chủ", "support": "Hỗ trợ", "privacy": "Quyền riêng tư", "index": "Tra mã panic", "other": "English", "store": "Tải SoiPanic miễn phí trên App Store",
        "confidence": {"HIGH": "Cao", "MEDIUM": "Trung bình", "LOW": "Thấp", "VERIFIED": "Đã xác minh"},
        "disputed": "các nguồn chưa thống nhất",
        "model": "Dòng máy", "part": "Linh kiện nghi vấn", "conf": "Độ tin cậy",
        "hex_title": "Mã panic {c} trên iPhone: linh kiện cần kiểm tra",
        "hex_desc": "SMC sensor array {c} chỉ linh kiện khác nhau theo từng dòng iPhone. Bảng tra theo model, độ tin cậy và các bước kiểm tra an toàn.",
        "hex_intro": "<code>{c}</code> là giá trị trong dòng <code>S.sensor array</code> của lỗi SMC PANIC. Cùng một mã có thể chỉ linh kiện khác nhau trên từng dòng máy, nên hãy xác định đúng model trước khi thay đồ.",
        "table_h": "{c} theo từng dòng máy",
        "combo": "Giá trị trong log có thể là tổng của nhiều bit. Ví dụ <code>0x300000</code> gồm <code>0x100000</code> và <code>0x200000</code>, và trên vài model tổ hợp này có nghĩa riêng.",
        "checks_h": "Kiểm tra gì trước",
        "sensor_title": "Missing sensor {c} trong panic log: nguyên nhân và cách kiểm tra",
        "sensor_desc": "Log iPhone báo Missing sensor(s): {c}, máy tự khởi động lại sau khoảng 3 phút. Linh kiện nghi vấn và các bước kiểm tra an toàn.",
        "sensor_intro": "Dòng <code>Missing sensor(s): {c}</code> thường gặp trên iPhone 7 đến iPhone 12 và SE 2. Tiến trình <code>thermalmonitord</code> không đọc được cảm biến nên máy tự khởi động lại.",
        "dog_title": "Lỗi thermalmonitord trong panic log: máy khởi động lại sau 3 phút",
        "dog_desc": "Panic 'no successful checkins from thermalmonitord' thường do một cảm biến không phản hồi. Bảng tra prs0, mic1, mic2, TG0B và các cảm biến khác.",
        "dog_intro": "Dòng <code>no successful checkins from thermalmonitord in 180 seconds</code> cho biết tiến trình theo dõi nhiệt độ bị kẹt, thường vì một cảm biến không phản hồi. Hãy tìm dòng <code>Missing sensor(s)</code> ngay bên dưới để biết cảm biến nào.",
        "dog_table": "Cảm biến bị thiếu và linh kiện liên quan", "key": "Cảm biến",
        "sources": "Nguồn đối chiếu",
        "note": "Đây là gợi ý để kiểm tra, không phải kết luận. Hãy đo hoặc thử linh kiện tốt trước khi thay, và chỉ sửa main khi đã loại trừ các cáp ngoại vi.",
        "cta_h": "Có file panic-full trong tay?", "cta_p": "SoiPanic đọc cả log, nhận model và giải mã theo đúng dòng máy, chạy ngay trên iPhone. Miễn phí 3 lượt phân tích mỗi ngày.",
        "idx_title": "Tra mã panic log iPhone theo từng dòng máy", "idx_desc": "Danh sách mã SMC sensor array và cảm biến hay gặp trong panic log iPhone, kèm linh kiện nghi vấn và các bước kiểm tra an toàn.",
        "idx_intro": "Chọn mã xuất hiện trong file <code>panic-full</code> của máy.", "related": "Mã khác",
    },
    "en": {
        "home": "Home", "support": "Support", "privacy": "Privacy", "index": "Panic codes", "other": "Tiếng Việt", "store": "Get SoiPanic free on the App Store",
        "confidence": {"HIGH": "High", "MEDIUM": "Medium", "LOW": "Low", "VERIFIED": "Verified"},
        "disputed": "sources disagree",
        "model": "Model", "part": "Suspected part", "conf": "Confidence",
        "hex_title": "iPhone panic code {c}: which part to check",
        "hex_desc": "SMC sensor array {c} points to different parts on different iPhones. Lookup by model with confidence levels and safe checks.",
        "hex_intro": "<code>{c}</code> is a value from the <code>S.sensor array</code> line of an SMC PANIC. The same code can point to different parts on different models, so confirm the exact model before replacing anything.",
        "table_h": "{c} by model",
        "combo": "The value in a log can be several bits added together. For example <code>0x300000</code> contains <code>0x100000</code> and <code>0x200000</code>, and on some models that combination has its own meaning.",
        "checks_h": "What to check first",
        "sensor_title": "Missing sensor {c} in an iPhone panic log: causes and checks",
        "sensor_desc": "The log says Missing sensor(s): {c} and the iPhone restarts about every 3 minutes. Suspected part and safe checks.",
        "sensor_intro": "<code>Missing sensor(s): {c}</code> is common on iPhone 7 to iPhone 12 and SE 2. The <code>thermalmonitord</code> process cannot read the sensor, so the phone restarts.",
        "dog_title": "thermalmonitord panic: iPhone restarts every 3 minutes",
        "dog_desc": "'No successful checkins from thermalmonitord' usually means a sensor stopped answering. Lookup for prs0, mic1, mic2, TG0B and other sensors.",
        "dog_intro": "<code>no successful checkins from thermalmonitord in 180 seconds</code> means the temperature monitor got stuck, usually because a sensor did not answer. Look for the <code>Missing sensor(s)</code> line just below it to see which one.",
        "dog_table": "Missing sensors and related parts", "key": "Sensor",
        "sources": "References",
        "note": "These are suggestions to check, not a conclusion. Measure or test with a known-good part before replacing anything, and leave board work until the peripheral flexes are ruled out.",
        "cta_h": "Have the panic-full file?", "cta_p": "SoiPanic reads the whole log, detects the model and decodes it for that exact iPhone, on the device. 3 free analyses a day.",
        "idx_title": "iPhone panic log codes by model", "idx_desc": "Common SMC sensor array codes and sensors in iPhone panic logs, with the suspected part and safe checks.",
        "idx_intro": "Pick the code that appears in the <code>panic-full</code> file.", "related": "Other codes",
    },
}

bundle = json.loads(BUNDLE.read_text(encoding="utf-8"))
groups = {g["id"]: g for g in bundle["device_groups"]}
sensors = {s["key"].lower(): s for s in bundle["missing_sensor_maps"]}


def code_entries(code):
    """(group, entry) for every model where this value has its own meaning"""
    value = int(code, 16)
    return [(groups[m["group"]], e) for m in bundle["sensor_array_maps"] for e in m["entries"] if int(e["value"], 16) == value]


def confidence(entry, lang):
    t = T[lang]
    text = t["confidence"][entry["confidence"]]
    return f"{text} ({t['disputed']})" if entry["disputed"] else text


def table(headers, rows):
    head = "".join(f"<th>{escape(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f'<div class="table-scroll"><table class="code-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def checks_html(entries, lang):
    """One list of checks per distinct part"""
    out, seen = [], set()
    for e in entries:
        part = e["component"][lang]
        if part in seen:
            continue
        seen.add(part)
        items = "".join(f"<li>{escape(c[lang])}</li>" for c in e["checks"])
        out.append(f"<h3>{escape(part)}</h3><p>{escape(e['role'][lang])}</p><ol>{items}</ol>")
    return "".join(out)


def sources_html(entries, lang):
    keys = [k for k in SOURCES if any(k in e["sources"] for e in entries)]
    items = "".join(
        f'<li><a href="{url}" rel="noopener">{escape(name)}</a></li>' if url else f"<li>{escape(name)}</li>"
        for name, url in (SOURCES[k] for k in keys))
    return f"<h2>{T[lang]['sources']}</h2><ul>{items}</ul>"


def page(lang, slug, title, desc, body):
    t, other = T[lang], "en" if lang == "vi" else "vi"
    name = "" if slug == "index" else f"{slug}.html"
    url = f"{SITE}/{DIRS[lang]}/{name}"
    alternates = "".join(f'  <link rel="alternate" hreflang="{l}" href="{SITE}/{d}/{name}">\n' for l, d in DIRS.items())
    html = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(title)} | SoiPanic</title>
  <meta name="description" content="{escape(desc)}">
  <meta name="apple-itunes-app" content="app-id=6824146332">
  <link rel="canonical" href="{url}">
{alternates}  <meta property="og:type" content="article">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(desc)}">
  <meta property="og:image" content="{SITE}/assets/app_icon.png">
  <meta name="theme-color" content="#EEF1F1">
  <link rel="icon" type="image/svg+xml" href="../assets/favicon.svg">
  <link rel="apple-touch-icon" href="../assets/web/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../css/style.css">
</head>
<body>
  <header class="site-header">
    <div class="wrap bar">
      <a href="../index.html" class="brand">
        <img src="../assets/web/icon-128.png" alt="" width="32" height="32">
        <span>SoiPanic</span>
      </a>
      <nav class="code-nav">
        <a href="./">{t['index']}</a>
        <a href="../{DIRS[other]}/{name}" hreflang="{other}">{t['other']}</a>
      </nav>
    </div>
  </header>

  <main id="main" class="doc">
    <h1>{escape(title)}</h1>
{body}
    <p class="code-note">{t['note']}</p>
    <div class="code-cta">
      <h2>{t['cta_h']}</h2>
      <p>{t['cta_p']}</p>
      <a class="store-link" href="{STORE}">{t['store']}</a>
    </div>
  </main>

  <footer class="site-footer">
    <div class="wrap foot">
      <p>© 2026 SoiPanic</p>
      <nav>
        <a href="../index.html">{t['home']}</a>
        <a href="../support.html">{t['support']}</a>
        <a href="../privacy.html">{t['privacy']}</a>
      </nav>
    </div>
  </footer>
</body>
</html>
"""
    folder = ROOT / DIRS[lang]
    folder.mkdir(exist_ok=True)
    (folder / (name or "index.html")).write_text(html, encoding="utf-8")
    return url


def related(lang, current):
    links = "".join(f'<li><a href="{s}.html"><code>{s}</code></a></li>' for s in HEX_CODES + SENSORS + [WATCHDOG] if s != current)
    return f"<h2>{T[lang]['related']}</h2><ul class=\"code-links\">{links}</ul>"


def build_pages():
    urls = []
    for lang, t in T.items():
        for code in HEX_CODES:
            found = code_entries(code)
            entries = [e for _, e in found]
            rows = [(escape(g["name"][lang]), escape(e["component"][lang]), escape(confidence(e, lang))) for g, e in found]
            body = (f"<p>{t['hex_intro'].format(c=code)}</p><h2>{t['table_h'].format(c=code)}</h2>"
                    + table([t["model"], t["part"], t["conf"]], rows) + f"<p>{t['combo']}</p>"
                    + f"<h2>{t['checks_h']}</h2>" + checks_html(entries, lang) + sources_html(entries, lang) + related(lang, code))
            urls.append(page(lang, code, t["hex_title"].format(c=code), t["hex_desc"].format(c=code), body))
        for key in SENSORS:
            e = sensors[key]
            shown = "TG0B" if key == "tg0b" else key
            rows = [(f"<code>{shown}</code>", escape(e["component"][lang]), escape(confidence(e, lang)))]
            body = (f"<p>{t['sensor_intro'].format(c=shown)}</p>" + table([t["key"], t["part"], t["conf"]], rows)
                    + f"<h2>{t['checks_h']}</h2>" + checks_html([e], lang) + sources_html([e], lang) + related(lang, key))
            urls.append(page(lang, key, t["sensor_title"].format(c=shown), t["sensor_desc"].format(c=shown), body))
        entries = list(sensors.values())
        rows = [(f"<code>{escape(e['key'])}</code>", escape(e["component"][lang]), escape(confidence(e, lang))) for e in entries]
        body = (f"<p>{t['dog_intro']}</p><h2>{t['dog_table']}</h2>" + table([t["key"], t["part"], t["conf"]], rows)
                + sources_html(entries, lang) + related(lang, WATCHDOG))
        urls.append(page(lang, WATCHDOG, t["dog_title"], t["dog_desc"], body))
        links = "".join(f'<li><a href="{s}.html"><code>{s}</code></a></li>' for s in HEX_CODES + SENSORS + [WATCHDOG])
        urls.append(page(lang, "index", t["idx_title"], t["idx_desc"], f'<p>{t["idx_intro"]}</p><ul class="code-links">{links}</ul>'))
    return urls


def build_demo():
    """Results for the three sample logs on the landing page, taken from the same data as the app"""
    def smc(group, code):
        return next(e for g, e in code_entries(code) if g["id"] == group)
    picks = {"sample1": smc("iphone14pro", "0x80000"), "sample2": smc("iphone15pro", "0x400000"), "sample3": sensors["prs0"]}
    levels = {"vi": T["vi"]["confidence"], "en": T["en"]["confidence"],
              "ja": {"HIGH": "高い", "MEDIUM": "中", "LOW": "低い"}, "ko": {"HIGH": "높음", "MEDIUM": "보통", "LOW": "낮음"}}
    labels = {"vi": "Độ tin cậy", "en": "Confidence", "ja": "信頼度", "ko": "신뢰도"}
    data = {key: {lang: {"suspect": e["component"][lang], "confidence": f"{labels[lang]}: {levels[lang][e['confidence']]}", "reason": e["role"][lang],
                         "checks": [c[lang] for c in e["checks"]]} for lang in levels} for key, e in picks.items()}
    (ROOT / "js/demo-data.js").write_text(
        "// Generated by tools/build_site.py from the app's rule bundle. Do not edit.\n"
        f"window.SOIPANIC_DEMO = {json.dumps(data, ensure_ascii=False, indent=1)};\n", encoding="utf-8")


def build_sitemap(urls):
    everything = [f"{SITE}/", f"{SITE}/support.html", f"{SITE}/privacy.html"] + urls
    body = "".join(f"  <url><loc>{u}</loc></url>\n" for u in everything)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n', encoding="utf-8")


pages = build_pages()
build_demo()
build_sitemap(pages)
print(f"{len(pages)} pages from bundle {bundle['bundle_version']}")
