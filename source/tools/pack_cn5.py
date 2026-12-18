#!/usr/bin/env python3
import hashlib, json, os, shutil, zipfile
SRC = "/tmp/p5r-cn4"
DST = "/tmp/p5r-cn5"
OUT = "/opt/peanuts-work/Persona5RoyalDS-1.1.1-official-lite-asia3-cn5.dsmod.zip"
if os.path.exists(DST):
    shutil.rmtree(DST)
shutil.copytree(SRC, DST)
shutil.copy("/tmp/p5r-cn5-so/android.so", DST + "/dualscreen/modules/android-arm64-v8a/01004B10157F2000.so")
shutil.copy("/tmp/p5r-cn5-so/linux.so", DST + "/dualscreen/modules/linux-x86_64/01004B10157F2000.so")
shutil.copy("/tmp/p5r_cn5.mfnt", DST + "/dualscreen/p5r_cn.mfnt")
shutil.copy("/tmp/p5r_cn5.png", DST + "/dualscreen/p5r_cn.png")
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
pins = {
    "android-arm64-v8a": sha(DST + "/dualscreen/modules/android-arm64-v8a/01004B10157F2000.so"),
    "linux-x86_64": sha(DST + "/dualscreen/modules/linux-x86_64/01004B10157F2000.so"),
}
print("pins", pins)
pkg = json.load(open(DST + "/package.json"))
for k, v in pins.items():
    pkg["module"]["libraries"][k]["sha256"] = v
json.dump(pkg, open(DST + "/package.json", "w"), ensure_ascii=False, indent=2)
m = json.load(open(DST + "/dualscreen/manifest.json"))
for k, v in pins.items():
    m["module"]["libraries"][k]["sha256"] = v
# waiting page: bigger loading lines, centered
w = m["pages"][0]["widgets"]
assert w[2]["text"] == "你的心，我来偷了" and w[3]["text"] == "一场华丽的盗窃，正在酝酿……"
w[2]["text_scale"] = 7
w[2]["rect"] = [640, 468, 0, 50]
w[2]["rect_alt"] = [640, 468, 0, 50]
w[3]["text_scale"] = 5
w[3]["rect"] = [640, 532, 0, 36]
w[3]["rect_alt"] = [640, 532, 0, 36]
json.dump(m, open(DST + "/dualscreen/manifest.json", "w"), ensure_ascii=False, separators=(",", ":"))
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for root, dirs, files in os.walk(DST):
        for fn in sorted(files):
            p = os.path.join(root, fn)
            z.write(p, os.path.relpath(p, DST))
print(OUT, os.path.getsize(OUT), sha(OUT))
with zipfile.ZipFile(OUT) as z:
    print(z.namelist())
    print("zip test:", z.testzip())
