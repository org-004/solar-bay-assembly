# Where clang-tidy's time goes on a change reaching 79 units (run 269)

Branch record only; nothing here is on main. `tidy.py --base b18a079` on `780cfe3`'s tree,
79 units, `--jobs 3`, clang-tidy 18, one 4-core slot. CPU-s per unit from `wait4` rusage.

| part | CPU-s | share |
|---|---|---|
| whole clang-tidy, 79 units | 1,647.6 | 100% |
| front end (parse, Sema), main file + headers | 207.3 | 12.6% |
| of which headers only | 171.9 | 10.4% |
| AST-matcher checks, all | 431.3 | 26.2% |
| of which on header declarations | 399.3 | 24.2% |
| clang-analyzer-* | 1,022.0 | 62.0% |
| of which on header-only units | 25.1 | 1.5% |

Headers repeated in every unit: 596.3 CPU-s (36.2%); 98.5% of their preprocessed lines are
system or external headers. Scripts: `prof.py` (modes full, noanalyzer, analyzer, frontend
and `hdr-*` on a unit reduced to its `#include` lines), `lines.py`, `ctwrap.py`, `phase.sh`.
