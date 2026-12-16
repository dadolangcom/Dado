<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/backends/raylib

Premultiplied-alpha blending that also holds on raylib's software renderer.

raylib's `BeginBlendMode` sets the GL blend function only when raylib is
built for OpenGL 3.3 / ES2 (`rlSetBlendMode` is empty under
GRAPHICS_API_OPENGL_11, which GRAPHICS_API_OPENGL_SOFTWARE also defines),
so on the software renderer (rlsw, PLATFORM_MEMORY builds) every draw kept
rlsw's initial SRC_ALPHA, ONE_MINUS_SRC_ALPHA: our premultiplied colours
were multiplied by alpha a second time (translucent fills, glyph coverage,
and the opacity-layer composite: 50% red over yellow gave (191,126,0), not
(255,127,0)).

So after `BeginBlendMode`, the backend also calls rlsw's own
`swBlendFunc` when the linked raylib has it. The symbol is referenced
weakly: a GL raylib does not define it, the reference stays null and only
`BeginBlendMode` acts. Weak references are an ELF feature; elsewhere (macOS,
Windows) the call is compiled out, and no software raylib is used there.
The batch is flushed first (`rlDrawRenderBatchActive`, in every raylib), as
`rlSetBlendMode` does, so queued draws keep the function they were made with.

## Declarations

177 declarations, 128 public.

* `void begin_premultiplied()` — Premultiplied blending (ONE, ONE_MINUS_SRC_ALPHA) from here on, on GL and on…
* `void end_premultiplied()` — Back to raylib's default straight-alpha blending.
* `raylib.Color premul(base.Color c)` — A colour as raylib bytes, premultiplied by its alpha (everything here is…
* `base.Rect to_device(^RaylibBackend b, base.Rect r)` — CSS px (the innermost transform level's local space) → target px.
* `base.Rect clip_top(^RaylibBackend b)` — The current clip, device px (the whole frame when the stack is empty).
* `void apply_scissor(^RaylibBackend b)` — Re-apply raylib's scissor for the clip stack's top (ClipMode.Scissor only).
* `void begin_state(^RaylibBackend b)` — What every drawing target needs after it is bound: premultiplied blending…
* `void clip_push(^RaylibBackend b, base.Rect r)`
* `void clip_pop(^RaylibBackend b)`
* `void paint_rect(^RaylibBackend b, base.Rect r, base.Color c)`
* `void paint_device_fill(^RaylibBackend b, base.Rect d, base.Color c)` — Fill device-px rect `d` (already clipped) with `c`.
* `void paint_quad(^RaylibBackend b, base.Point p0, base.Point p1, base.Point p2, base.Point p3, base.Color c)`
* `void draw_texture_clipped(^RaylibBackend b, raylib.Texture2D tex, base.Rect src, base.Rect dst, raylib.Color tint)` — Draw `src` of `tex` into the whole-pixel rectangle `dst` (same size as…
* `void paint_ellipse(^RaylibBackend b, base.Rect bounds, base.Color c)`
* `raylib.RenderTexture2D current_target(^RaylibBackend b)` — The render texture drawing goes to now: the innermost open layer's…
* `i32 acquire_rt(^RaylibBackend b)`
* `void composite(^RaylibBackend b, raylib.Texture2D tex, f32 o, bool flip)` — Draw `tex` (a render texture's colour, frame-sized) over the current…
* `void composite_rect(^RaylibBackend b, raylib.Texture2D tex, f32 o, bool flip, base.Rect r)` — Only the part of `tex` inside device rect `r` (whole pixels), drawn at the…
* `void layer_push(^RaylibBackend b, f32 opacity)`
* `void layer_pop(^RaylibBackend b)`
* `const i32 ATLAS_W = 1024` — Atlas width, and the height an atlas may grow to, in pixels.
* `const i32 ATLAS_MAX_H = 2048`
* `const i32 SUBPIXEL_STEPS = 4` — Subpixel positions per device pixel.
* `type Atlas` — A glyph atlas: an RGBA8 premultiplied image and its texture.
* `type GlyphSlot` — A cached glyph: where it is (`atlas` -1: nothing to draw), and its image's…
* `u64 glyph_key(i32 scale_idx, i32 font, u32 id, i32 lum, i32 bucket)` — The cache key of a glyph: scale index (6 bits), font handle (20 bits),…
* `i32 glyph_slot(^RaylibBackend b, i32 font, u32 id, f32 scale, i32 bucket, i32 lum)` — The slot of glyph `id` of font `font` at device scale `scale`, pen…
* `GlyphSlot pack_image(^RaylibBackend b, text.GlyphImage img, i32 lum)` — Copies glyph image `img` into an atlas, coverage corrected for luminance…
* `void mark_dirty(^Atlas at, i32 y0, i32 y1)` — Rows [y0, y1) of `at` changed: widen its dirty band.
* `(i32 atlas, i32 x, i32 y) place_in(^ref []Atlas list, i32 w, i32 h)` — Room for a `w` × `h` box in the atlases of `list`: the atlas and the box's…
* `void atlas_upload(^RaylibBackend b, i32 a)` — Upload atlas `a`'s pixels when they changed (`atlas_upload_at`).
* `void atlas_upload_at(^RaylibBackend b, ^Atlas at)` — Upload atlas `at` (a glyph or a mask atlas) when its pixels changed: only…
* `(f32 pen, i32 bucket) subpixel_pen(f32 px)` — The pen for a glyph at device x `px`: its whole pixel plus the quarter…
* `void glyphs_draw(^RaylibBackend b, []text.PlacedGlyph glyphs, base.Point origin, base.Color c)` — Draw placed glyphs (CSS px from `origin`, the left end of the baseline).
* `const u32 IMAGE_KEEP_FRAMES = 600` — Frames an image texture is kept without being drawn.
* `const i64 IMAGE_BUDGET = 268435456` — Texture bytes kept before textures unused in the last frame are dropped.
* `type ImageTex` — A cached image texture.
* `void paint_image(^RaylibBackend b, base.Rect dst, images.Image img, base.Rect src, f32 opacity)`
* `void images_frame_start(^RaylibBackend b)` — Releases image textures left unused (between frames): see the file comment.
* `void images_release(^RaylibBackend b)` — Releases every image texture.
* `const u8 MOD_SHIFT = 1` — Modifier bits (live.MOD_*: shiftKey, ctrlKey, altKey, metaKey).
* `const u8 MOD_CTRL = 2`
* `const u8 MOD_ALT = 4`
* `const u8 MOD_META = 8`
* `const i32 BUTTON_PRIMARY = 0` — Mouse buttons (DOM MouseEvent.button; live.BUTTON_* for the first three).
* `const i32 BUTTON_AUXILIARY = 1`
* `const i32 BUTTON_SECONDARY = 2`
* `const i32 BUTTON_BACK = 3`
* `const i32 BUTTON_FORWARD = 4`
* `const f32 WHEEL_STEP = 48.0` — CSS px of scrolling per wheel notch, the default of `InputState.wheel_step`.
* `enum i32 InputKind: (Move, Leave, Down, Up, KeyDown, KeyUp, Wheel)` — What an input event is; the members are live.InputKind's, in its order.
* `type InputEvent` — One input event of a frame. `key` and `text` are spans of…
* `type InputFrame` — One frame's input, in the order it is to be delivered: pointer movement,…
* `enum i32 Cursor: (Default, Arrow, Text, Pointer, Crosshair, Move, NotAllowed, ResizeEW, ResizeNS, ResizeNWSE, ResizeNESW)` — The mouse cursor's shapes (CSS `cursor` keywords map to them with…
* `type InputState` — What `poll_input` keeps between frames. Make it with `input_state()`.
* `InputState input_state()` — A fresh input state: nothing hovered yet, WHEEL_STEP per notch.
* `void input_free(^InputState s)` — Frees what the state holds.
* `[]const char8 event_key(^InputFrame f, ^InputEvent e)` — KeyboardEvent.key of `e` ("" for an event that is not a key), a view of…
* `[]const char8 event_text(^InputFrame f, ^InputEvent e)` — The text `e` types ("" for none), a view of `f.chars` valid until the next…
* `u8 modifiers_now()` — The MOD_* bits held now.
* `bool key_pressed(raylib.key k)` — Whether `k` went down this frame, first press or key repeat.
* `void poll_input(^InputState s)` — Gather this frame's input into `s.frame` (the previous frame's is…
* `ref []char8 append_utf8(ref []char8 out, i32 cp)` — `out` with the UTF-8 of code point `cp` appended (U+FFFD for a surrogate…
* `void keep_escape()` — Escape no longer closes the window (raylib's default exit key); it reaches…
* `ref []char8 clipboard_get()` — The system clipboard's text (UTF-8, empty when it holds none), copied: the…
* `void clipboard_set([]const char8 s)` — Put `s` on the system clipboard. Needs an open window.
* `Cursor cursor_for_css([]const char8 k)` — The cursor shape for CSS `cursor` keyword `k` (a computed value: `auto` is…
* `void set_cursor(^InputState s, Cursor c)` — Show cursor shape `c` over the window; raylib is told only when it…
* `const i64 MASK_BUDGET = 4194304` — Mask pixels kept between frames, at most.
* `type MaskSlot` — A rendered mask: where it is in the mask atlases, or (`atlas` -1) a…
* `void paint_mask(^RaylibBackend b, base.Rect dst, masks.Mask m, base.Color c)`
* `void masks_frame_start(^RaylibBackend b)` — Forgets every mask when the cache is over budget (between frames): over…
* `void masks_release(^RaylibBackend b)` — Frees the mask atlases and forgets every mask.
* `const i32 LUM_BITS = 3` — Luminance buckets (Skia's SkMaskGamma::kLuminanceBits = 3).
* `const i32 LUM_BUCKETS = 8`
* `const i32 LUM_RAW = 8` — The "bucket" of raw, uncorrected coverage (text_gamma off).
* `i32 lum_scale255(i32 i)` — Skia's sk_t_scale255<LUM_BITS>: bucket `i` widened back to 0..255.
* `void build_correcting_lut(ref []u8 out, i64 at, i32 src_i, f64 contrast, f64 paint_gamma, f64 device_gamma)` — The correcting table for source luminance byte `src_i`, written to…
* `ref []u8 build_mask_gamma(f32 contrast, f32 paint_gamma, f32 device_gamma)` — The LUM_BUCKETS tables, 256 bytes each, bucket-major (SkTMaskGamma's…
* `i32 luminance_bucket(base.Color c, f32 paint_gamma)` — The luminance bucket (0..LUM_BUCKETS-1) of text colour `c`.
* `text.MaskGamma used_mask_gamma(^RaylibBackend b)` — The mask gamma in use, decided once: none with Options.text_gamma off;…
* `i32 text_lum(^RaylibBackend b, base.Color c)` — The glyph-cache luminance bucket for drawing in colour `c`: LUM_RAW when…
* `u8 correct_coverage(^RaylibBackend b, i32 lum, u8 v)` — Coverage `v` corrected for bucket `lum` (the tables are built on first use).
* `void frame_init_window(^RaylibBackend b, i32 w, i32 h, []const char8 title)`
* `bool frame_resize(^RaylibBackend b, i32 w, i32 h)`
* `void frame_begin(^RaylibBackend b, base.Color bg)`
* `bool frame_begin_keep(^RaylibBackend b, base.Color bg, base.Rect dirty)`
* `void frame_end(^RaylibBackend b)`
* `bool frame_save_png(^RaylibBackend b, []const char8 path)`
* `void calibrate(^RaylibBackend b)` — Measure, with three small test renders, whether read-backs come out upside…
* `void backend_shutdown(^RaylibBackend b)`
* `enum i32 ClipMode` — How the clip stack is applied.
* `enum i32 Readback` — How a finished frame is read back for `save_png`.
* `type Options` — The knobs a host may turn. `default_options()` gives sensible values; with…
* `Options default_options()` — The defaults: scale 1, software clipping, calibration on.
* `type EllipseTex` — An anti-aliased ellipse coverage texture: size and sub-pixel offset in…
* `type Layer` — An open `push_layer`: its render texture (-1 for a layer drawn straight…
* `type RaylibBackend using backend.Backend` — The raylib backend. Make one with `create`, open a window with…
* `void RaylibBackend.fill_rect(^self, base.Rect r, base.Color c)`
* `void RaylibBackend.fill_quad(^self, base.Point a, base.Point b, base.Point c, base.Point d, base.Color col)`
* `void RaylibBackend.fill_ellipse(^self, base.Rect bounds, base.Color c)`
* `void RaylibBackend.fill_mask(^self, base.Rect dst, masks.Mask m, base.Color c)`
* `void RaylibBackend.draw_glyphs(^self, []text.PlacedGlyph glyphs, base.Point origin, base.Color c)`
* `void RaylibBackend.draw_image(^self, base.Rect dst, images.Image img, base.Rect src, f32 opacity)`
* `void RaylibBackend.push_clip(^self, base.Rect r)`
* `void RaylibBackend.pop_clip(^self)`
* `void RaylibBackend.push_layer(^self, f32 opacity)`
* `void RaylibBackend.pop_layer(^self)`
* `bool RaylibBackend.push_transform(^self, base.Affine m, base.Rect bounds, u64 key, i64 serial)`
* `void RaylibBackend.pop_transform(^self)`
* `void RaylibBackend.init_window(^self, i32 w, i32 h, []const char8 title)` — Open a window of `w` × `h` CSS px (headless with raylib's memory…
* `bool RaylibBackend.resize(^self, i32 w, i32 h)` — Follow a window now `w` × `h` CSS px (raylib's screen size): read its…
* `void RaylibBackend.begin_frame(^self, base.Color bg)` — Start a frame cleared to `bg`.
* `bool RaylibBackend.begin_frame_keep(^self, base.Color bg, base.Rect dirty)` — Start a frame over the last one, for a partial repaint…
* `void RaylibBackend.end_frame(^self)` — Finish the frame: close open layers and clips, present it.
* `bool RaylibBackend.save_png(^self, []const char8 path)` — Write the last finished frame to a PNG file; false on failure.
* `void RaylibBackend.shutdown(^self)` — Release every texture and render texture, and close the window (the…
* `RaylibBackend create(Options o, ^text.TextSystem ts)` — A backend with options `o` that rasterises glyphs through `ts`, which must…
* `f32 device_scale(^RaylibBackend b)` — The device scale in use: target px per CSS px of the innermost transform…
* `const u32 KEEP_FRAMES = 120` — Frames a kept layer survives unused, and the most kept at once.
* `const i32 KEEP_MAX = 32`
* `type TCache` — A kept transform layer: its texture (used size `rw` × `rh` px), the…
* `void tcache_clear(^RaylibBackend b)` — Releases every kept layer.
* `type TLevel` — One open push_transform.
* `type TexVert` — A textured, convex polygon vertex (target px, texture uv).
* `void transforms_reset(^RaylibBackend b)`
* `bool transform_push(^RaylibBackend b, base.Affine m, base.Rect bounds, u64 key, i64 serial)`
* `void transform_pop(^RaylibBackend b)`
