#!/usr/bin/env python3
import hashlib, json, re, struct, zipfile
OUT = "/opt/peanuts-work/Persona5RoyalDS-1.1.1-official-lite-asia3-cn5.dsmod.zip"
z = zipfile.ZipFile(OUT)
names = z.namelist()
print("files:", names)
pkg = json.loads(z.read("package.json"))
m = json.loads(z.read("dualscreen/manifest.json"))
art = z.read("dualscreen/p5r_art.rec").decode()
print("title_id", pkg["title_id"], m["title_id"], "version", pkg["version"], "min_runtime", pkg["min_runtime"])
print("build_ids", pkg["module"]["build_ids"], m["module"]["build_ids"])
print("canvas", m["canvas_w"], m["canvas_h"], m["canvas_wide"])
for plat in ("android-arm64-v8a", "linux-x86_64"):
    data = z.read(f"dualscreen/modules/{plat}/01004B10157F2000.so")
    h = hashlib.sha256(data).hexdigest()
    print(plat, len(data), "pin pkg ok", pkg["module"]["libraries"][plat]["sha256"] == h,
          "pin manifest ok", m["module"]["libraries"][plat]["sha256"] == h)
    for bad in (b"EN/", b"ALL_USEU", b"region_useu", b"CPK/EN.CPK", b"Change persona",
                b"Use item", b"Waiting for gameplay", b"TOWN / LIVE", b"cannot be used here",
                b"not equipped", b"Early Morning", b"01005CA01580E000"):
        if bad in data:
            print("  SO BAD STRING", plat, bad)
    for good in ("清晨".encode(), "等待进入游戏".encode(), "更换面具".encode(),
                 b"SC/BATTLE/TABLE/NAME.TBL", b"CPK/ALL_ASIA.CPK", b"region_asia"):
        if good not in data:
            print("  SO MISSING STRING", plat, good)
print("manifest EN/ count", json.dumps(m).count("EN/"), "art EN/ count", art.count("EN/"))
# art.rec paths vs ALL_ASIA toc
toc = set()
for line in open("/tmp/all_asia_toc.tsv"):
    toc.add(line.split("\t")[0].upper())
paths = sorted(set(re.findall(r"(?:SC|BASE)/[A-Z0-9_./-]+", art)))
missing = [p for p in paths if p.upper() not in toc]
print("art paths:", len(paths), "missing in ALL_ASIA:", missing)
# manifest English residue in text/title
texts = []
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("text", "title") and isinstance(v, str) and v:
                texts.append(v)
            else:
                walk(v)
    elif isinstance(o, list):
        for x in o:
            walk(x)
walk(m)
eng = sorted(set(t for t in texts if re.search(r"[A-Za-z]{3,}", t)))
print("manifest text/title with English words:", len(eng))
for t in eng:
    print("  ENG:", t)
# font coverage
mfnt = z.read("dualscreen/p5r_cn.mfnt")
count = struct.unpack_from("<I", mfnt, 0x20)[0]
def blank(cp):
    if cp < 0x20 or cp - 0x20 + 1 >= count:
        return True
    off = 0x60 + 14 + (cp - 0x20) * 14
    x, y, w, h, bx, by, adv = struct.unpack_from("<HHHHhhH", mfnt, off)
    return w <= 1 and h <= 1
charset = json.load(open("/tmp/cn5_charset.json"))
miss = [c for c in charset if c != " " and blank(ord(c))]
print("font charset", len(charset), "blank:", "".join(miss))
man_chars = set("".join(texts))
miss2 = [c for c in man_chars if c not in " \n" and blank(ord(c))]
print("manifest chars blank in font:", "".join(miss2))
w = m["pages"][0]["widgets"]
print("waiting line1", w[2]["text"], w[2]["text_scale"], w[2]["rect"])
print("waiting line2", w[3]["text"], w[3]["text_scale"], w[3]["rect"])
print("zip sha256", hashlib.sha256(open(OUT, "rb").read()).hexdigest())
