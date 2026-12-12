"""Bot katalogidan (faqat o'qish) saytning katalog.json va img/katalog/ fayllarini yangilaydi.

Ishga tushirish: KATALOG_URL=<bot API manzili> python tools/katalog_yangilash.py   (pip install pillow)
Narxlar saytga umuman yozilmaydi: katalog.json'ga faqat nom, bo'lim va rasm tushadi.
"""
import hashlib, io, json, os, re, urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT, IMG = ROOT / "katalog.json", ROOT / "img" / "katalog"


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def title(s):
    return re.sub(r"^[^\w]+", "", s)  # bo'lim boshidagi emoji olib tashlanadi


def build(uz, ru, old_count):
    """Bot javoblaridan sayt katalogini yasaydi: ({cats, items}, {kalit: rasm yo'li})."""
    ru_title = {c["key"]: c["title"] for c in ru["cats"]}
    goods = [p for p in uz["items"] if not p["chair"]]  # kreslolar saytda alohida bo'limda
    # Google Sheets ochilmasa bot faqat zaxira kreslolarni beradi: saytdagi katalog o'chib ketmasin
    if not goods or len(goods) < old_count / 2:
        raise SystemExit(f"To'xtatildi: botdan {len(goods)} ta mahsulot keldi, saytda {old_count} ta bor.")
    keys = [c["key"] for c in uz["cats"] if any(p["cat"] == c["key"] for p in goods)]
    items, photos = [], {}
    for p in goods:
        key = hashlib.md5(p["name"].encode()).hexdigest()[:8]  # botdagi product_key() bilan bir xil bo'lishi shart
        items.append({"key": key, "name": p["name"], "cat": keys.index(p["cat"]), "photo": bool(p["photo"])})
        if p["photo"]:
            photos[key] = p["photo"]
    return {"cats": [{"uz": title(k), "ru": title(ru_title[k])} for k in keys], "items": items}, photos


def main():
    base = os.environ["KATALOG_URL"].rstrip("/") + "/"
    old = len(json.loads(OUT.read_text("utf-8"))["items"]) if OUT.exists() else 0
    data, photos = build(json.loads(get(base + "api/catalog")), json.loads(get(base + "api/catalog?lang=ru")), old)
    ready = {}
    for key, src in photos.items():
        im = Image.open(io.BytesIO(get(src if src.startswith("http") else base + src))).convert("RGB")
        im.thumbnail((640, 640))
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=80)
        ready[f"{key}.webp"] = buf.getvalue()
    # Hammasi muvaffaqiyatli yuklangandan keyingina yoziladi
    IMG.mkdir(parents=True, exist_ok=True)
    for f in IMG.glob("*.webp"):
        if f.name not in ready:
            f.unlink()
    for name, body in ready.items():
        (IMG / name).write_bytes(body)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n")
    print(f"{len(data['items'])} ta mahsulot, {len(ready)} ta rasm, {len(data['cats'])} ta bo'lim")


if __name__ == "__main__":
    main()
