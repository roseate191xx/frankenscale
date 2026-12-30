"""Prints the release notes. Usage: notes.py <tag>

The part between the two "machine-check" marks is replaced by hand after the
release has been tried on a real computer.
"""
import json, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
b = json.loads((root / "build.json").read_text()); tag = sys.argv[1]
v, repo, up, en = b["version"], b["repo"], b["upscayl"], b["engine"]
known = (root / "KNOWN-ISSUES.md").read_text().split("<!-- list -->", 1)[1].strip()
print(f"""An **unofficial** build of [Upscayl {up['tag'].lstrip('v')}](https://github.com/{up['repo']}/releases/tag/{up['tag']}), the AI image upscaler, for 64-bit ARM Linux. It is not made, checked or supported by the Upscayl team. Please report problems with it [here](https://github.com/{repo}/issues), not to them.

## Install

Fedora and relatives: `sudo dnf install ./frankenscale-{v}.aarch64.rpm`
Debian, Ubuntu and relatives: `sudo apt install ./frankenscale_{v}_arm64.deb`

Check a download first with `sha256sum -c SHA256SUMS --ignore-missing`. There are no automatic updates: come back here for new versions.

## How it was tested

Before publishing, GitHub's ARM machines installed the deb on Ubuntu and the rpm on Fedora. A script then enlarged pictures through the app's own buttons (picked, dropped in, twice in a row, and a folder at once) and ran each of the four models, all with a software graphics driver. All of it passed. The app made no internet connections during the run.

<!-- machine-check:start -->
**Not yet tried on a real computer.** This section is updated once it has been.
<!-- machine-check:end -->

## Known issues

{known}

## Changes from Upscayl

Electron {b['electron']} instead of 27, an ARM engine, its own name and logo, and no usage reports, news, update checks or cloud sign-up. Three AI models that forbid commercial use are left out; High Fidelity, which Upscayl 2.15.0 could not find, works. Messages from the graphics driver are no longer mistaken for a failure. Enlarging a folder works while the double option is on (it is ignored). The [README](https://github.com/{repo}/blob/{tag}/README.md) and [MODELS.md](https://github.com/{repo}/blob/{tag}/MODELS.md) say more, and `MODIFICATIONS.txt` lists every changed file.

## Source and licence

GNU AGPL, version 3. `frankenscale-{v}-source.tar.xz` holds the complete source: the modified app, the engine with its libraries, and the build scripts. Built from Upscayl commit [`{up['commit'][:12]}`](https://github.com/{up['repo']}/tree/{up['commit']}) and engine commit [`{en['commit'][:12]}`](https://github.com/{en['repo']}/pull/{en['pull']}). All licences are inside the package, in `resources/licenses`.""")
