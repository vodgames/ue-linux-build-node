#!/usr/bin/env bash
set -euo pipefail

XWIN_ROOT="${UE_XWIN_ROOT:-/opt/xwin}"
XWIN_CACHE="${XWIN_ROOT}/.xwin-cache"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
VFS_SCRIPT="${REPO_ROOT}/toolchain/generate_vfs.py"

mkdir -p "${XWIN_ROOT}"

if [[ ! -d "${XWIN_ROOT}/crt" || ! -d "${XWIN_ROOT}/sdk" ]]; then
    xwin --accept-license --arch x86_64 --cache-dir "${XWIN_CACHE}" splat \
        --output "${XWIN_ROOT}" \
        --preserve-ms-arch-notation
    rm -rf "${XWIN_CACHE}"
fi

python3 "${VFS_SCRIPT}" --xwin-root "${XWIN_ROOT}" --output "${XWIN_ROOT}/vfs.yaml"

ls -la "${XWIN_ROOT}"
