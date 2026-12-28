# Bounds check elimination

With `--pass=bounds.remove=on`, `dadoc` leaves out a bounds check where it can prove that the check
cannot fail, in dev and release builds, native and web. It is off unless asked for.

```dado
i64 total([]const i64 xs):
    i64 n = 0
    for i in 0..<#len(xs):
        n += xs[i]      // `i` is a position of `xs`: no check

    return n
```

The proof uses the checks already passed, the conditions of `if` and `for`, the types of the
values, and what a loop keeps true from one pass to the next. A check the compiler cannot prove
stays.

## What a trap looks like

A check that can fail is left as it was. A program that goes out of bounds stops at the same
place, with the same message, position and exit status, with the pass on or off.

- `--full-trace`, `dado test` and `--debug`: the pass runs. No check moves, so the stack a trap
  prints is the same.
- `--sanitize`: the pass runs. Where a view may have been freed, the check for that stays and only
  the bounds part of it goes.
- `--emit=ir` prints the intermediate form as it is before the pass.

## The switch

- `--pass=bounds.remove=on` runs it; without it, or with `--passes=off`, every check stays.
- `--bounds-audit=<file>` keeps every check and writes to `<file>` one line for each: its place,
  its kind (0 an index, 8 an index under `&`), and `proved` or `kept`.

## What it does not touch

Script code, `#c.inline` and the functions that hold one, checks of other kinds (conversions, bit
widths, null references), and functions of a program that did not compile cleanly.
