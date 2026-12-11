#!/bin/sh
# Copyright (C) 2026 The Qt Company Ltd.
# SPDX-License-Identifier: LicenseRef-Qt-Commercial OR LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only
# Render the Mermaid diagrams (*.mmd) in this directory to PNG images
# placed in the parent directory (the documentation sources).
# Usage: ./render.sh [name ...]   (names without extension; default: all)
# Requires mermaid-cli: npm install -g @mermaid-js/mermaid-cli  (provides 'mmdc')
set -eu
dir=$(cd "$(dirname "$0")" && pwd)
out="$dir/.."
if command -v mmdc >/dev/null 2>&1; then
    MMDC=mmdc
else
    MMDC="npx -y @mermaid-js/mermaid-cli"
fi
if [ $# -eq 0 ]; then
    set -- $(cd "$dir" && ls *.mmd | sed 's/\.mmd$//')
fi
for name in "$@"; do
    echo "Rendering $name.mmd -> $name.png"
    $MMDC -i "$dir/$name.mmd" -o "$out/$name.png" -c "$dir/config.json" \
          -b transparent -s 2
done
