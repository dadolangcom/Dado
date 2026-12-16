//@ flow/conditions 12
//@ ### An empty block says `pass`
//@
//@ A block is never empty: the `:` that opens one is followed by an
//@ indented line, so an arm, a loop body, a `case` or a function with
//@ nothing to do writes `pass`, the statement that does nothing:
//@
//@ ```dado
//@ package doc_sample
//@
//@ public i32 clamp_low(i32 n):
//@     i32 out = n
//@     if n < 0:
//@         out = 0
//@     else:
//@         pass
//@     return out
//@ ```
//@
//@ It is the one spelling. Assigning a place to itself, `x = x`, is not
//@ another: it does nothing, so it is linted (`LNT0606`), and the lint's
//@ help names `pass`.
