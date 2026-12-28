#!/usr/bin/env bash
# Native build only. Use clean release runners; do not install packages on a user's host here.
set -euo pipefail
cd "$(dirname "$0")/.."
root="$PWD"
version=$(cat VERSION)
arch=$(uname -m)
case "$(uname -s):$arch" in Linux:x86_64) kind=linux;; Darwin:arm64) kind=macarm;; Darwin:x86_64) kind=macintel;; *) echo 'Unsupported native build target' >&2; exit 1;; esac
py=$(python3 app/install_recovery.py --target .venv-build --build)
"$py" app/runtime_policy.py --probe
"$py" -m pip check
"$py" -m unittest discover -s app -v
mkdir -p release-staging
stage=$(mktemp -d "$root/release-staging/posix.XXXXXX")
trap 'rm -rf "$stage"' EXIT
args=(--noconfirm --clean --name MMC --paths app --add-data 'assets:assets' --add-data 'app/bridge.cjs:.' --add-data 'app/vendor:vendor' --add-data 'app/cain24:cain24' --add-data 'app/receiver-neural.cjs:.' --add-data 'app/cain_method_profile.cjs:.' --collect-all soundfile --collect-all _soundfile_data --collect-all cv2 --hidden-import PIL._tkinter_finder --hidden-import PIL._imagingtk --distpath "$stage/dist" --workpath "$stage/build" --specpath "$stage")
if [[ $kind == mac* ]]; then args+=(--windowed --icon "$root/assets/mmc.icns" --osx-bundle-identifier com.douglascavasso.mmc); fi
# --specpath changes spec location; use absolute paths for source/assets
for i in "${!args[@]}"; do case "${args[$i]}" in app) args[$i]="$root/app";; assets:assets) args[$i]="$root/assets:assets";; esac; done
"$py" -m PyInstaller "${args[@]}" "$root/app/launcher.py"
output="$stage/output"; mkdir -p "$output"
if [[ $kind == linux ]]; then
  xvfb-run -a "$stage/dist/MMC/MMC" --self-test "$output/smoke-linux-bundle.json"
  "$py" app/runtime_policy.py --smoke "$output/smoke-linux-bundle.json" --platform linux
  pkg="$stage/pkg"; mkdir -p "$pkg/DEBIAN" "$pkg/opt/mmc" "$pkg/usr/bin" "$pkg/usr/share/applications" "$pkg/usr/share/icons/hicolor/256x256/apps"
  cp -a "$stage/dist/MMC/." "$pkg/opt/mmc/"
  ln -s /opt/mmc/MMC "$pkg/usr/bin/mmc"
  cp assets/logo.png "$pkg/usr/share/icons/hicolor/256x256/apps/mmc.png"
  cp packaging/mmc.desktop "$pkg/usr/share/applications/mmc.desktop"
  cp packaging/mmc-verify.desktop "$pkg/usr/share/applications/mmc-verify.desktop"
  cat > "$pkg/DEBIAN/control" <<EOF
Package: fabrica-metacognicao
Version: $version
Section: science
Priority: optional
Architecture: amd64
Maintainer: Douglas Correa Cavasso <douglas.cavasso@gmail.com>
Depends: libc6 (>= 2.35), libx11-6, libxext6, libxrender1, libxft2, libfontconfig1, libgomp1, libstdc++6, libglib2.0-0
Description: Fabrica de Metacognicao - laboratorio local de memoria e dados
EOF
  dpkg-deb --root-owner-group --build "$pkg" "$output/MMC-Linux-x64.deb"
  if [[ ${CI:-} == true ]]; then
    sudo apt-get install -y "$output/MMC-Linux-x64.deb"
    xvfb-run -a /usr/bin/mmc --self-test "$output/smoke-linux-installed.json"
    "$py" app/runtime_policy.py --smoke "$output/smoke-linux-installed.json" --platform linux
    sudo apt-get remove -y fabrica-metacognicao
    test ! -e /opt/mmc/MMC
    "$py" scripts/package-receipt.py "$output/MMC-Linux-x64.deb" "$output/smoke-linux-installed.json" linux "$output/MMC-Linux-x64.deb.receipt.json" "$version"
  else echo 'Build local: install/uninstall tests require CI clean runner.' >&2; fi
else
  app="$stage/dist/MMC.app"; exe="$app/Contents/MacOS/MMC"
  "$exe" --self-test "$output/smoke-$kind-bundle.json"
  "$py" app/runtime_policy.py --smoke "$output/smoke-$kind-bundle.json" --platform darwin
  codesign --verify --deep --strict "$app"
  payload="$stage/payload"; mkdir -p "$payload"
  ditto "$app" "$payload/MMC.app"
  if [[ $kind == macarm ]]; then suffix=arm64; else suffix=x64; fi
  pkgfile="$output/MMC-macOS-$suffix.pkg"
  pkgbuild --root "$payload" --identifier com.douglascavasso.mmc --version "$version" --install-location /Applications "$pkgfile"
  if [[ ${CI:-} == true ]]; then
    test ! -e /Applications/MMC.app
    sudo installer -pkg "$pkgfile" -target /
    /Applications/MMC.app/Contents/MacOS/MMC --self-test "$output/smoke-$kind-installed.json"
    "$py" app/runtime_policy.py --smoke "$output/smoke-$kind-installed.json" --platform darwin
    sudo rm -rf /Applications/MMC.app
    sudo pkgutil --forget com.douglascavasso.mmc
    test ! -e /Applications/MMC.app
    "$py" scripts/package-receipt.py "$pkgfile" "$output/smoke-$kind-installed.json" darwin "$pkgfile.receipt.json" "$version"
  else echo 'Build local: install tests require CI clean runner.' >&2; fi
fi
"$py" -m pip freeze > "$output/dependencies-$kind.txt"
mkdir -p release
cp "$output/"* release/
echo 'Native packaging finished. Local packages are not published; CI validates actual installation.'
