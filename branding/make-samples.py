"""Makes the before/after pictures for the model list. Run again only if a model changes.

Photo: "KSC-2009-2851", a roseate spoonbill at Kennedy Space Center, credit NASA.
NASA's pictures are not under copyright in the United States. The drawing is this project's own icon.
Usage: make-samples.py <KSC-2009-2851 large jpg> <upscayl-bin> <models folder>
"""
import pathlib, subprocess, sys, tempfile
from PIL import Image
photo, engine, models = sys.argv[1:]
here = pathlib.Path(__file__).parent
tmp = pathlib.Path(tempfile.mkdtemp())
im = Image.open(photo).convert("RGB")
im.crop((600, 250, 1240, 890)).resize((160, 160), Image.LANCZOS).save(tmp / "photo.png")
icon = Image.open(here / "1024x1024.png"); flat = Image.new("RGB", icon.size, "#cfd8dc"); flat.paste(icon, (0, 0), icon)
flat.resize((96, 96), Image.LANCZOS).save(tmp / "drawing.png")
for model, src in (("upscayl-standard-4x", "photo"), ("upscayl-lite-4x", "photo"), ("high-fidelity-4x", "photo"), ("digital-art-4x", "drawing")):
    out = here / "samples" / model; out.mkdir(parents=True, exist_ok=True)
    subprocess.run([engine, "-i", tmp / f"{src}.png", "-o", tmp / "out.png", "-m", models, "-n", model, "-f", "png"], check=True, stderr=subprocess.DEVNULL)
    a = Image.open(tmp / "out.png").convert("RGB"); b = Image.open(tmp / f"{src}.png")
    b.resize(a.size, Image.BILINEAR).save(out / "before.webp", quality=88)
    a.save(out / "after.webp", quality=88)
