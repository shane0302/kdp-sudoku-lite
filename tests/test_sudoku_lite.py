"""python -m unittest discover -s tests"""
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import sudoku_lite as sl  # noqa: E402


def valid_solution(sol):
    n = len(sol)
    br, bc = sl.BOX[n]
    full = list(range(1, n + 1))
    return (all(sorted(r) == full for r in sol)
            and all(sorted(sol[i][j] for i in range(n)) == full for j in range(n))
            and all(sorted(sol[r][c] for r in range(r0, r0 + br) for c in range(c0, c0 + bc)) == full
                    for r0 in range(0, n, br) for c0 in range(0, n, bc)))


class SudokuLiteTests(unittest.TestCase):
    def test_every_size_has_exactly_one_solution(self):
        rng = random.Random(11)
        for n in (4, 6, 9):
            puz, sol = sl.make_sudoku(rng, n)
            self.assertTrue(valid_solution(sol))
            self.assertEqual(sl.count_solutions(puz), 1)
            self.assertTrue(all(puz[r][c] in (0, sol[r][c]) for r in range(n) for c in range(n)))

    def test_empty_grid_is_not_unique(self):
        self.assertEqual(sl.count_solutions([[0] * 4 for _ in range(4)]), 2)

    def test_pdf_pages_and_embedded_fonts(self):
        from pypdf import PdfReader
        out = Path(tempfile.mkdtemp()) / "s.pdf"
        sl.build(5, out, seed=3)
        r = PdfReader(str(out))
        self.assertEqual(len(r.pages), 1 + 5 + 2)            # title + puzzles + answer pages (4 per page)
        for page in r.pages:
            for _, ref in (page["/Resources"].get("/Font") or {}).items():
                f = ref.get_object()
                desc = f["/DescendantFonts"][0].get_object()["/FontDescriptor"] if "/DescendantFonts" in f \
                    else f.get("/FontDescriptor")
                self.assertIsNotNone(desc, f["/BaseFont"])
                self.assertTrue(any(k in desc.get_object() for k in ("/FontFile", "/FontFile2", "/FontFile3")))

    def test_same_seed_same_puzzles(self):
        a = sl.make_sudoku(random.Random(5))
        b = sl.make_sudoku(random.Random(5))
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
