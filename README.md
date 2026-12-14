# Balanced pairs in posets of height at most three and in prescribed antichains

**Peiwei Wu** ([0009-0008-3096-1669](https://orcid.org/0009-0008-3096-1669)) and **Qian Peng** ([0009-0009-2486-2485](https://orcid.org/0009-0009-2486-2485), [corresponding author](mailto:qianpeng@student.unimelb.edu.au))

[Preprint](main.pdf) · [LaTeX](main.tex) · [Repository](https://github.com/zxcipo753/poset-height3-one-third-two-thirds) · Release v1.1.0 · December 15, 2026

## Results

A pair is balanced if the probability that its first member precedes its second in a uniformly random linear extension lies in the closed interval $[1/3,2/3]$.

* Every finite non-chain of height at most three has a balanced pair. Height counts the elements in a longest chain. The proof covers every order size independently of prior censuses and large-order theorems.
* At arbitrary height, let $S$ be a specified antichain of size $h\ge2$. Write $D(v)$ and $U(v)$ for the strict predecessor and successor sets. If $n-\min_{v\in S}|D(v)|-\min_{v\in S}|U(v)|\le 2h-1$, there is a balanced pair **in** $S$. The minima can occur at different vertices. The four-element example in Section 4 shows why the uniform bound cannot be raised to $2h$.
* A finite non-chain also has a balanced pair if deleting at most one vertex leaves a series-parallel order (Theorem 3(ii)). Proposition 8.2 finds an almost twin pair in the original order, even when restoring the exceptional vertex destroys the module. The balanced pair can be different.

## Attribution and proof details

**Theorem 3(i) is Ben Boren's theorem.** [*The 1/3–2/3 Conjecture for Posets Partitionable into a Chain and a Weak Order*](https://github.com/benboren/chain-weak-order-1323), Theorem 1.1 (29 November 2026), covers arbitrary cross-comparisons consistent with transitivity. Boren also gives a [Lean 4 formalization](https://github.com/benboren/chain-weak-order-1323/blob/main/ChainWeakOrder.lean). Section 8 follows his first-block analysis, gives a numerical insertion bound in Lemma 8.1 and uses a direct exchange at contact.

**Theorem 4 and its dual follow from a stronger one-sided theorem.** In [*Balanced Pairs at the Boundary of a Finite Poset*](https://zenodo.org/records/24357683/files/Boundary_Balance_in_Finite_Posets.pdf) ([Zenodo, 19 November 2026](https://doi.org/10.5281/zenodo.24357683)), Kevin Fathi's Theorem 6.1 locates a balanced pair among vertices with at most eight predecessors in the residual order if their incomparability degrees are at most nine. Our nonempty poset has no least element, so no initial chain is removed. Our bound of five for vertices with at most fifteen predecessors implies his hypothesis. Reversal gives the dual. The seven-element antichain meets his bound and fails ours.

Our compact twelve-level certificate is independent of Fathi's computation. The first-exit law and reversal bounds appear in his Lemma 14.1 and proof of Theorem 14.2. Leo Gao's [“Exact prefix certificates”](https://github.com/Leo66Gao/solved-conjectures/blob/main/25-poset-balance/paper.tex) use fixed-size cuts. We restrict cuts by the number of possible future incomparable vertices and add omission columns. In Section 6, Fathi's Theorem 9.1 supplies the insertion law, proved again here. Our weighted path inequalities cover every deadline permutation and include a terminal rank penalty for four and five chosen minima.

The paper explains how to choose the rational slot profiles by linear feasibility and derives the path weights from first-order cancellation. The certificates are checked by exact arithmetic. The two endpoint checks now compare each full row, including the unique maximizing index and the strictly positive slack.

## Reproduce the finite checks

From the repository root run

```sh
python3 -O -I -W error -B verify_all.py
```

The checks use only the Python standard library and were tested on CPython 3.9.7. The runner resolves the scripts relative to its own path. It rejects assertions and floating-point literals in the nine verifiers, then runs each in a separate process in `scripts/` with `-O -I -W error -B`. A failed check stops the run with nonzero status. A successful run ends with `All nine scripts passed.`

| Script | Calculation |
| --- | --- |
| `verify_extensions.py` | Counts extensions by paths on ideals and checks all 5,231 natural orders through size six. |
| `verify_geometry.py` | Checks rational constants, an interval mesh and geometric identities on 407 small orders. |
| `verify_deadlines.py` | Checks 2,380, 3,876 and 7,315 lists for four, five and six minima. |
| `verify_slots.py` | Checks all 133,988 edge inequalities for antichain sizes five through eight. |
| `verify_antichain.py` | Checks 8, 273 and 37,960 marked patterns for sizes two through four, and all 17 and 19 endpoint indices for sizes nine and ten. The unique maximizers are 10 and 11, with slacks $1/63$ and $41/420$. |
| `verify_height.py` | Counts 27,514 terminal patterns, including two chains. All 27,512 non-chains pass the pair test. The second count covers the 427 non-chains with acyclic exchange implications. |
| `verify_windows.py` | Tests chain windows and the insertion bound on finite examples. |
| `verify_prefix.py` | Exhausts the one-sided degree search through its empty twelfth level. Its extension counter is also used independently of that search. |
| `verify_obstructions.py` | Tests structural examples and negative controls. |

Section 9 separates the exact finite certificates from diagnostic examples. The radial and continuous interval inequalities, deadline reductions and conditioning identities are proved in the text. The programs do not formally verify those arguments.

## Build the paper

With Tectonic installed, run `tectonic main.tex` in the repository root. The bibliography is part of the source. The PDF build and the finite checks are independent.

## Author contributions and use of AI

Peiwei Wu and Qian Peng conceived the research program, shaped the mathematical framework and proof strategy, and take responsibility for the content of the paper. An AI assistant (Antigravity) contributed to proof exploration, verification scripting, and manuscript drafting.
