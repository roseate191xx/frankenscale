# FrankenScale

An **unofficial** build of [Upscayl](https://github.com/upscayl/upscayl), the open-source AI image upscaler, for 64-bit ARM Linux: Apple Silicon Macs running Linux and similar computers. Upscayl publishes Linux packages for Intel and AMD only.

This project is not affiliated with, endorsed by or supported by the Upscayl team. **Please report problems with these packages [here](https://github.com/roseate191xx/frankenscale/issues), not to them.** If you like the app, the credit is theirs: [support Upscayl](https://github.com/upscayl/upscayl).

## Install

Take the newest file from [Releases](https://github.com/roseate191xx/frankenscale/releases), then:

| System | Command |
| --- | --- |
| Fedora and relatives | `sudo dnf install ./frankenscale-*.aarch64.rpm` |
| Debian, Ubuntu and relatives | `sudo apt install ./frankenscale_*_arm64.deb` |

`sha256sum -c SHA256SUMS --ignore-missing` checks the download. `gh attestation verify <file> --repo roseate191xx/frankenscale` shows that it was built by this repository's public build.

There are no automatic updates.

## What is different from Upscayl

- **Newer browser engine.** Upscayl 2.15.0 uses Electron 27, which no longer gets security fixes. This uses Electron 45.
- **ARM engine**, from an [open pull request](https://github.com/upscayl/upscayl-ncnn/pull/13) to Upscayl's engine.
- **Four of the seven AI models.** The other three do not allow commercial use, so they are left out. You can add them yourself. See [MODELS.md](MODELS.md).
- **High Fidelity works.** Upscayl 2.15.0 ships that model under a name its own app does not look for.
- **Two more fixes.** Messages from the graphics driver are no longer mistaken for a failure, and enlarging a folder no longer does nothing when the double option was left on.
- **Nothing is sent anywhere.** Usage reports, the news pop-up, the update check, the cloud sign-up form and the welcome video are removed, and so is the download of a spelling dictionary.
- **Its own name, logo and sample pictures**, so nobody mistakes it for the official app.

`MODIFICATIONS.txt`, in every release, lists every changed file.

## What has been tested

Before a release, GitHub's ARM machines install the deb on Ubuntu and the rpm on Fedora. There a script enlarges a picture and a folder of pictures through the app's own buttons, and runs each model once, using a software graphics driver. The app's own connection record has to be empty. If any of it fails, nothing is published.

The only real computer it has been tried on is one M4 Mac mini with Aurora Fedora Remix 45, which uses 16K memory pages. The release notes say what was tried there. Much of the testing is done by an AI, Claude. See also [KNOWN-ISSUES.md](KNOWN-ISSUES.md).

## How it is built

A [GitHub workflow](.github/workflows/build.yml), started by hand, takes the exact Upscayl and engine versions in [`build.json`](build.json), applies [`scripts/prepare.py`](scripts/prepare.py), builds, tests and publishes. To build it yourself on an ARM computer, see the top of [`scripts/build.sh`](scripts/build.sh).

## Licence

Upscayl and its engine are under the [GNU AGPL, version 3](LICENSE). So are this build and the scripts and artwork here. Every release includes `frankenscale-<version>-source.tar.xz`: the complete modified source of the app and the engine, with the build scripts. The licences of the models and other parts are in `/opt/FrankenScale/resources/licenses`.
