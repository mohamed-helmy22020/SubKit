#!/usr/bin/env bash
set -euo pipefail

# SubKit installer (Linux only)
if [ "$(uname -s)" != "Linux" ]; then
    echo "This installer is for Linux only."
    echo "On Windows, use the prebuilt .exe or build with build.bat."
    exit 1
fi

APP_NAME="SubKit"
INSTALL_DIR="${HOME}/.local/share/subkit"
BIN_DIR="${HOME}/.local/bin"
APPS_DIR="${HOME}/.local/share/applications"
ICONS_DIR="${HOME}/.local/share/icons/hicolor"
ICON_NAME="subkit"

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Detect distro
if [ -f /etc/os-release ]; then
    . /etc/os-release
else
    ID="unknown"
    ID_LIKE=""
fi
DISTRO="${ID}"
case " ${ID} ${ID_LIKE} " in
    *" ubuntu "*|*" debian "*) DISTRO="debian" ;;
    *" fedora "*|*" rhel "*|*" centos "*) DISTRO="fedora" ;;
    *" arch "*) DISTRO="arch" ;;
esac

echo "Detected distro family: ${DISTRO}"

# Ensure system dependencies
ensure_deps() {
    case "${DISTRO}" in
        debian)
            if command -v apt-get >/dev/null 2>&1; then
                sudo apt-get update
                sudo apt-get install -y python3 python3-venv python3-pip ffmpeg
            fi
            ;;
        fedora)
            if command -v dnf >/dev/null 2>&1; then
                sudo dnf install -y python3 python3-pip ffmpeg
            fi
            ;;
        arch)
            if command -v pacman >/dev/null 2>&1; then
                sudo pacman -Sy --noconfirm python python-pip ffmpeg
            fi
            ;;
        *)
            echo "Unknown distro; please ensure python3, venv, pip, and ffmpeg are installed."
            ;;
    esac
}

if ! command -v python3 >/dev/null 2>&1 || ! command -v ffmpeg >/dev/null 2>&1; then
    echo "Installing system dependencies..."
    ensure_deps
fi

if ! python3 -c "import venv" >/dev/null 2>&1; then
    echo "python3-venv missing; attempting to install..."
    ensure_deps
fi

echo "Installing ${APP_NAME} to ${INSTALL_DIR} ..."

mkdir -p "${INSTALL_DIR}" "${BIN_DIR}" "${APPS_DIR}" "${ICONS_DIR}/scalable/apps" \
         "${ICONS_DIR}/256x256/apps" "${ICONS_DIR}/128x128/apps" "${ICONS_DIR}/64x64/apps" \
         "${ICONS_DIR}/48x48/apps" "${ICONS_DIR}/32x32/apps" "${ICONS_DIR}/16x16/apps"

# Copy project files (excluding VCS, caches, venv)
if command -v rsync >/dev/null 2>&1; then
    rsync -a --delete \
        --exclude='.git' --exclude='__pycache__' --exclude='*.pyc' \
        --exclude='venv' --exclude='build' --exclude='dist' \
        "${SRC_DIR}/" "${INSTALL_DIR}/"
else
    cp -r "${SRC_DIR}/." "${INSTALL_DIR}/"
    find "${INSTALL_DIR}" -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
    find "${INSTALL_DIR}" -name '*.pyc' -delete 2>/dev/null || true
    rm -rf "${INSTALL_DIR}/.git" "${INSTALL_DIR}/build" "${INSTALL_DIR}/dist"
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

# Icons
if [ -f "${INSTALL_DIR}/assets/icon.svg" ]; then
    cp "${INSTALL_DIR}/assets/icon.svg" "${ICONS_DIR}/scalable/apps/subkit.svg"
fi
for png in "${INSTALL_DIR}"/assets/icons/*.png; do
    [ -e "$png" ] || continue
    size="$(basename "$png" .png)"
    target_dir="${ICONS_DIR}/${size}/apps"
    mkdir -p "$target_dir"
    cp "$png" "$target_dir/subkit.png"
done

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

# Refresh caches (best effort)
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "${APPS_DIR}" 2>/dev/null || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "${ICONS_DIR}" 2>/dev/null || true
fi

echo "Installed. Launch '${APP_NAME}' from your app menu or by running 'subkit'."
echo "Make sure ${BIN_DIR} is on your PATH."