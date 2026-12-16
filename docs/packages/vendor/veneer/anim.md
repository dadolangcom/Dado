<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/anim

package anim — the animation engine: timing functions,
transform matrices, interpolation of computed values, CSS animations and
transitions on a document timeline, their events, and the wake-up time a
host needs. It knows computed values (css/computed) and nothing of style,
layout or the DOM: effects are keyed by `key_of(element, target)`.

## Declarations

119 declarations, 77 public.

* `type Ease` — A timing function with its linear() stops owned (so it outlives the style store).
* `Ease ease_of(^const computed.StyleStore st, computed.Easing e)` — `e` (whose linear() stops are in `st`) as an Ease (heap).
* `void free_ease(^Ease x)`
* `f64 cubic_bezier(f64 x1, f64 y1, f64 x2, f64 y2, f64 x)` — cubic-bezier(x1, y1, x2, y2) at input `x` (Easing 2 §2.2), extrapolated…
* `f64 steps(i32 n, computed.StepPosition pos, f64 x, bool before)` — steps(n, pos) at input `x` with the before flag (Easing 2 §2.3).
* `f64 linear_points([]computed.EasingStop pts, f64 x)` — linear(<stops>) at input `x` (Easing 2 §2.1.2).
* `f64 ease(^const Ease e, f64 x, bool before)` — The output progress of timing function `e` at input progress `x`.
* `enum u8 EventKind` — Event kinds (Transitions 1 §6, Animations 1 §4).
* `type Event` — One event to dispatch to `key`'s element: the animation name or the…
* `[]const char8 event_type(EventKind k)` — The DOM name of an event kind.
* `const i32 TARGET_ELEMENT = 0` — An effect target: the element, or one of its pseudo-elements.
* `const i32 TARGET_BEFORE = 1`
* `const i32 TARGET_AFTER = 2`
* `const i32 TARGET_MARKER = 3`
* `u64 key_of(base.ElementKey el, i32 target)` — The key of element `el` and target. An element's key is its node's…
* `base.ElementKey element_of_key(u64 key)` — The element of a key made by `key_of`.
* `i32 target_of_key(u64 key)`
* `[]const char8 pseudo_name(u64 key)` — "::before" and so on for an event's pseudoElement ("" for the element).
* `type PropSet` — A set of physical longhands.
* `void set_add(^PropSet s, props.PropId p)`
* `bool set_has(^const PropSet s, props.PropId p)`
* `type Keyframe` — One keyframe: its offset (0..1), its timing function (the animation's…
* `type Timing` — The timing of one animation (from the element's animation-* lists).
* `type Animation` — A running CSS animation.
* `type Transition` — A running CSS transition of one property.
* `type Slot` — A place in the document's store a list value is rewritten in, frame after frame.
* `type Engine`
* `ref Engine new_engine()` — A new engine on the heap (free with `free_engine`).
* `void free_engine(ref Engine e)`
* `void clear_events(^Engine e)` — Forgets the events taken.
* `bool has_effects(^Engine e, u64 key)` — Whether `key` has an animation or transition (running or not).
* `bool idle(^Engine e)` — Whether anything runs at all.
* `type Progress` — What timing gives at one moment.
* `Progress progress_at(Timing t, f64 local)`
* `void begin_element(^Engine e, u64 key)` — Starts a restyle of `key`: its animations are unseen until synced.
* `i32 sync_animation(^Engine e, u64 key, []const char8 name, i32 index, Timing t, ^const computed.StyleStore st, computed.Easing ease, ^const computed.ComputedStyle base)` — The animation `name` at position `index` of `key`'s animation-name list,…
* `void set_frames(^Engine e, i32 i, []const Keyframe frames, ^const computed.StyleStore st)` — Replaces animation `i`'s keyframes (sorted by offset; their styles' lists…
* `void end_element(^Engine e, u64 key)` — Ends a restyle of `key`: animations it no longer has are cancelled.
* `void drop_element(^Engine e, u64 key)` — Drops every effect of `key` (the element left the document, or got display: none).
* `bool same_value(props.PropId p, ^const computed.StyleStore sa, ^const computed.ComputedStyle a, ^const computed.StyleStore sb, ^const computed.ComputedStyle b)` — Whether `p` has the same value in `a` (store `sa`) and `b` (store `sb`).
* `void update_transitions(^Engine e, u64 key, ^const computed.StyleStore st, ^const computed.ComputedStyle before, ^const computed.ComputedStyle after)` — Starts, reverses or cancels transitions of `key` for a style change from…
* `const u8 TOUCH_COMPOSITED = 2` — What `apply` touched, by class: Composited, Paint, Restyle bits (1 << class).
* `const u8 TOUCH_PAINT = 4`
* `const u8 TOUCH_RESTYLE = 8`
* `void set_epoch(^Engine e, i64 epoch)` — Tells the engine the document's store was replaced (`epoch` changes with…
* `u8 apply(^Engine e, u64 key, ^computed.StyleStore st, ^computed.ComputedStyle s, u8 mask, f32 ref_w, f32 ref_h)` — Writes the current values of `key`'s effects into `s` (lists into store…
* `void tick(^Engine e, f64 now)` — Advances the timeline to `now` (ms): events for every phase and…
* `ref []u64 active_keys(^Engine e)` — The keys of every element with an effect that has a value now.
* `ref []u64 take_restyles(^Engine e)` — Takes the keys whose effects started or ended (their flags change: restyle them).
* `u8 classes_of(^Engine e, u64 key)` — The classes of the properties `key`'s running effects animate (TOUCH_* bits).
* `f64 next_change(^Engine e, f64 now)` — The next timeline time after `now` at which an effect changes phase or…
* `bool changing(^Engine e, u64 key)` — Whether `key` has an effect that is changing its value at `now` (in its…
* `base.Color text_color(^const computed.ComputedStyle s)` — A copy of the base colour used where currentcolor needs one.
* `enum u8 PropClass` — How a frame applies an animated property.
* `PropClass class_of(props.PropId p)` — The class of physical longhand `p`.
* `bool interpolable(props.PropId p)` — Whether `p` interpolates smoothly (else it is discrete: it flips at 50%,…
* `bool is_list_prop(props.PropId p)` — Whether `p`'s computed value refers to store lists (font-family,…
* `type Ictx` — What one interpolation needs besides the two values: the colours that…
* `base.Color mix_color(base.Color a, base.Color b, f64 t)` — Colours: premultiplied sRGB (Chrome's space for legacy colours).
* `computed.TransformOp to_primitive(computed.TransformOp op)` — `op` in its primitive's general form: Translate3d, Scale3d, Rotate, Skew;…
* `computed.TransformOp identity_of(computed.TransformOp op)` — The identity function of `op`'s primitive.
* `void mix_transforms(^const computed.StyleStore sa, computed.ListRef la, ^const computed.StyleStore sb, computed.ListRef lb, f64 t, ^Ictx k)` — Interpolates transform lists `la` (store `sa`) and `lb` (store `sb`)
* `void interpolate(props.PropId p, ^const computed.StyleStore sa, ^const computed.ComputedStyle a, ^const computed.StyleStore sb, ^const computed.ComputedStyle b, f64 t, ^computed.ComputedStyle out, ^Ictx k)` — Writes physical longhand `p` of `out` as `a` (store `sa`) and `b` (store…
* `type Mat4` — A 4×4 matrix, row-major, acting on column vectors.
* `Mat4 mat_identity()`
* `Mat4 mat_mul(Mat4 a, Mat4 b)`
* `base.Affine flatten(Mat4 m)` — The 2D affine part of `m`.
* `Mat4 from_affine(base.Affine a)`
* `Mat4 rotation3d(f64 x, f64 y, f64 z, f64 deg)` — The rotation by `deg` about axis (x, y, z) (normalised; a zero axis is no rotation).
* `Mat4 op_mat4(computed.TransformOp op, f32 w, f32 h, ^const computed.CalcStore calc)` — The matrix of one transform function, percentages against a reference…
* `Mat4 list_mat4([]const computed.TransformOp ops, f32 w, f32 h, ^const computed.CalcStore calc)` — The matrix of a list of functions (the first applied last).
* `base.Affine list_affine(^const computed.StyleStore st, computed.ListRef l, f32 w, f32 h)` — The transform list `l` of store `st` as a flattened matrix.
* `base.Affine style_affine(^const computed.StyleStore st, ^const computed.ComputedStyle s, f32 w, f32 h, f32 ox, f32 oy)` — The whole transformation matrix of style `s` (Transforms 2 §6.1) for a…
* `type Decomp2`
* `Decomp2 decompose2(base.Affine a)`
* `base.Affine recompose2(Decomp2 d)`
* `base.Affine interpolate_affine(base.Affine from, base.Affine to, f64 t)` — Matrix interpolation by decomposition (Transforms 1).
