#!/bin/bash
# Checks what installing the package did to the system. Run after installing it.
set -euo pipefail
d=/usr/share/applications/frankenscale.desktop
grep -q '^Name=FrankenScale$' "$d"; grep -q '^StartupWMClass=frankenscale$' "$d"
test -s /usr/share/icons/hicolor/256x256/apps/frankenscale.png
for f in AGPL-3.0 MODIFICATIONS CC-BY-4.0 Real-ESRGAN Real-ESRGAN-ncnn-vulkan ncnn glslang libwebp stb Poppins-OFL NPM-PACKAGES; do test -s "/opt/FrankenScale/resources/licenses/$f.txt"; done
test -s /opt/FrankenScale/LICENSES.chromium.html
if ldd /opt/FrankenScale/resources/bin/upscayl-bin /opt/FrankenScale/frankenscale | grep 'not found'; then exit 1; fi
echo "PASS install: menu entry, icon, licences and system libraries are in place"
