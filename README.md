# KDP Sudoku Lite

Free, offline Python script that makes printable **sudoku puzzles with answer pages**, every puzzle verified to
have **exactly one solution**.

```
pip install -r requirements.txt
python sudoku_lite.py 30 sudoku.pdf --size 9 --clues 32 --title "My Sudoku Book"
```

- Sizes 4x4, 6x6 and 9x9 (fewer clues = harder)
- A solver counts the solutions of every puzzle before it is used, so there are no broken puzzles
- Answers at the back, 4 per page
- Fonts embedded in the PDF
- Same `--seed` gives the same puzzles; change it for a new set

## Making a book for Amazon KDP?

This free script makes a plain 8.5x11 PDF. The full **KDP Puzzle Book Builder** makes a print-ready paperback
interior and checks it against KDP's rules before you upload:

- every KDP trim size (5x8 to 8.5x11), with or without bleed
- inside (gutter) margin chosen from the final page count, on the correct side of left and right pages
- 24-page minimum and maximum checks, embedded fonts, no text under 7 pt
- **word search** (themes or your own lists, each word appears exactly once) and **mazes** (exactly one route)
- title page, how-to-play page, page numbers and a preflight report

[KDP Puzzle Book Builder on Capafy](https://capafy.ai/agent/6956023236)

## Tests

```
python -m unittest discover -s tests
```

## License

MIT, see [LICENSE](LICENSE).
