#!/usr/bin/env python3

import csv
import math
import subprocess
import sys
from pathlib import Path

FIELDS = ["commit", "elo", "margin", "games"]

WIDTH, HEIGHT = 800, 400
LEFT, RIGHT, TOP, BOTTOM = 64, 760, 64, 350


def expected(elo, opponent):
    return 1 / (1 + 10 ** ((opponent - elo) / 400))


def rate(results):
    games = sum(w + d + l for _, w, d, l in results)
    points = sum(w + d / 2 for _, w, d, _ in results)
    if not 0 < points < games:
        sys.exit(f"no rating from a score of {points}/{games}")

    low, high = 0.0, 5000.0
    while high - low > 0.01:
        elo = (low + high) / 2
        if sum((w + d + l) * expected(elo, o) for o, w, d, l in results) < points:
            low = elo
        else:
            high = elo

    variance = slope = 0.0
    for opponent, w, d, l in results:
        n = w + d + l
        variance += w + d / 4 - (w + d / 2) ** 2 / n
        e = expected(elo, opponent)
        slope += n * e * (1 - e) * math.log(10) / 400
    return round(elo), round(1.96 * math.sqrt(variance) / slope), games


def tag(commit):
    command = ["git", "tag", "--points-at", commit]
    return subprocess.run(command, capture_output=True, text=True).stdout.partition("\n")[0]


def draw(rows):
    rows = [{**row, "tag": tag(row["commit"])} for row in rows]
    rows = [row for row in rows if row["tag"]]
    if not rows:
        return svg(['<text x="400" y="200" text-anchor="middle">No rated version yet</text>'])

    points = [(int(row["elo"]), int(row["margin"])) for row in rows]
    low = min(elo - margin for elo, margin in points)
    high = max(elo + margin for elo, margin in points)
    step = next((s for s in (25, 50, 100, 200) if high - low <= 5 * s), 500)
    low = low // step * step
    high = -(-high // step) * step
    slot = (RIGHT - LEFT) / len(rows)
    every = math.ceil(64 / slot)

    def y(elo):
        return round(BOTTOM - (elo - low) / (high - low) * (BOTTOM - TOP), 1)

    grid, bars, dots, line = [], [], [], []
    for elo in range(low, high + 1, step):
        grid.append(f'<path d="M{LEFT} {y(elo)}H{RIGHT}" stroke="#e7e7e7"/>')
        grid.append(f'<text x="{LEFT - 8}" y="{y(elo) + 4}" text-anchor="end">{elo}</text>')
    for i, (row, (elo, margin)) in enumerate(zip(rows, points)):
        x = round(LEFT + slot * (i + 0.5), 1)
        line.append(f"{x},{y(elo)}")
        bars.append(f'<path d="M{x} {y(elo + margin)}V{y(elo - margin)}" stroke="#666666"/>')
        dots.append(f'<circle cx="{x}" cy="{y(elo)}" r="4" fill="#257de0"/>')
        if (len(rows) - 1 - i) % every == 0:
            dots.append(f'<text x="{x}" y="374" text-anchor="middle">{row["tag"]}</text>')

    elo, margin = points[-1]
    return svg([
        f'<text x="{RIGHT}" y="32" font-size="14" fill="#191919" text-anchor="end">'
        f"Latest: {elo} ± {margin}</text>",
        *grid,
        *bars,
        f'<polyline points="{" ".join(line)}" fill="none" stroke="#257de0" stroke-width="2"/>',
        *dots,
    ])


def svg(content):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        'font-family="sans-serif" font-size="12" fill="#666666">',
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#ffffff"/>',
        '<text x="24" y="32" font-size="16" fill="#191919">Estimated Elo</text>',
        *content,
        "</svg>\n",
    ])


def main():
    if len(sys.argv) != 4:
        sys.exit(f"usage: {sys.argv[0]} <results> <directory> <commit>")
    source, directory, commit = sys.argv[1:]
    results = [tuple(map(int, line.split())) for line in Path(source).read_text().splitlines()]
    elo, margin, games = rate(results)
    print(f"{commit}: {elo} ± {margin} Elo ({games} games)")

    history = Path(directory, "ratings.csv")
    rows = []
    if history.exists():
        with history.open(newline="") as file:
            rows = [row for row in csv.DictReader(file) if row["commit"] != commit]
    rows.append(dict(zip(FIELDS, (commit, elo, margin, games))))
    with history.open("w", newline="") as file:
        writer = csv.DictWriter(file, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    Path(directory, "rating.svg").write_text(draw(rows), encoding="utf-8")


if __name__ == "__main__":
    main()
