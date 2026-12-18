#!/usr/bin/env python3
import json, struct, zipfile, os
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTCollection

SRC = "/opt/peanuts-work/Persona5RoyalDS-1.1.1-official-lite-asia3.dsmod.zip"
OUT = "/opt/peanuts-work/Persona5RoyalDS-1.1.1-official-lite-asia3-cn.dsmod.zip"
WORK = "/tmp/p5r-cn-build"
os.makedirs(WORK + "/dualscreen", exist_ok=True)
T = json.load(open("/tmp/p5r_translations.json", encoding="utf-8"))

with zipfile.ZipFile(SRC) as z:
    names = z.namelist()
    manifest = json.loads(z.read("dualscreen/manifest.json"))
    others = {n: z.read(n) for n in names if n != "dualscreen/manifest.json"}

changed = 0
missing = set()
def walk(o):
    global changed
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if k in ("text", "title") and isinstance(v, str) and v:
                if v in T:
                    o[k] = T[v]
                    changed += 1
                elif any(c.isalpha() for c in v) and v not in ("BGM ", "EXP", "MAX", "L", "R", "???", "x"):
                    missing.add(v)
            else:
                walk(v)
    elif isinstance(o, list):
        for x in o:
            walk(x)
walk(manifest)
print("translated occurrences:", changed)
print("untranslated:", sorted(missing))
manifest["name"] = "Persona 5 Royal live companion CN"
manifest["font"] = "file:p5r_cn.mfnt"
manifest["font_atlas"] = "file:p5r_cn.png"

chars = set(chr(c) for c in range(0x20, 0x7F))
chars |= set("，。！？、；：「」『』（）【】《》…—·～％＋－＝／＼｜＠＃＄＆＊")
for s in T.values():
    chars |= set(s)
for hi in range(0xB0, 0xF8):
    for lo in range(0xA1, 0xFF):
        try:
            chars.add(bytes([hi, lo]).decode("gb2312"))
        except Exception:
            pass
chars = sorted(c for c in chars if ord(c) >= 0x20)
print("charset:", len(chars))

CAP = 36
CELL = 44
COLS = 64
rows = (len(chars) + COLS - 1) // COLS
W, H = COLS * CELL, rows * CELL + 2
atlas = Image.new("RGBA", (W, H), (255, 255, 255, 0))
draw = ImageDraw.Draw(atlas)
font_path = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
ttc = TTCollection(font_path)
sc_index = 0
for i, f in enumerate(ttc.fonts):
    name = f["name"].getDebugName(1) or ""
    if "SC" in name and "Mono" not in name:
        sc_index = i
        break
print("font face:", sc_index, ttc.fonts[sc_index]["name"].getDebugName(1))
font = ImageFont.truetype(font_path, 34, index=sc_index)

records = {}
for i, ch in enumerate(chars):
    gx, gy = (i % COLS) * CELL, (i // COLS) * CELL
    tmp = Image.new("L", (CELL, CELL), 0)
    td = ImageDraw.Draw(tmp)
    td.text((3, 3), ch, font=font, fill=255)
    tmp = tmp.point(lambda a: 255 if a > 110 else 0)
    bbox = tmp.getbbox()
    adv = int(round(draw.textlength(ch, font=font))) or CELL - 4
    if ch == " " or bbox is None:
        records[ord(ch)] = (0, H - 1, 1, 1, 0, 0, 14 if ch == " " else adv)
        continue
    x0, y0, x1, y1 = bbox
    cell = Image.new("RGBA", (CELL, CELL), (255, 255, 255, 0))
    cell.putalpha(tmp)
    atlas.paste(cell, (gx, gy))
    records[ord(ch)] = (gx + x0, gy + y0, x1 - x0, y1 - y0, x0 - 3, 37 - y0, adv)

atlas.save(WORK + "/dualscreen/p5r_cn.png", optimize=True)
max_cp = max(records)
count = max_cp - 0x20 + 2
hdr = bytearray(0x60)
hdr[0:4] = b"MFNT"
struct.pack_into("<I", hdr, 0x1C, CAP)
struct.pack_into("<I", hdr, 0x20, count)
struct.pack_into("<I", hdr, 0x28, 0x60)
body = bytearray()
body += struct.pack("<HHHHhhH", 0, H - 1, 1, 1, 0, 0, 20)
for cp in range(0x20, max_cp + 1):
    r = records.get(cp, (0, H - 1, 1, 1, 0, 0, 20))
    body += struct.pack("<HHHHhhH", *r)
open(WORK + "/dualscreen/p5r_cn.mfnt", "wb").write(hdr + body)
print("mfnt records:", count, "atlas:", W, H)

manifest_bytes = json.dumps(manifest, ensure_ascii=False, separators=(",", ":")).encode()
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.writestr("dualscreen/manifest.json", manifest_bytes)
    for n, data in others.items():
        z.writestr(n, data)
    z.write(WORK + "/dualscreen/p5r_cn.mfnt", "dualscreen/p5r_cn.mfnt")
    z.write(WORK + "/dualscreen/p5r_cn.png", "dualscreen/p5r_cn.png")
print("out:", OUT, os.path.getsize(OUT))
with zipfile.ZipFile(OUT) as z:
    print(z.namelist())
    print("zip test:", z.testzip())
