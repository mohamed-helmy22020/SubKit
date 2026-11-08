#!/usr/bin/env bash
set -euo pipefail

if [ "$(uname -s)" != "Linux" ]; then
    echo "This uninstaller is for Linux only."
    exit 1
fi

INSTALL_DIR="${HOME}/.local/share/subkit"
BIN_DIR="${HOME}/.local/bin"
APPS_DIR="${HOME}/.local/share/applications"
ICONS_DIR="${HOME}/.local/share/icons/hicolor"

echo "Uninstalling SubKit ..."

rm -rf "${INSTALL_DIR}"
rm -f "${BIN_DIR}/subkit"
rm -f "${APPS_DIR}/subkit.desktop"
find "${ICONS_DIR}" -type f \( -name 'subkit.png' -o -name 'subkit.svg' \) -delete 2>/dev/null || true

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "${APPS_DIR}" 2>/dev/null || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "${ICONS_DIR}" 2>/dev/null || true
fi

echo "Uninstalled."