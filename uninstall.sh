#!/usr/bin/env bash
set -euo pipefail

INSTALL_DIR="${HOME}/.local/share/subkit"
BIN_DIR="${HOME}/.local/bin"
APPS_DIR="${HOME}/.local/share/applications"

echo "Uninstalling SubKit ..."

rm -rf "${INSTALL_DIR}"
rm -f "${BIN_DIR}/subkit"
rm -f "${APPS_DIR}/subkit.desktop"

update-desktop-database "${APPS_DIR}" 2>/dev/null || true

echo "Uninstalled."