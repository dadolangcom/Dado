# vendor:clipper2

A Dado port of [Clipper2](https://github.com/AngusJohnson/Clipper2) (Angus Johnson, Boost
Software License 1.0, `LICENSE`): boolean ops (Vatti sweep, PolyTree), offsetting (incl.
per-vertex and per-edge deltas), rectangle clipping, Minkowski sum/difference,
triangulation, simplify, and the D (f64) API. The port is Dado throughout: no C, no
`foreign` block, so it runs natively and on the web alike.

- **Use:** `import "vendor:clipper2"`; `subjects.boolean(clipper2.ClipType.Union,
  clipper2.FillRule.NonZero, open, clips, preserve_collinear)` and friends, results on
  the caller's allocator (`using` chooses it). `dado doc vendor:clipper2` prints the page,
  with a worked example.
- **Upstream pin:** `f9c5eb6e14a59f6f5d65fbfb3564519a561cf4fd` (2.0.1-16). `UPSTREAM` lists
  every divergence (P-1..P-26) and the test that holds it; `EQUIVALENT.ledger` is empty;
  `SUPPORTED.ops` names the 24 ops the oracle checks.
- **Tests:** the 19 `@test` files here (`dado test vendor:clipper2`, natively and with
  `--target=web`).
- **Provenance:** written as the toy-clipper2 port (its harness, oracle, corpus and
  generator are in that repository at commit `e9187fb`: `harness/`, `oracle/`, `corpus/`,
  `scripts/check.sh`), where it scored 2,957 / 2,957 everyday cases exact against
  upstream's C++ built as an oracle, over 24 ops. Those checks are not part of this
  repository; `UPSTREAM` and `SUPPORTED.ops` keep its terms (stages, corpus files) as the
  record of what was checked there.
- **Z-lane twins:** `engine*.dado` and `polytree.dado` hold each function that makes or
  carries a z twice, `<name>_plain` and `<name>_zon`, written from one template. A change
  to one twin is made to both.
