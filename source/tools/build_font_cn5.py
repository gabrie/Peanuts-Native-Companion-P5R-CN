#!/usr/bin/env python3
import json, re, struct
from PIL import Image, ImageDraw, ImageFont

# decode-table chars + glyph index (for pasting game bitmaps when Noto lacks a char)
hdr = open("/opt/peanuts-work/p5r-cn5-src/native/modules/p5r_sc_glyphs.h").read()
char_index = {}
for idx, hexs in re.findall(r'\{(\d+),"((?:\\x[0-9a-f]{2})+)"\}', hdr):
    ch = bytes(int(h, 16) for h in re.findall(r"\\x([0-9a-f]{2})", hexs)).decode("utf-8")
    char_index[ch] = int(idx)
hanzi_hex = "".join(re.findall(r'"((?:\\x[0-9a-f]{2})+)"', hdr.split("kScHanzi[] =")[1]))
hanzi = bytes(int(h, 16) for h in re.findall(r"\\x([0-9a-f]{2})", hanzi_hex)).decode("utf-8")
for i, ch in enumerate(hanzi):
    char_index[ch] = 749 + i
print("decode chars:", len(char_index), "hanzi:", len(hanzi))

chars = set(chr(c) for c in range(0x20, 0x7F))
chars |= set("，。！？、；：「」『』（）【】《》…—·～％＋－＝／＼｜＠＃＄＆＊")
chars |= set(char_index)
m = json.load(open("/tmp/p5r-cn4/dualscreen/manifest.json"))
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("text", "title") and isinstance(v, str):
                chars.update(v)
            else:
                walk(v)
    elif isinstance(o, list):
        for x in o:
            walk(x)
walk(m)
for hi in range(0xB0, 0xF8):
    for lo in range(0xA1, 0xFF):
        try:
            chars.add(bytes([hi, lo]).decode("gb2312"))
        except Exception:
            pass
chars = sorted(c for c in chars if ord(c) >= 0x20 and c not in "\n\r\t")
print("charset:", len(chars))

CAP, CELL, COLS = 36, 44, 64
rows = (len(chars) + COLS - 1) // COLS
W, H = COLS * CELL, rows * CELL + 2
atlas = Image.new("RGBA", (W, H), (255, 255, 255, 0))
draw = ImageDraw.Draw(atlas)
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 34, index=2)
game = Image.open("/tmp/scfont_atlas.png").split()[-1]

def mask_of(ch):
    tmp = Image.new("L", (CELL, CELL), 0)
    ImageDraw.Draw(tmp).text((3, 3), ch, font=font, fill=255)
    return tmp.point(lambda a: 255 if a > 110 else 0)

notdef = mask_of("\uffff").tobytes()
records, pasted, missing = {}, [], []
for i, ch in enumerate(chars):
    gx, gy = (i % COLS) * CELL, (i // COLS) * CELL
    tmp = mask_of(ch)
    if tmp.tobytes() == notdef and ch in char_index:
        gi = char_index[ch]
        glyph = game.crop(((gi % 16) * 48, (gi // 16) * 48, (gi % 16) * 48 + 48, (gi // 16) * 48 + 48))
        glyph = glyph.resize((CELL, CELL), Image.LANCZOS).point(lambda a: 255 if a > 110 else 0)
        tmp = glyph
        pasted.append(ch)
    if ch == "_":
        ImageDraw.Draw(tmp).rectangle([3, 36, 22, 39], fill=255)
    bbox = tmp.getbbox()
    adv = int(round(draw.textlength(ch, font=font))) or CELL - 4
    if ord(ch) >= 0xE000:
        adv = 34
    if ch == " " or bbox is None:
        records[ord(ch)] = (0, H - 1, 1, 1, 0, 0, 14 if ch == " " else adv)
        if ch != " ":
            missing.append(ch)
        continue
    x0, y0, x1, y1 = bbox
    cell = Image.new("RGBA", (CELL, CELL), (255, 255, 255, 0))
    cell.putalpha(tmp)
    atlas.paste(cell, (gx, gy))
    records[ord(ch)] = (gx + x0, gy + y0, x1 - x0, y1 - y0, x0 - 3, 37 - y0, adv)

atlas.save("/tmp/p5r_cn5.png", optimize=True)
max_cp = max(records)
count = max_cp - 0x20 + 2
hdrb = bytearray(0x60)
hdrb[0:4] = b"MFNT"
struct.pack_into("<I", hdrb, 0x1C, CAP)
struct.pack_into("<I", hdrb, 0x20, count)
struct.pack_into("<I", hdrb, 0x28, 0x60)
body = bytearray()
body += struct.pack("<HHHHhhH", 0, H - 1, 1, 1, 0, 0, 20)
for cp in range(0x20, max_cp + 1):
    body += struct.pack("<HHHHhhH", *records.get(cp, (0, H - 1, 1, 1, 0, 0, 20)))
open("/tmp/p5r_cn5.mfnt", "wb").write(hdrb + body)
print("mfnt records:", count, "atlas:", W, H)
print("pasted from game glyphs:", "".join(pasted))
print("missing (blank):", "".join(missing))
json.dump(chars, open("/tmp/cn5_charset.json", "w"), ensure_ascii=False)
