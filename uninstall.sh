#!/usr/bin/env bash
set -euo pipefail

INSTALL_DIR="${HOME}/.local/share/subkit"
BIN_DIR="${HOME}/.local/bin"
APPS_DIR="${HOME}/.local/share/applications"
ICONS_DIR="${HOME}/.local/share/icons/hicolor/scalable/apps"

echo "Uninstalling SubKit ..."

rm -rf "${INSTALL_DIR}"
rm -f "${BIN_DIR}/subkit"
rm -f "${APPS_DIR}/subkit.desktop"
rm -f "${ICONS_DIR}/subkit.svg"
find "${HOME}/.local/share/icons/hicolor" -type f \( -name 'subkit.png' -o -name 'subkit.svg' \) -delete 2>/dev/null || true
gtk-update-icon-cache -f -t "${HOME}/.local/share/icons/hicolor" 2>/dev/null || true

update-desktop-database "${APPS_DIR}" 2>/dev/null || true

echo "Uninstalled."