#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-linux}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="${ROOT}/build"
DIST_DIR="${ROOT}/dist"
VENV="${ROOT}/.build-venv"

if [ "$(uname -s)" != "Linux" ] && [ "${TARGET}" != "windows" ]; then
    echo "This script targets Linux builds. Use build.bat on Windows."
    exit 1
fi

echo "Preparing build environment..."
python3 -m venv "${VENV}"
"${VENV}/bin/pip" install --upgrade pip >/dev/null
"${VENV}/bin/pip" install -r "${ROOT}/requirements.txt" pyinstaller >/dev/null

rm -rf "${BUILD_DIR}" "${DIST_DIR}"
mkdir -p "${BUILD_DIR}" "${DIST_DIR}"

echo "Building with PyInstaller..."
"${VENV}/bin/pyinstaller" --noconfirm --clean --windowed --onefile \
    --name SubKit \
    --icon "${ROOT}/assets/icons/256x256.png" \
    --add-data "${ROOT}/assets:assets" \
    --distpath "${DIST_DIR}" --workpath "${BUILD_DIR}" \
    "${ROOT}/run.py"

case "${TARGET}" in
    ubuntu|deb)
        if command -v dpkg-deb >/dev/null 2>&1; then
            PKGDIR="${BUILD_DIR}/subkit-deb"
            rm -rf "${PKGDIR}"
            mkdir -p "${PKGDIR}/DEBIAN" "${PKGDIR}/usr/bin" "${PKGDIR}/usr/share/applications" "${PKGDIR}/usr/share/icons/hicolor/256x256/apps"
            cp "${DIST_DIR}/SubKit" "${PKGDIR}/usr/bin/subkit"
            chmod +x "${PKGDIR}/usr/bin/subkit"
            cp "${ROOT}/assets/icons/256x256.png" "${PKGDIR}/usr/share/icons/hicolor/256x256/apps/subkit.png"
            cat > "${PKGDIR}/usr/share/applications/subkit.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=SubKit
Comment=Embed or extract subtitles in videos
Exec=/usr/bin/subkit
Icon=subkit
Terminal=false
Categories=AudioVideo;Video;
EOF
            cat > "${PKGDIR}/DEBIAN/control" <<EOF
Package: subkit
Version: 1.0.0
Section: video
Priority: optional
Architecture: amd64
Depends: ffmpeg
Maintainer: SubKit
Description: Desktop app to embed/extract subtitles in videos
EOF
            dpkg-deb --build "${PKGDIR}" "${DIST_DIR}/subkit_1.0.0_amd64.deb"
            echo "Built: ${DIST_DIR}/subkit_1.0.0_amd64.deb"
        else
            echo "dpkg-deb not found; producing tarball instead."
            tar -czf "${DIST_DIR}/subkit-linux.tar.gz" -C "${DIST_DIR}" SubKit
        fi
        ;;
    fedora|rpm)
        if command -v rpmbuild >/dev/null 2>&1; then
            RPMTOP="${BUILD_DIR}/rpmbuild"
            rm -rf "${RPMTOP}"
            mkdir -p "${RPMTOP}"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
            cp "${DIST_DIR}/SubKit" "${RPMTOP}/SOURCES/subkit"
            cat > "${RPMTOP}/SPECS/subkit.spec" <<EOF
Name:           subkit
Version:        1.0.0
Release:        1%{?dist}
Summary:        Desktop app to embed/extract subtitles in videos
License:        GPLv3+
Requires:       ffmpeg

%description
SubKit embeds or extracts subtitles in videos.

%install
mkdir -p %{buildroot}/usr/bin
cp %{_sourcedir}/subkit %{buildroot}/usr/bin/subkit
chmod +x %{buildroot}/usr/bin/subkit

%files
/usr/bin/subkit

%changelog
* $(date '+%a %b %d %Y') SubKit <subkit@example.com> - 1.0.0-1
- Initial release
EOF
            rpmbuild --define "_topdir ${RPMTOP}" -bb "${RPMTOP}/SPECS/subkit.spec"
            find "${RPMTOP}/RPMS" -name '*.rpm' -exec cp {} "${DIST_DIR}/" \;
            echo "Built RPM in ${DIST_DIR}"
        else
            echo "rpmbuild not found; producing tarball instead."
            tar -czf "${DIST_DIR}/subkit-linux.tar.gz" -C "${DIST_DIR}" SubKit
        fi
        ;;
    appimage)
        APPIMAGETOOL="${BUILD_DIR}/appimagetool"
        if ! command -v appimagetool >/dev/null 2>&1 && [ ! -x "${APPIMAGETOOL}" ]; then
            echo "Downloading appimagetool..."
            curl -L -o "${APPIMAGETOOL}" "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-x86_64.AppImage"
            chmod +x "${APPIMAGETOOL}"
        fi
        TOOL="appimagetool"
        if command -v appimagetool >/dev/null 2>&1; then TOOL="appimagetool"; else TOOL="${APPIMAGETOOL}"; fi
        APPDIR="${BUILD_DIR}/SubKit.AppDir"
        rm -rf "${APPDIR}"
        mkdir -p "${APPDIR}/usr/bin" "${APPDIR}/usr/share/applications" "${APPDIR}/usr/share/icons/hicolor/256x256/apps"
        cp "${DIST_DIR}/SubKit" "${APPDIR}/usr/bin/SubKit"
        chmod +x "${APPDIR}/usr/bin/SubKit"
        cp "${ROOT}/assets/icons/256x256.png" "${APPDIR}/usr/share/icons/hicolor/256x256/apps/subkit.png"
        cp "${ROOT}/assets/icons/256x256.png" "${APPDIR}/subkit.png"
        cat > "${APPDIR}/usr/share/applications/subkit.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=SubKit
Exec=SubKit
Icon=subkit
Categories=AudioVideo;Video;
EOF
        cp "${APPDIR}/usr/share/applications/subkit.desktop" "${APPDIR}/subkit.desktop"
        ln -sf usr/bin/SubKit "${APPDIR}/AppRun"
        ARCH=x86_64 "${TOOL}" "${APPDIR}" "${DIST_DIR}/SubKit-x86_64.AppImage"
        echo "Built: ${DIST_DIR}/SubKit-x86_64.AppImage"
        ;;
    windows|win|exe)
        if [ "$(uname -s)" = "Linux" ]; then
            if command -v wine >/dev/null 2>&1; then
                echo "Building Windows .exe via wine..."
                wine "${VENV}/bin/pyinstaller" --noconfirm --clean --windowed --onefile \
                    --name SubKit \
                    --icon "${ROOT}/assets/icons/256x256.png" \
                    --add-data "${ROOT}/assets;assets" \
                    --distpath "${DIST_DIR}" --workpath "${BUILD_DIR}" \
                    "${ROOT}/run.py" || true
                echo "If wine build failed, run build.bat on Windows."
            else
                echo "wine not found. Run build.bat on a Windows machine."
            fi
        else
            echo "Run build.bat on Windows to produce the .exe."
        fi
        ;;
    all)
        "$0" ubuntu
        "$0" fedora
        "$0" appimage
        "$0" windows
        ;;
    *)
        echo "Unknown target: ${TARGET}"
        echo "Usage: $0 [ubuntu|fedora|windows|all]"
        exit 1
        ;;
esac

echo "Done. Artifacts in ${DIST_DIR}"