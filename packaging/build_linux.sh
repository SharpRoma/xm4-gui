#!/bin/sh
# Build the portable directory and preserve its executable bits and Qt symlinks in a tarball.
set -eu
cd "$(dirname "$0")/.."
PY="${PYTHON:-.venv/bin/python}"
version=$("$PY" -c 'from xm4gui import __version__; print(__version__)')
"$PY" -m PyInstaller --noconfirm --clean --distpath dist --workpath build/pyinstaller packaging/xm4gui.spec
archive="dist/XM4-Controls-$version-Linux-$(uname -m).tar.gz"
tar -czf "$archive" -C dist xm4gui
echo "Built $archive"
