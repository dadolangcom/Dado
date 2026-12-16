# Pages that differ from Chrome on purpose

`tools/oracle/run_all.sh` compares every page with headless Chrome 153. These
differences are expected: Veneer follows the spec level SUBSET.md names, and
Chrome does not, or the subset deliberately differs.

| Page | Difference | Why |
|---|---|---|
| 009-block-intrinsic-sizes | `width: fit-content(120px)` → 123.9px here, 300px in Chrome | Sizing 3 §5.2 defines `fit-content(<lp>)` on `width`; Chrome 153 drops the declaration |
| 012-inline-vertical-align, 072-ua-phrasing | lines with `sub`/`sup` ~11px shorter here | the HTML Standard's UA sheet gives `sub, sup { line-height: normal }`; Chrome's doesn't |
| 031-visibility | a `visibility: collapse` flex item has no box here | Flexbox 1 §4.4 collapses it; Chrome treats it as `hidden` |
| 072-ua-phrasing | Chrome lists 4 `wbr` boxes | `wbr` is a break opportunity and generates no box (HTML §15.3.x) |
| 095-img-srcset-broken | broken images: boxes differ by up to 16px | Chrome's broken-image rendering (icon + alt in an inline box with its own border/padding) is approximated: we draw the 16×16 icon then the alt text inline |
| 075-ua-interactive | `legend` sits 6.9px lower, the fieldset is 2px taller | a rendered legend straddles the fieldset's top border (HTML §15.3.12), which no CSS can express; ours is a plain block |
