#!/usr/bin/env bash

set -euo pipefail

if [[ $# -lt 3 || $# -gt 4 ]]; then
    echo "usage: $0 <engine> <stockfish> <output> [start]" >&2
    exit 2
fi
engine=$1
stockfish=$2
output=$3
start=${4:-2200}

step=200
lowest=1400
highest=3000

here=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
export TC=${TC:-10+0.1}
export FORFEITS=true
games=$(mktemp)
trap 'rm -f "$games"' EXIT

limit() {
    echo "option.UCI_LimitStrength=true option.UCI_Elo=$1"
}

level=$(((start + step / 2) / step * step))
((level >= lowest)) || level=$lowest
((level <= highest)) || level=$highest

beaten=
unbeaten=
while [[ -z $beaten || -z $unbeaten ]]; do
    echo "=== search: Stockfish $level"
    code=0
    OPTIONS2=$(limit "$level") ROUNDS=${SEARCH_ROUNDS:-500} \
        "$here/sprt.sh" "$engine" "$stockfish" -100 100 || code=$?
    case $code in
        0)
            beaten=$level
            ((level < highest)) || break
            ((level += step))
            ;;
        1)
            unbeaten=$level
            ((level > lowest)) || break
            ((level -= step))
            ;;
        2)
            beaten=$level
            unbeaten=$level
            ;;
        *)
            echo "the search failed against Stockfish $level" >&2
            exit 1
            ;;
    esac
done

levels=($(printf '%s\n' "$beaten" "$unbeaten" | grep . | sort -nu))
rounds=$((${MEASURE_ROUNDS:-500} / ${#levels[@]}))

results=()
for level in "${levels[@]}"; do
    echo "=== measure: Stockfish $level"
    OPTIONS2=$(limit "$level") \
        "$here/run_games.sh" "$engine" "$stockfish" "$TC" "$rounds" | tee "$games"
    pgn=$(sed -n 's/^PGN: //p' "$games")
    results+=("$level $(awk -F '"' -v name="$(basename "$engine")" '
        /^\[White / { white = ($2 == name) }
        /^\[Result / {
            if ($2 == "1/2-1/2") draws++
            else if (($2 == "1-0") == white) wins++
            else losses++
        }
        END { print wins + 0, draws + 0, losses + 0 }' "$pgn")")
done

mkdir -p "$(dirname "$output")"
printf '%s\n' "${results[@]}" | tee "$output"
