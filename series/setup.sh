#!/bin/bash
# One-time setup for a fresh machine or workspace.
set -e
cd "$(dirname "$0")"
mkdir -p ~/.fonts && cp fonts/*.ttf ~/.fonts/ && fc-cache -f >/dev/null 2>&1 || true
pip install --break-system-packages -q cairosvg fonttools opencv-python-headless pillow potracer pypdf scipy numpy "qrcode[pil]"
command -v pdftoppm >/dev/null || echo "Install poppler-utils (pdftoppm)."
command -v qpdf >/dev/null || echo "Install qpdf."
echo "Setup done."
