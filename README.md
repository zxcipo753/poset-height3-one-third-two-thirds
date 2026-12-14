# Balanced pairs in posets of height at most three and in prescribed antichains

**Peiwei Wu** ([0009-0008-3096-1669](https://orcid.org/0009-0008-3096-1669)) and **Qian Peng** ([0009-0009-2486-2485](https://orcid.org/0009-0009-2486-2485), [corresponding author](mailto:qianpeng@student.unimelb.edu.au))

[Preprint](main.pdf) · [LaTeX](main.tex) · [Repository](https://github.com/zxcipo753/poset-height3-one-third-two-thirds) · Release 1.0.0 · December 15, 2026

## Results

A pair is balanced if the probability that its first member precedes its second in a uniformly random linear extension lies in the closed interval $[1/3,2/3]$.

* Every finite non-chain of height at most three has a balanced pair. Height counts the elements in a longest chain. The proof covers every order size independently of prior censuses and large-order theorems.
* At arbitrary height, let $S$ be a specified antichain of size $h\ge2$. Write $D(v)$ and $U(v)$ for the strict predecessor and successor sets. If $n-\min_{v\in S}|D(v)|-\min_{v\in S}|U(v)|\le 2h-1$, there is a balanced pair **in** $S$. The minima can occur at different vertices. The four-element example in Section 4 shows why the uniform bound cannot be raised to $2h$.
* Section 8 proves balance for non-chains that split into a chain and a weak order with arbitrary cross-comparisons, and for non-chains that become series-parallel after at most one deletion. A nonempty order with no least element also has a balanced pair if every vertex with at most 15 predecessors has at most five incomparable partners. The dual result holds as well.

## Reproduce the finite checks

From the repository root run

```sh
python3 -B verify_all.py
```

The checks use only the Python standard library and were tested on CPython 3.9.7. The runner resolves the scripts relative to its own path. It rejects assertions and floating-point literals in the nine verifiers, then runs each in a separate process in `scripts/` with `-O -I -W error -B`. A failed check stops the run with nonzero status. A successful run ends with `All nine scripts passed.`

| Script | Calculation |
| --- | --- |
| `verify_extensions.py` | Counts extensions by paths on ideals and checks all 5,231 natural orders through size six. |
| `verify_geometry.py` | Checks rational constants, an interval mesh and geometric identities on 407 small orders. |
| `verify_deadlines.py` | Checks 2,380, 3,876 and 7,315 lists for four, five and six minima. |
| `verify_slots.py` | Checks all 133,988 edge inequalities for antichain sizes five through eight. |
| `verify_antichain.py` | Checks 8, 273 and 37,960 marked patterns for sizes two through four, and the endpoint moments for sizes nine and ten. |
| `verify_height.py` | Counts 27,514 terminal patterns, including two chains. All 27,512 non-chains pass the pair test. The second count covers the 427 non-chains with acyclic exchange implications. |
| `verify_windows.py` | Tests chain windows and the insertion bound on finite examples. |
| `verify_prefix.py` | Exhausts the one-sided degree search through its empty twelfth level. Its extension counter is also used independently of that search. |
| `verify_obstructions.py` | Tests structural examples and negative controls. |

Section 9 separates the exact finite certificates from diagnostic examples. The radial and continuous interval inequalities, deadline reductions and conditioning identities are proved in the text. The programs do not formally verify those arguments.

## Build the paper

With Tectonic installed, run `tectonic main.tex` in the repository root. The bibliography is part of the source. The PDF build and the finite checks are independent.

## Author contributions and use of AI

Peiwei Wu and Qian Peng conceived the research program, shaped the mathematical framework and proof strategy, and take responsibility for the content of the paper. An AI assistant (Antigravity) contributed to proof exploration, verification scripting, and manuscript drafting.
