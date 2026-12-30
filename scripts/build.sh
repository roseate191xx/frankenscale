#!/bin/bash
# Builds the packages. Run on 64-bit ARM Linux; it needs node 22.12 or newer,
# python3, git, a C++ compiler, cmake, ninja, the Vulkan headers,
# glslangValidator and rpmbuild.
# Usage: build.sh <new work folder>     Result: <work folder>/packages
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); mkdir "$1"; work=$(cd "$1" && pwd)
get() { python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); print(eval("d"+sys.argv[2]))' "$here/build.json" "$1"; }
version=$(get '["version"]'); app=$(get '["upscayl"]["commit"]'); engine=$(get '["engine"]["commit"]')
fetch() { git init -q "$2"; git -C "$2" fetch -q --depth 1 "https://github.com/$1" "$3"; git -C "$2" -c advice.detachedHead=false checkout -q FETCH_HEAD; [ "$(git -C "$2" rev-parse HEAD)" = "$3" ]; }
cd "$work"
fetch upscayl/upscayl app "$app"
fetch upscayl/upscayl-ncnn engine "$engine"
git -C engine config submodule.src/ncnn.url https://github.com/Tencent/ncnn.git
git -C engine config submodule.src/libwebp.url https://github.com/webmproject/libwebp.git
git -C engine submodule update -q --init --depth 1 src/ncnn src/libwebp
git -C engine/src/ncnn submodule update -q --init --depth 1 glslang
git -C engine submodule status --recursive | grep -v pybind11 | tee engine/VERSIONS.txt
(cd app/resources/models && sha256sum -c "$here/models.sha256")
python3 -I "$here/scripts/prepare.py" app
find app engine -name .git -prune -exec rm -rf {} +

# The exact source goes out with the packages, before anything is built in it.
src="frankenscale-$version-source"
mkdir "$src" packages; cp -a app engine "$src/"
mkdir "$src/build"; (cd "$here" && cp -a README.md MODELS.md KNOWN-ISSUES.md LICENSE build.json models.sha256 package-lock.json licenses scripts branding tests .github "$work/$src/build/")
rm -rf "$src/build/tests/node_modules"
tar --sort=name --owner=0 --group=0 --numeric-owner -cJf "packages/$src.tar.xz" "$src"; rm -rf "$src"

mkdir -p app/resources/linux/bin engine/out
cmake -S engine/src -B engine/out -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_POLICY_VERSION_MINIMUM=3.5 >/dev/null
ninja -C engine/out
strip -o app/resources/linux/bin/upscayl-bin engine/out/upscayl-bin

cd app; export NEXT_TELEMETRY_DISABLED=1
npm ci --ignore-scripts --no-audit --no-fund
python3 -I "$here/scripts/licenses.py" . ../engine
npm run build
# Both kinds of package hold an ARM engine, a program and the licences, or nothing is made.
npx electron-builder --linux deb rpm --arm64 --publish never
file dist/linux-arm64-unpacked/{frankenscale,resources/bin/upscayl-bin} | tee /dev/stderr | grep -vq 'ARM aarch64' && exit 1
cp MODIFICATIONS.txt dist/*.deb dist/*.rpm ../packages/
cd ../packages; [ "$(ls *.deb *.rpm *.tar.xz | wc -l)" = 3 ]; sha256sum * > SHA256SUMS; ls -l; cat SHA256SUMS
