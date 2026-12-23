# Correctness suite: agreement with the reference semantics R

97 cases; 4 ambiguous.
TP/FN: R requires a report; FP/TN: R requires none. Precision = TP/(TP+FP), recall = TP/(TP+FN), on this curated suite only.

| Variant | Mode | TP | FP | TN | FN | Not run | Precision | Recall | FN cases | FP cases |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline | typed | 13 | 11 | 37 | 27 | 5 | 0.542 | 0.325 | B1 B2 B3 B4 B5 B6 B7 B8 B9 B10 C2 C3 C6 C8 C11 C13 C15 F1 F2 G2 G4 G6 H1 H8 H9 K7 L1 | A7 A9 A10 A12 C12 D1 D2 D3 D4 D6 L3 |
| baseline | untyped | 8 | 16 | 64 | 0 | 5 | 0.333 | 1.000 |  | A7 A9 A10 A12 C4 C5 C12 C19 C16 D1 D2 D3 D4 D6 H7 L3 |
| v1.0.0 | typed | 34 | 14 | 37 | 5 | 3 | 0.708 | 0.872 | B8 B9 C15 H8 L1 | A7 C1 C7 C9 C14 C18 D1 D2 D3 D4 D5 D6 F4 K3 |
| v1.0.0 | untyped | 0 | 0 | 0 | 0 | 97 | n/a | n/a |  |  |
| v1.1.0 | typed | 37 | 11 | 40 | 2 | 3 | 0.771 | 0.949 | C15 H8 | C1 C7 C14 C18 D1 D2 D3 D4 D6 F4 K3 |
| v1.1.0 | untyped | 0 | 0 | 0 | 0 | 97 | n/a | n/a |  |  |
| v1.2.0 | typed | 31 | 0 | 51 | 8 | 3 | 1.000 | 0.795 | C4 C5 C6 C8 C15 C19 H7 H8 |  |
| v1.2.0 | untyped | 0 | 0 | 0 | 0 | 97 | n/a | n/a |  |  |
| v1.3.0 | typed | 31 | 0 | 51 | 8 | 3 | 1.000 | 0.795 | C4 C5 C6 C8 C15 C19 H7 H8 |  |
| v1.3.0 | untyped | 0 | 0 | 0 | 0 | 97 | n/a | n/a |  |  |
| v2.0.0 | typed | 33 | 0 | 52 | 8 | 0 | 1.000 | 0.805 | C4 C5 C6 C8 C15 C19 H7 H8 |  |
| v2.0.0 | untyped | 8 | 0 | 85 | 0 | 0 | 1.000 | 1.000 |  |  |
| v2.0.0-restfix | typed | 34 | 0 | 52 | 7 | 0 | 1.000 | 0.829 | C4 C5 C8 C15 C19 H7 H8 |  |
| v2.0.0-restfix | untyped | 8 | 0 | 85 | 0 | 0 | 1.000 | 1.000 |  |  |
| v2.0.0-ctorfix | typed | 34 | 0 | 52 | 7 | 0 | 1.000 | 0.829 | C4 C5 C6 C8 C15 C19 H7 |  |
| v2.0.0-ctorfix | untyped | 8 | 0 | 85 | 0 | 0 | 1.000 | 1.000 |  |  |
| v2.0.0-usesitefix | typed | 36 | 0 | 52 | 5 | 0 | 1.000 | 0.878 | C6 C8 C15 H7 H8 |  |
| v2.0.0-usesitefix | untyped | 8 | 0 | 85 | 0 | 0 | 1.000 | 1.000 |  |  |
| v2.0.0-allfixes | typed | 39 | 0 | 52 | 2 | 0 | 1.000 | 0.951 | C8 H7 |  |
| v2.0.0-allfixes | untyped | 8 | 0 | 85 | 0 | 0 | 1.000 | 1.000 |  |  |

Ambiguous cases (reported by which variants, typed):

- C10 T as a non-final element of a rest tuple: reported by v1.0.0. R2 (tuple element) and R3 (parameter) disagree for a rest tuple
- G8 undeclared function (upstream test): reported by baseline. no receiving type parameter; TypeScript reports TS2304
- G9 identity alias used in a return type: reported by v1.0.0, v1.1.0, v1.2.0, v1.3.0, v2.0.0, v2.0.0-restfix, v2.0.0-ctorfix, v2.0.0-usesitefix, v2.0.0-allfixes. R judges the receiving declaration, not where the instantiation is used
- G10 Awaited<void>: reported by v1.0.0, v1.1.0, v1.2.0, v1.3.0, v2.0.0, v2.0.0-restfix, v2.0.0-ctorfix, v2.0.0-usesitefix, v2.0.0-allfixes. identity-like library alias
