#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <template> <destination-dir>"
  echo "Templates: assignment | report | thesis | article | letter | presentation | cv"
  exit 1
fi

TEMPLATE="$1"
DEST="$2"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC_DIR="$ROOT_DIR/templates/$TEMPLATE"

if [[ ! -d "$SRC_DIR" ]]; then
  echo "Error: Unknown template '$TEMPLATE'."
  exit 1
fi

if [[ -e "$DEST" ]]; then
  echo "Error: Destination '$DEST' already exists."
  exit 1
fi

mkdir -p "$DEST"
cp -r "$SRC_DIR"/. "$DEST"/
rm -rf "$DEST/.oleafly" "$DEST"/*.pdf "$DEST"/*.aux "$DEST"/*.log "$DEST"/*.bbl "$DEST"/*.blg "$DEST"/*.fls "$DEST"/*.fdb_latexmk "$DEST"/*.out "$DEST"/*.toc "$DEST"/*.lof "$DEST"/*.lot "$DEST"/*.nav "$DEST"/*.snm "$DEST"/*.vrb

# Place core .cls/.sty files in project root so oleafly-cli, latexmk, tectonic,
# bare pdflatex/lualatex, and Overleaf all find them with zero TEXINPUTS setup.
cp "$ROOT_DIR"/core/*.cls "$ROOT_DIR"/core/*.sty "$DEST/"
mkdir -p "$DEST/assets"

if [[ "$TEMPLATE" == "cv" ]]; then
  cp "$ROOT_DIR"/assets/fonts/* "$DEST/" 2>/dev/null || true
  cat > "$DEST/latexmkrc" <<'EOF'
$ENV{'TEXINPUTS'} = './assets//:' . ($ENV{'TEXINPUTS'} // '');
my $has_luaotfload = `kpsewhich luaotfload-main.lua 2>/dev/null`;
chomp($has_luaotfload);
$pdf_mode = ($has_luaotfload ne '') ? 4 : 1;
$pdflatex = 'pdflatex -interaction=nonstopmode -shell-escape %O %S';
$lualatex = 'lualatex -interaction=nonstopmode -shell-escape %O %S';
EOF
elif [[ "$TEMPLATE" == "presentation" ]]; then
  cp "$ROOT_DIR"/assets/logos/* "$DEST/assets/" 2>/dev/null || true
  cat > "$DEST/latexmkrc" <<'EOF'
$ENV{'TEXINPUTS'} = './assets//:' . ($ENV{'TEXINPUTS'} // '');
my $has_luaotfload = `kpsewhich luaotfload-main.lua 2>/dev/null`;
chomp($has_luaotfload);
$pdf_mode = ($has_luaotfload ne '') ? 4 : 1;
$pdflatex = 'pdflatex -interaction=nonstopmode -shell-escape %O %S';
$lualatex = 'lualatex -interaction=nonstopmode -shell-escape %O %S';
EOF
else
  cp "$ROOT_DIR"/assets/logos/* "$DEST/assets/" 2>/dev/null || true
  cat > "$DEST/latexmkrc" <<'EOF'
$ENV{'TEXINPUTS'} = './assets//:' . ($ENV{'TEXINPUTS'} // '');
$pdf_mode = 1;
$bibtex_use = 2;
$pdflatex = 'pdflatex -interaction=nonstopmode -shell-escape %O %S';
$lualatex = 'lualatex -interaction=nonstopmode -shell-escape %O %S';
EOF
fi

if command -v oleafly-cli >/dev/null 2>&1; then
  oleafly-cli init -C "$DEST" --name "Brigid ${TEMPLATE^}" --engine latexmk --main main.tex --no-input >/dev/null 2>&1 || true
fi

echo "Created standalone '$TEMPLATE' project at: $DEST"
