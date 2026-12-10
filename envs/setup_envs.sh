#!/usr/bin/env bash
# Idempotent one-command bootstrapper for Python 3.12 (uv) + R/Bioconductor (micromamba)
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MAMBA_BIN="${HOME}/.local/bin/micromamba"
export MAMBA_ROOT_PREFIX="${HOME}/.local/share/mamba"

echo "[1/3] Syncing locked Python 3.12 environment via uv..."
uv sync --directory "${SCRIPT_DIR}"

echo "[2/3] Ensuring micromamba is installed..."
if [ ! -x "${MAMBA_BIN}" ]; then
  mkdir -p "${HOME}/.local/bin"
  curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xvj -C "${HOME}/.local/bin" --strip-components=1 bin/micromamba
  chmod +x "${MAMBA_BIN}"
fi

echo "[3/3] Provisioning R + Bioconductor environment (r-bioc)..."
if [ ! -d "${MAMBA_ROOT_PREFIX}/envs/r-bioc" ]; then
  "${MAMBA_BIN}" create -y -f "${SCRIPT_DIR}/micromamba-r-bioc.yaml" -r "${MAMBA_ROOT_PREFIX}"
fi

"${MAMBA_BIN}" env export -n r-bioc -r "${MAMBA_ROOT_PREFIX}" --explicit > "${SCRIPT_DIR}/micromamba-r-bioc.explicit.lock"
echo "[DONE] Python (.venv) and R/Bioconductor (r-bioc) environments are ready and locked."
