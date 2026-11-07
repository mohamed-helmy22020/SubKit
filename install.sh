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

mkdir -p "${INSTALL_DIR}" "${BIN_DIR}" "${APPS_DIR}" "${ICONS_DIR}"

# Copy project files (excluding VCS, caches, and the venv) — updates existing installs
if command -v rsync >/dev/null 2>&1; then
  rsync -a --delete \
    --exclude='.git' --exclude='__pycache__' --exclude='*.pyc' \
    --exclude='venv' \
    "${SRC_DIR}/" "${INSTALL_DIR}/"
else
  # Fallback if rsync isn't available
  cp -r "${SRC_DIR}/." "${INSTALL_DIR}/"
  find "${INSTALL_DIR}" -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
  find "${INSTALL_DIR}" -name '*.pyc' -delete 2>/dev/null || true
  rm -rf "${INSTALL_DIR}/.git"
fi

# Create/update Python environment
if [ ! -d "${INSTALL_DIR}/venv" ]; then
  python3 -m venv "${INSTALL_DIR}/venv"
fi
"${INSTALL_DIR}/venv/bin/pip" install --upgrade pip >/dev/null
"${INSTALL_DIR}/venv/bin/pip" install -r "${INSTALL_DIR}/requirements.txt"

# Launcher
cat > "${BIN_DIR}/subkit" <<EOF
#!/usr/bin/env bash
exec "${INSTALL_DIR}/venv/bin/python" "${INSTALL_DIR}/run.py" "\$@"
EOF
chmod +x "${BIN_DIR}/subkit"

# Icons (SVG + PNGs for compatibility with all desktop environments)
if [ -f "${INSTALL_DIR}/assets/icon.svg" ]; then
  cp "${INSTALL_DIR}/assets/icon.svg" "${ICONS_DIR}/subkit.svg"
fi
for png in "${INSTALL_DIR}"/assets/icons/*.png; do
  [ -e "$png" ] || continue
  size="$(basename "$png" .png)"   # e.g. 256x256
  target_dir="${HOME}/.local/share/icons/hicolor/${size}/apps"
  mkdir -p "$target_dir"
  cp "$png" "$target_dir/subkit.png"
done
# Refresh icon caches
gtk-update-icon-cache -f -t "${HOME}/.local/share/icons/hicolor" 2>/dev/null || true
xdg-icon-resource forceupdate 2>/dev/null || true

# Desktop entry
cat > "${APPS_DIR}/subkit.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=${APP_NAME}
Comment=Embed or extract subtitles in videos
Exec=${BIN_DIR}/subkit
Icon=${HOME}/.local/share/icons/hicolor/256x256/apps/subkit.png
Terminal=false
Categories=AudioVideo;Video;
StartupWMClass=SubKit
EOF

update-desktop-database "${APPS_DIR}" 2>/dev/null || true

echo "Installed. You can launch '${APP_NAME}' from your app menu or by running 'subkit'."
echo "Make sure ${BIN_DIR} is on your PATH."