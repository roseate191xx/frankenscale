"""Collects the licences that must travel with the packages into resources/licenses.
Usage: licenses.py <prepared app with node_modules> <engine source>
"""
import json, pathlib, shutil, sys

here = pathlib.Path(__file__).resolve().parent.parent
app, engine = (pathlib.Path(a).resolve() for a in sys.argv[1:])
out = app / "resources/licenses"
shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
n, w = engine / "src/ncnn", engine / "src/libwebp"
for src, name in ((app / "LICENSE", "AGPL-3.0.txt"), (app / "MODIFICATIONS.txt", "MODIFICATIONS.txt"), (here / "MODELS.md", "MODELS.md"),
                  (app / "Real-ESRGAN_LICENSE.txt", "Real-ESRGAN.txt"), (here / "licenses/Real-ESRGAN-ncnn-vulkan.txt", "Real-ESRGAN-ncnn-vulkan.txt"),
                  (here / "licenses/CC-BY-4.0.txt", "CC-BY-4.0.txt"), (here / "licenses/Poppins-OFL.txt", "Poppins-OFL.txt"),
                  (n / "LICENSE.txt", "ncnn.txt"), (n / "glslang/LICENSE.txt", "glslang.txt"), (w / "COPYING", "libwebp.txt"), (w / "PATENTS", "libwebp-PATENTS.txt")):
    shutil.copy(src, out / name)
stb = (engine / "src/stb_image.h").read_text(errors="replace")
(out / "stb.txt").write_text("stb_image, stb_image_write and stb_image_resize2, by Sean Barrett, Jeff Roberts and others\n\n" + stb[stb.rindex("This software is available under 2 licenses"):].rstrip().removesuffix("*/"))

# Every npm part that can end up in the app (not the build tools).
lock = json.loads((app / "package-lock.json").read_text())["packages"]
parts, bare = [], []
for path, info in sorted(lock.items()):
    root = app / path
    if not path or info.get("dev") or not root.is_dir(): continue
    p = json.loads((root / "package.json").read_text())
    lic = p.get("license") or p.get("licenses") or info.get("license")
    if not lic: sys.exit(f"{path} states no licence")
    if isinstance(lic, (dict, list)): lic = json.dumps(lic)
    texts = [f for f in sorted(root.iterdir()) if f.is_file() and f.name.upper().startswith(("LICEN", "COPYING", "NOTICE", "UNLICENSE"))]
    if not texts: bare.append(f"{p['name']} ({lic})")
    a = p.get("author") or ""; a = a if isinstance(a, str) else a.get("name", "")
    parts.append("=" * 72 + f"\n{p['name']} {p.get('version', '')} - {lic}\n{a}\n" + "".join(f"\n{t.read_text(errors='replace')}\n" for t in texts))
if len(parts) < 50: sys.exit("too few npm parts found")
(out / "NPM-PACKAGES.txt").write_text("JavaScript parts the app is built from. Some are only used while building.\n"
    + "These publish no licence file; their stated licence applies: " + ", ".join(bare) + "\n\n" + "\n".join(parts))
kinds = {}
for x in parts: k = x.split("\n")[1].rsplit(" - ", 1)[1]; kinds[k] = kinds.get(k, 0) + 1
print(f"{len(parts)} npm parts:", kinds)
