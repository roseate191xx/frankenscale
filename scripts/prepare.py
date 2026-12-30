"""Turns a clean checkout of Upscayl into the source of this build.

Every rule must match something. If upstream moves things, this stops instead
of quietly leaving a change out.
Usage: prepare.py <upscayl checkout>
"""
import datetime, json, pathlib, re, shutil, sys

root = pathlib.Path(__file__).resolve().parent.parent
app = pathlib.Path(sys.argv[1]).resolve()
b = json.loads((root / "build.json").read_text())
NAME, ID, REPO = b["name"], b["id"], f"https://github.com/{b['repo']}"
changed, removed, added = set(), set(), set()

def sub(name, *pairs):
    p = app / name; s = p.read_text()
    for old, new in pairs:
        if s.count(old) < 1: sys.exit(f"{name}: cannot find {old!r}")
        s = s.replace(old, new)
    p.write_text(s); changed.add(name)

def cut(name, start, end, new=""):
    """Replaces from the first `start` up to and including the next `end`."""
    p = app / name; s = p.read_text(); i = s.index(start); j = s.index(end, i) + len(end)
    p.write_text(s[:i] + new + s[j:]); changed.add(name)

def drop(name):
    p = app / name
    for f in ([p] if p.is_file() else [f for f in p.rglob("*") if f.is_file()]): removed.add(str(f.relative_to(app)))
    shutil.rmtree(p) if p.is_dir() else p.unlink()

def put(src, name):
    p = app / name; (changed if p.exists() or name in removed else added).add(name); removed.discard(name)
    p.parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, p)

R, C = "renderer/", "renderer/components/"

# 1. Things that contact, advertise or collect for Upscayl's own services.
for f in ("firebase.ts", "atoms/news-atom.ts", "components/news-modal.tsx", "components/upscayl-cloud-modal.tsx",
          "components/posthog-provider-wrapper.tsx", "components/sidebar/settings-tab/donate-button.tsx",
          "components/sidebar/settings-tab/auto-update-toggle.tsx", "components/sidebar/settings-tab/enable-contributions-toggle.tsx"):
    drop(R + f)
drop("electron/commands/auto-update.ts")
sub("electron/index.ts", ('import { autoUpdater } from "electron-updater";\n', ""), ('import autoUpdate from "./commands/auto-update";\n', ""),
    ('\nif (!FEATURE_FLAGS.APP_STORE_BUILD) {\n  autoUpdater.on("update-downloaded", autoUpdate);\n}\n', ""))
# The spelling checker would download a dictionary from Google at the first start.
# Switching it off comes too late to stop that, so its address is made unusable too.
sub("electron/index.ts", ('import { app, ipcMain, protocol } from "electron";', 'import { app, ipcMain, protocol, session } from "electron";'),
    ('app.on("ready", async () => {\n', 'app.on("ready", async () => {\n  session.defaultSession.setSpellCheckerDictionaryDownloadURL("file:///none/");\n  session.defaultSession.setSpellCheckerEnabled(false);\n'))
sub("electron/main-window.ts", ('import { autoUpdater } from "electron-updater";\n', ""),
    ("      webSecurity: false,\n", "      webSecurity: false,\n      spellcheck: false,\n"))
cut("electron/main-window.ts", "  if (!electronIsDev) {\n    console.log(\"🚀 Checking for updates\");", "\n  }\n\n")
sub(R + "pages/_app.tsx", ('import PostHogProviderWrapper from "@/components/posthog-provider-wrapper";\n', ""),
    ("        <PostHogProviderWrapper>\n", ""), ("        </PostHogProviderWrapper>\n", ""), ("<title>Upscayl</title>", f"<title>{NAME}</title>"))
D = C + "sidebar/upscayl-tab/select-model-dialog.tsx"
sub(D, ('import posthog from "posthog-js";\n', "")); cut(D, '\n    posthog.capture("model_selected"', "});\n")
S = C + "sidebar/index.tsx"
sub(S, ("  dontShowCloudModalAtom,\n", ""), ('import { NewsModal } from "../news-modal";\n', ""), ("        <NewsModal />\n\n", ""),
    ("  const [showCloudModal, setShowCloudModal] = useState(false);\n", ""), ("  const setDontShowCloudModal = useSetAtom(dontShowCloudModalAtom);\n", ""),
    ("            show={showCloudModal}\n            setShow={setShowCloudModal}\n            setDontShowCloudModal={setDontShowCloudModal}\n", ""))
T = C + "sidebar/settings-tab/index.tsx"
sub(T, ('import { DonateButton } from "./donate-button";\n', ""), ('import { UpscaylCloudModal } from "@/components/upscayl-cloud-modal";\n', ""),
    ('import EnableContributionToggle from "./enable-contributions-toggle";\nimport AutoUpdateToggle from "./auto-update-toggle";\n', ""),
    ("  show: boolean;\n  setShow: React.Dispatch<React.SetStateAction<boolean>>;\n  setDontShowCloudModal: React.Dispatch<React.SetStateAction<boolean>>;\n", ""),
    ("  show,\n  setShow,\n  setDontShowCloudModal,\n", ""), ("        {!FEATURE_FLAGS.APP_STORE_BUILD && <DonateButton />}\n", ""),
    ("      <AutoUpdateToggle />\n      <EnableContributionToggle />\n", ""), ('href="https://docs.upscayl.org/"', f'href="{REPO}/issues"'))
cut(T, "  const sendToTermbin = async", "\n  };\n\n")
cut(T, "  const upscaylVersion = navigator", ")[1];\n\n")
cut(T, "        {FEATURE_FLAGS.APP_STORE_BUILD && (\n          <button", "          </button>\n        )}\n")
cut(T, "      {FEATURE_FLAGS.SHOW_UPSCAYL_CLOUD_INFO && (", "        </>\n      )}\n\n")
sub(T, ('import { FEATURE_FLAGS } from "@common/feature-flags";\n', ""))
O = C + "main-content/onboarding-dialog.tsx"
cut(O, '          {\n            type: "switch",\n            label: t("SETTINGS.AUTO_UPDATE.TITLE")', "          },\n")
cut(O, '          {\n            type: "switch",\n            label: t("SETTINGS.ENABLE_CONTRIBUTION.TITLE")', "          },\n")
cut(O, '      {\n        type: "info",\n        title: t("ONBOARDING_DIALOG.STEP_3.TITLE")', "          },\n        ],\n      },\n")  # a video on YouTube
cut(O, '                data-tooltip-id="tooltip"\n', "                }\n")
cut(O, '                {option.type === "switch" && (', "                )}\n")
cut(O, '                {option.type === "video" && (', "                )}\n")
cut(O, "  const [autoUpdate, setAutoUpdate]", "enableContributionAtom,\n  );\n")
cut(O, "import {\n  autoUpdateAtom,", ";\n") if "import {\n  autoUpdateAtom," in (app / O).read_text() else sub(O, ("  autoUpdateAtom,\n  enableContributionAtom,\n", ""))
A = R + "atoms/user-settings-atom.ts"
cut(A, "export const autoUpdateAtom", ";\n"); cut(A, "export const enableContributionAtom", ");\n"); cut(A, "export const dontShowCloudModalAtom", ");\n")

# 2. Name, logo, links and pictures.
svg = (root / "branding/icon.svg").read_text().replace('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" {...rest}>').replace("stroke-width", "strokeWidth")
(app / C / "icons/upscayl-logo-svg.tsx").write_text('import React from "react";\n\nconst UpscaylSVGLogo = ({ ...rest }: any) => (\n' + svg + ");\n\nexport default UpscaylSVGLogo;\n")
changed.add(C + "icons/upscayl-logo-svg.tsx")
for f in ("icon-purple.png", "icon.png", "logo.svg", "Upscayl New Page.png", "model-comparison"):
    if (app / R / "public" / f).exists(): drop(R + "public/" + f)
for f in ("electron/build", "build", "resources/icons", "docs", "flatpak", "scripts/baboon.png", "scripts/baboon_upscaled.png", "scripts/test.py", "screen1.png",
          "1080p_banner.jpg", "1080p_explainer.jpg", "download.jpg", "to_upscale.jpeg", "upscayl.mp4", "ups", "COMPARISONS.MD", "README.md", "news.md", "models",
          "notarize.js", "mac-dev.json", "mas-dev.json", "mas.json", "update_upscayl_ncnn_binaries.sh", ".github", "resources/mac", "resources/win", "resources/linux"):
    if (app / f).exists(): drop(f)
for p in (app / "resources").glob("*.plist"): drop(f"resources/{p.name}")
for p in sorted((root / "branding").glob("*x*.png")): put(p, f"resources/icons/{p.name}")
put(root / "branding/512x512.png", "electron/build/icon.png")
for p in sorted((root / "branding/samples").glob("*/*.webp")): put(p, f"{R}public/model-comparison/{p.parent.name}/{p.name}")
sub(C + "header.tsx", ("https://github.com/upscayl/upscayl", REPO), ("text-3xl", "text-2xl"))
(app / C / "footer.tsx").write_text(f'''import React from "react";

// Upscayl's authors keep their credit; this build says plainly that it is not theirs.
function Footer() {{
  return (
    <div className="p-2 text-center text-xs text-base-content/50">
      <p>
        Unofficial, based on{{" "}}
        <a className="font-bold" href="https://github.com/upscayl/upscayl" target="_blank">
          Upscayl
        </a>{{" "}}
        by The Upscayl Team
      </p>
      <p>
        <a className="font-bold" href="{REPO}" target="_blank">
          Source code
        </a>
        , AGPL-3.0, no warranty
      </p>
    </div>
  );
}}

export default Footer;
'''); changed.add(C + "footer.tsx")
sub(C + "main-content/instructions-card.tsx", ("Upscayl v{version}", NAME + " v{version}"))
sub(C + "main-content/lens-view.tsx", ("Upscayl AI", NAME))
sub(C + "hooks/use-upscayl-version.ts", (r"/Upscayl\/", "/" + NAME + r"\/"))
sub(C + "sidebar/settings-tab/select-theme.tsx", ('label: "upscayl"', f'label: "{ID}"'))
sub("electron/commands/image-upscayl.ts", ('"_upscayl_"', f'"_{ID}_"'), ('"Upscayl", "Image upscayled successfully!"', f'"{NAME}", "Image upscaled successfully!"'))
sub("electron/commands/double-upscayl.ts", ('"_upscayl_"', f'"_{ID}_"'), ('"Upscayl Failure"', f'"{NAME}"'), ('"Upscayled", "Image upscayled successfully!"', f'"{NAME}", "Image upscaled successfully!"'))
sub("electron/commands/batch-upscayl.ts", ("`upscayl_$", f"`{ID}_$"), ('"Upscayled"', f'"{NAME}"'), ("Images upscayled successfully!", "Images upscaled successfully!"), ("Images were upscayled but", "Images were upscaled but"))
sub("electron/utils/show-notification.ts", ("/usr/share/icons/hicolor/128x128/apps/upscayl.png", f"/usr/share/icons/hicolor/128x128/apps/{ID}.png"))
sub("electron/index.ts", ("🆙 Upscayl version", f"🆙 {NAME} version"))

# 3. Models: only the four that anyone may use and pass on. See MODELS.md.
KEEP = {"upscayl-standard-4x": "Standard", "upscayl-lite-4x": "Lite", "high-fidelity-4x": "High Fidelity", "digital-art-4x": "Digital Art"}
OUT = ("remacri-4x", "ultramix-balanced-4x", "ultrasharp-4x")
for m in OUT:
    cut("common/models-list.ts", f'  "{m}": {{', "  },\n")
    for e in ("bin", "param"): drop(f"resources/models/{m}.{e}")
for e in ("bin", "param"):
    # Upscayl 2.15.0 looks for high-fidelity-4x but ships it as hfa2k-4x, so it could not be used.
    (app / f"resources/models/hfa2k-4x.{e}").rename(app / f"resources/models/high-fidelity-4x.{e}")
    removed.add(f"resources/models/hfa2k-4x.{e}"); added.add(f"resources/models/high-fidelity-4x.{e}")
if sorted({p.stem for p in (app / "resources/models").iterdir()}) != sorted(KEEP): sys.exit("unexpected models")

# 4. Wording, in every language. "Upscayl" as a verb becomes "Upscale".
def words(v, verb):
    if isinstance(v, dict): return {k: words(x, verb) for k, x in v.items()}
    if verb: v = re.sub(r"(U|u)pscayl(ed|ing)", lambda m: m[1] + "pscal" + m[2], v); return re.sub(r"(U|u)pscayl", lambda m: m[1] + "pscale", v)
    return v.replace("UPSCAYL", NAME.upper()).replace("Upscayl", NAME).replace("upscayl", NAME)
for p in sorted((app / R / "locales").glob("*.json")):
    d = json.loads(p.read_text())
    for k in ("INTRO", "UPSCAYL_CLOUD", "FOOTER"): del d[k]
    for k in ("DONATE", "AUTO_UPDATE", "ENABLE_CONTRIBUTION"): del d["SETTINGS"][k]
    del d["SETTINGS"]["SUPPORT"]["EMAIL_BUTTON_TITLE"], d["ONBOARDING_DIALOG"]["STEP_3"]
    models = d["APP"]["MODEL_SELECTION"]["MODELS"]
    for m in OUT: del models[m]
    for m in ("upscayl-standard-4x", "upscayl-lite-4x"): models[m]["NAME"] = KEEP[m]
    gpu = d["SETTINGS"]["GPU_ID_INPUT"]   # refers to Upscayl's own documentation
    top = d["APP"].pop("TITLE")
    d = {k: v if k == "APP" else words(v, False) for k, v in d.items()}
    d["APP"] = {"TITLE": words(top, False), **words(d["APP"], True)}
    d["SETTINGS"]["GPU_ID_INPUT"] = gpu
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n"); changed.add(str(p.relative_to(app)))

# 5. Newer Electron no longer gives web pages a dropped file's path directly; ask Electron for it.
sub(C + "main-content/index.tsx", ("e.dataTransfer.files[0].path;", "window.electron.getPathForFile(e.dataTransfer.files[0]);"))
sub(R + "renderer.d.ts", ('  platform: "mac"', '  getPathForFile: (file: File) => string;\n  platform: "mac"'))
sub("electron/preload.ts", ("import { ipcRenderer, contextBridge } from", "import { ipcRenderer, contextBridge, webUtils } from"),
    ("  platform: getPlatform(),", "  getPathForFile: (file: File) => webUtils.getPathForFile(file),\n  platform: getPlatform(),"))

# The engine's output is searched for "Error" and "failed". Messages from the
# graphics driver, such as a second graphics device it may not open, are no failure.
(app / "electron/utils/is-engine-error.ts").write_text("""export default function isEngineError(output: any): boolean {
  const own = String(output).replace(/^(MESA|libEGL|WARNING)\\b.*$/gm, "");
  return own.includes("Error") || own.includes("failed");
}
"""); added.add("electron/utils/is-engine-error.ts")
for f in ("image", "double", "batch"):
    p = app / f"electron/commands/{f}-upscayl.ts"; s = p.read_text()
    s, n = re.subn(r'(?:\(data as string\)|data)\.includes\("Error"\)\s*\|\|\s*(?:\(data as string\)|data)\.includes\("failed"\)', "isEngineError(data)" , s)
    if n != (2 if f == "double" else 1): sys.exit(f"{p.name}: error check not found")
    p.write_text('import isEngineError from "../utils/is-engine-error";\n' + s)

# With "Double" on, switching to a folder hid that switch but still used it, and nothing happened.
sub(S, ("      if (doubleUpscayl) {", "      if (doubleUpscayl && !batchMode) {"))

# 6. Packaging.
pkg = json.loads((app / "package.json").read_text())
for d in ("firebase", "posthog-js", "electron-updater", "gray-matter", "react-markdown", "remark-gfm"): del pkg["dependencies"][d]
del pkg["devDependencies"]["@electron/notarize"], pkg["volta"], pkg["email"]
pkg["devDependencies"].update({"electron": b["electron"], "electron-builder": b["electron-builder"]})
contact = {"name": f"{NAME} (unofficial Upscayl build)", "email": "280934599+roseate191xx@users.noreply.github.com", "url": REPO}
pkg.update(name=ID, productName=NAME, version=b["version"], homepage=REPO, author=contact, license="AGPL-3.0-only",
           description="AI image upscaler, an unofficial build of Upscayl for 64-bit ARM Linux", keywords=["upscaler", "linux", "arm64"],
           repository={"type": "git", "url": REPO + ".git"}, desktopName=ID + ".desktop",
           scripts={"build": "tsc && node scripts/validate-schema.js && next build renderer"})
pkg["build"] = {
    "productName": NAME, "appId": "io.github.roseate191xx.frankenscale", "asar": True, "npmRebuild": False, "publish": None,
    "files": ["export", "renderer/out"], "electronLanguages": ["en-US", "en-GB", "es", "fr", "id", "ja", "pt-PT", "ru", "vi", "zh-CN"],
    "extraFiles": [{"from": "resources/linux/bin", "to": "resources/bin"}, {"from": "resources/models", "to": "resources/models"},
                   {"from": "resources/licenses", "to": "resources/licenses"}, {"from": "resources/icons/512x512.png", "to": "resources/512x512.png"}],
    "linux": {"executableName": ID, "icon": "resources/icons", "category": "Graphics;2DGraphics;RasterGraphics",
              "maintainer": f"{contact['name']} <{contact['email']}>", "vendor": contact["name"], "synopsis": "AI image upscaler (unofficial Upscayl build)",
              "target": ["deb", "rpm"], "desktop": {"entry": {"Name": NAME, "GenericName": "AI Image Upscaler", "StartupWMClass": ID,
              "Comment": "Make small or blurry pictures bigger and sharper", "Keywords": "photo;picture;enlarge;upscale;sharpen;"}}},
    "deb": {"artifactName": "${name}_${version}_${arch}.${ext}", "depends": ["libgtk-3-0", "libnotify4", "libnss3", "libxss1", "libxtst6", "xdg-utils", "libatspi2.0-0", "libuuid1", "libsecret-1-0", "libvulkan1", "libgomp1", "libstdc++6"]},
    "rpm": {"artifactName": "${name}-${version}.${arch}.${ext}", "depends": ["gtk3", "libnotify", "nss", "libXScrnSaver", "libXtst", "xdg-utils", "at-spi2-core", "libuuid", "vulkan-loader", "libgomp", "libstdc++"]},
}
(app / "package.json").write_text(json.dumps(pkg, ensure_ascii=False, indent=2) + "\n"); changed.add("package.json")
lock = root / "package-lock.json"
if lock.exists(): put(lock, "package-lock.json")

# 7. Anything still using the old name where a person would see it?
left = []
for p in [*(app / R).rglob("*.tsx"), *(app / "electron").rglob("*.ts"), *(app / R / "locales").glob("*.json")]:
    for n, line in enumerate(p.read_text().splitlines(), 1):
        if re.search(r"https?://[^\s\"'`]*(upscayl|termbin|posthog|youtube)", line, re.I) and p.name not in ("footer.tsx", "select-custom-models-folder.tsx") and "docs.upscayl.org" not in line: left.append(f"{p.relative_to(app)}:{n}: {line.strip()}")
if left: sys.exit("still there:\n" + "\n".join(left))

today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
(app / "MODIFICATIONS.txt").write_text(f"""{NAME} {b['version']} is a modified version of Upscayl {b['upscayl']['tag'].lstrip('v')}
(https://github.com/{b['upscayl']['repo']}, commit {b['upscayl']['commit']}).
It was changed on {today} by {b['repo'].split('/')[0]} (https://github.com/{b['repo']}). It is unofficial: the Upscayl
team did not make, check or approve it. Like Upscayl, it is under the GNU Affero
General Public License, version 3, and comes with no warranty.

The upscaling engine, resources/bin/upscayl-bin, is upscayl-ncnn, built from commit
{b['engine']['commit']} (pull request {b['engine']['pull']}, not merged upstream) without changes.

Changed files:
""" + "".join(f"  {f}\n" for f in sorted(changed)) + "\nAdded files:\n" + "".join(f"  {f}\n" for f in sorted(added)) + "\nRemoved files:\n" + "".join(f"  {f}\n" for f in sorted(removed)))
print(f"{len(changed)} changed, {len(added)} added, {len(removed)} removed")
