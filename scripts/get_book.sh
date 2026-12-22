#!/usr/bin/env bash

set -euo pipefail

commit=37751b08db745aa02babfa74056dd1168b9da803
sha256=4e298f11e8acfa106babe02968f2e61582145e7874c59284690b20b9650e0e07
book=UHO_Lichess_4852_v1.epd

dir=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/openings
[[ ! -f $dir/$book ]] || exit 0

mkdir -p "$dir"
tmp=$(mktemp -d "$dir/.download.XXXXXX")
trap 'rm -rf "$tmp"' EXIT

echo "downloading $book (43 MB)"
curl -fsSL --retry 3 -o "$tmp/book.zip" \
    "https://github.com/official-stockfish/books/raw/$commit/$book.zip"
actual=$(openssl dgst -sha256 -r "$tmp/book.zip" | cut -d ' ' -f 1)
[[ $actual == "$sha256" ]] || {
    echo "wrong checksum for $book.zip: $actual" >&2
    exit 1
}
unzip -q "$tmp/book.zip" "$book" -d "$tmp"
mv "$tmp/$book" "$dir/$book"
