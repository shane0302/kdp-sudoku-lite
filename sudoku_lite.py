"""KDP Sudoku Lite: printable sudoku puzzles with answers, every puzzle checked to have exactly one solution.

Usage:
    python sudoku_lite.py COUNT OUTPUT.pdf [--size 9] [--clues 32] [--seed 1] [--title "My Sudoku Book"]

Free and offline. Makes a simple 8.5x11 PDF (one puzzle per page, answers at the back) with embedded fonts.
For a KDP-ready paperback interior (trim sizes, bleed, gutter by page count, 24-page minimum check, word search
and mazes, preflight report), see the full KDP Puzzle Book Builder: https://capafy.ai/agent/6956023236
"""
import argparse
import random
import sys
from pathlib import Path

import reportlab
from reportlab.lib.colors import Color, black
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

BOX = {4: (2, 2), 6: (2, 3), 9: (3, 3)}
IN = 72.0
GRAY = Color(0.55, 0.55, 0.55)


def candidates(g, n, r, c):
    br, bc = BOX[n]
    used = set(g[r]) | {g[i][c] for i in range(n)}
    r0, c0 = r - r % br, c - c % bc
    used |= {g[i][j] for i in range(r0, r0 + br) for j in range(c0, c0 + bc)}
    return [v for v in range(1, n + 1) if v not in used]


def count_solutions(grid, limit=2):
    """How many solutions the grid has, stopping at `limit`."""
    n = len(grid)
    g = [row[:] for row in grid]
    found = 0

    def solve():
        nonlocal found
        best = None
        for r in range(n):
            for c in range(n):
                if g[r][c] == 0:
                    cand = candidates(g, n, r, c)
                    if not cand:
                        return
                    if best is None or len(cand) < len(best[2]):
                        best = (r, c, cand)
        if best is None:
            found += 1
            return
        r, c, cand = best
        for v in cand:
            g[r][c] = v
            solve()
            if found >= limit:
                break
        g[r][c] = 0
    solve()
    return found


def full_grid(n, rng):
    g = [[0] * n for _ in range(n)]

    def fill(k):
        if k == n * n:
            return True
        r, c = divmod(k, n)
        cand = candidates(g, n, r, c)
        rng.shuffle(cand)
        for v in cand:
            g[r][c] = v
            if fill(k + 1):
                return True
        g[r][c] = 0
        return False
    fill(0)
    return g


def make_sudoku(rng, n=9, clues=None):
    """Return (puzzle, solution). Cells are removed only while the solution stays unique."""
    target = clues if clues is not None else {4: 6, 6: 14, 9: 32}[n]
    sol = full_grid(n, rng)
    puz = [row[:] for row in sol]
    cells = [(r, c) for r in range(n) for c in range(n)]
    rng.shuffle(cells)
    filled = n * n
    for r, c in cells:
        if filled <= target:
            break
        keep, puz[r][c] = puz[r][c], 0
        if count_solutions(puz) != 1:
            puz[r][c] = keep
        else:
            filled -= 1
    return puz, sol


def draw(c, grid, x, y, side, solution=None):
    n = len(grid)
    br, bc = BOX[n]
    cell = side / n
    for i in range(n + 1):
        c.setLineWidth(2 if i % br == 0 else 0.6)
        c.line(x, y + i * cell, x + side, y + i * cell)
        c.setLineWidth(2 if i % bc == 0 else 0.6)
        c.line(x + i * cell, y, x + i * cell, y + side)
    size = max(cell * 0.55, 7)
    c.setFont("Vera", size)
    for r in range(n):
        for col in range(n):
            v = grid[r][col] or (solution[r][col] if solution else 0)
            if v:
                c.setFillColor(black if grid[r][col] else GRAY)
                c.drawCentredString(x + (col + 0.5) * cell, y + side - (r + 0.5) * cell - size * 0.35, str(v))
    c.setFillColor(black)


def build(count, out, size=9, clues=None, seed=1, title="Sudoku"):
    if size not in BOX:
        raise SystemExit("size must be 4, 6 or 9")
    rng = random.Random(seed)
    puzzles = [make_sudoku(rng, size, clues) for _ in range(count)]
    fonts = Path(reportlab.__file__).parent / "fonts"
    pdfmetrics.registerFont(TTFont("Vera", str(fonts / "Vera.ttf")))
    pdfmetrics.registerFont(TTFont("VeraBd", str(fonts / "VeraBd.ttf")))
    W, H, m = 8.5 * IN, 11 * IN, 0.75 * IN
    c = canvas.Canvas(str(out), pagesize=(W, H), initialFontName="Vera")   # Vera is embedded; Helvetica is not
    c.setTitle(title)
    c.setFont("VeraBd", 28)
    c.drawCentredString(W / 2, H * 0.6, title)
    c.showPage()
    for i, (puz, _) in enumerate(puzzles, 1):
        c.setFont("VeraBd", 18)
        c.drawCentredString(W / 2, H - m - 10, f"Sudoku #{i}")
        side = W - 2 * m
        draw(c, puz, m, H - m - 40 - side, side)
        c.setFont("Vera", 9)
        c.drawCentredString(W / 2, m / 2, str(i + 1))
        c.showPage()
    for start in range(0, count, 4):
        c.setFont("VeraBd", 16)
        c.drawCentredString(W / 2, H - m, "Answers")
        cw, ch = (W - 2 * m) / 2, (H - 2 * m - 40) / 2
        for k, (puz, sol) in enumerate(puzzles[start:start + 4]):
            col, row = k % 2, k // 2
            ax, ay = m + col * cw, H - m - 40 - (row + 1) * ch
            c.setFont("VeraBd", 10)
            c.drawString(ax + 6, ay + ch - 14, f"#{start + k + 1}")
            side = min(cw, ch - 24) * 0.9
            draw(c, puz, ax + (cw - side) / 2, ay + (ch - 24 - side) / 2, side, solution=sol)
        c.showPage()
    c.save()
    return puzzles


def main(argv):
    ap = argparse.ArgumentParser(description="Printable sudoku puzzles with answers (unique solutions).")
    ap.add_argument("count", type=int)
    ap.add_argument("output")
    ap.add_argument("--size", type=int, default=9)
    ap.add_argument("--clues", type=int, default=None)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--title", default="Sudoku")
    a = ap.parse_args(argv[1:])
    if not 1 <= a.count <= 500:
        raise SystemExit("count must be between 1 and 500")
    build(a.count, a.output, a.size, a.clues, a.seed, a.title)
    print(f"Wrote {a.output}: {a.count} sudoku puzzles ({a.size}x{a.size}), each with exactly one solution, "
          f"answers at the back.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
