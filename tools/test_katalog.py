"""python tools/test_katalog.py"""
from katalog_yangilash import build

P = {"price": "9 $", "approx": "1 so'm", "info": "x"}
uz = {"cats": [{"key": "🦷 Kreslolar"}, {"key": "🧱 Sementlar"}], "items": [
    {"name": "HAGER H5", "cat": "🦷 Kreslolar", "chair": True, "photo": "img/0", **P},
    {"name": "XtraLute", "cat": "🧱 Sementlar", "chair": False, "photo": "img/1", **P},
    {"name": "Rasmsiz", "cat": "🧱 Sementlar", "chair": False, "photo": "", **P}]}
ru = {"cats": [{"key": "🦷 Kreslolar", "title": "🦷 Кресла"}, {"key": "🧱 Sementlar", "title": "🧱 Цементы"}]}

data, photos = build(uz, ru, 2)
assert data["cats"] == [{"uz": "Sementlar", "ru": "Цементы"}]
assert [i["name"] for i in data["items"]] == ["XtraLute", "Rasmsiz"]
assert all(set(i) == {"key", "name", "cat", "photo"} for i in data["items"])  # narx sizib chiqmaydi
assert list(photos.values()) == ["img/1"]
for items, old in ((uz["items"][:1], 0), (uz["items"], 100)):  # bo'sh yoki keskin kamaygan katalog
    try:
        build({**uz, "items": items}, ru, old)
    except SystemExit:
        continue
    raise AssertionError("to'xtashi kerak edi")
print("ok")
