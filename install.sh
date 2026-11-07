#!/usr/bin/env bash
set -euo pipefail

APP_NAME="SubKit"
INSTALL_DIR="${HOME}/.local/share/subkit"
BIN_DIR="${HOME}/.local/bin"
APPS_DIR="${HOME}/.local/share/applications"
ICONS_DIR="${HOME}/.local/share/icons/hicolor/scalable/apps"
ICON_NAME="subkit"

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing ${APP_NAME} to ${INSTALL_DIR} ..."

# Remove previous installation
rm -rf "${INSTALL_DIR}"
mkdir -p "${INSTALL_DIR}" "${BIN_DIR}" "${APPS_DIR}" "${ICONS_DIR}"

# Copy project files (excluding VCS and caches)
rsync -a --exclude='.git' --exclude='__pycache__' --exclude='*.pyc' \
  "${SRC_DIR}/" "${INSTALL_DIR}/" 2>/dev/null || {
    # Fallback if rsync isn't available
    cp -r "${SRC_DIR}/." "${INSTALL_DIR}/"
    find "${INSTALL_DIR}" -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
    find "${INSTALL_DIR}" -name '*.pyc' -delete 2>/dev/null || true
    rm -rf "${INSTALL_DIR}/.git"
  }

# Create isolated Python environment
python3 -m venv "${INSTALL_DIR}/venv"
"${INSTALL_DIR}/venv/bin/pip" install --upgrade pip >/dev/null
"${INSTALL_DIR}/venv/bin/pip" install -r "${INSTALL_DIR}/requirements.txt"

# Launcher
cat > "${BIN_DIR}/subkit" <<EOF
#!/usr/bin/env bash
exec "${INSTALL_DIR}/venv/bin/python" "${INSTALL_DIR}/run.py" "\$@"
EOF
chmod +x "${BIN_DIR}/subkit"

# Icon
if [ -f "${INSTALL_DIR}/assets/icon.svg" ]; then
  cp "${INSTALL_DIR}/assets/icon.svg" "${ICONS_DIR}/subkit.svg"
fi

# Desktop entry
cat > "${APPS_DIR}/subkit.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=${APP_NAME}
Comment=Embed or extract subtitles in videos
Exec=${BIN_DIR}/subkit
Icon=${ICON_NAME}
Terminal=false
Categories=AudioVideo;Video;
EOF

update-desktop-database "${APPS_DIR}" 2>/dev/null || true

echo "Installed. You can launch '${APP_NAME}' from your app menu or by running 'subkit'."
echo "Make sure ${BIN_DIR} is on your PATH."