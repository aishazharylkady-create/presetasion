#!/usr/bin/env bash
# Қазақ әріптерін (ә ғ қ ң ө ұ ү һ і) толық қолдайтын шрифттерді Google Fonts-тан жүктеу (SIL OFL 1.1).
# Қолдану: bash fetch_fonts.sh <жоба>/assets/fonts
set -euo pipefail
DEST="${1:-assets/fonts}"
mkdir -p "$DEST"
UA="Mozilla/5.0"
get() {  # $1 = css2 family query, $2 = output file
  url=$(curl -fsSL -A "$UA" "https://fonts.googleapis.com/css2?family=$1" | grep -oE 'https://[^)]+\.ttf' | head -1)
  curl -fsSL -o "$DEST/$2" "$url" && echo "ok  $2"
}
get "Oswald:wght@700"                  oswald700.ttf
get "Montserrat:wght@700"              mont700.ttf
get "Montserrat:wght@800"              mont800.ttf
get "Playfair+Display:ital,wght@1,700" playfairI.ttf
get "Lobster"                          lobster.ttf
get "Caveat:wght@700"                  caveat700.ttf
