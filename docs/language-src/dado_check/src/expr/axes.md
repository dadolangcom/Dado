//@ types/views 22
//@ ### Writing several axes
//@
//@ `x y z w` and `r g b a` are the axes of a shape, its positions 0 to 3,
//@ whatever its slots are called; `v.zx` reads a new tuple of two of them.
//@ Wherever one axis can be assigned, several can: `c.rgb = v` stores one
//@ value per axis in the order written, so `c.zx = (a, b)` puts `a` in `z`.
//@
//@ ```dado
//@ package doc_sample
//@
//@ public [4]f32 brighten([4]f32 colour):
//@     [4]f32 c = colour
//@     c.rgb *= 1.5        // a single number on the right works
//@     c.xy = c.yx         // a swap
//@     return c
//@ ```
//@
//@ The place is worked out first, its index checked once, then the whole
//@ right side, then the stores: `n[f()].xyz = g()` runs `f` then `g`, an
//@ index fault or a failed `try` changes nothing, and `c.xy = c.yx` swaps.
//@ The rules of reading hold (one vocabulary, `ERR0516`; a view that
//@ contradicts the axes, `ERR0517`). Refused besides: an axis named twice
//@ (`c.xx = …`), a right side with another number of slots (`c.rgb = 0.5`),
//@ a constant or a value made where it is written, `&c.xy`, several axes as
//@ one place of `(c.xy, n) = …`, and an axis that owns what it holds (a
//@ `ref` or a map), which is assigned on its own. DadoScript writes several
//@ axes where it reads them, of a tuple with no declaration of its own; a
//@ Dado declaration's slots it reaches by name.
