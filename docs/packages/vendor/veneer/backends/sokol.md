<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/backends/sokol

Shelf packing of glyph and ellipse images into fixed-size atlases. Pure
logic (no sokol), tested in glyphs_test.dado.

Unlike the raylib backend's atlases, which grow downwards, these are a fixed
ATLAS_W × ATLAS_H from the start: a sokol image cannot change size, and a
draw recorded against an atlas must find the same texture size when it is
flushed, so an atlas that is full is left as it is and a new one starts.

## Declarations

233 declarations, 175 public.

* `const i32 ATLAS_W = 1024` — Atlas width and height, in pixels.
* `const i32 ATLAS_H = 1024`
* `const i32 PAD = 1` — Empty pixels around every packed image.
* `type Packer` — Where the next box goes in one atlas: a pen on the current shelf.
* `Packer new_packer(i32 w, i32 h)` — An empty packer over `w` × `h` pixels.
* `bool packer_fits(^Packer p, i32 w, i32 h)` — Whether a `w` × `h` box fits what is left of `p`.
* `(i32 x, i32 y) packer_place(^Packer p, i32 w, i32 h)` — The top-left of a `w` × `h` box placed in `p` (call `packer_fits` first):
* `type ClipStack` — A stack of clip rectangles over a frame of `width` × `height` device px.
* `base.Rect snap_rect(base.Rect r)` — `r` with each edge rounded to the nearest whole pixel (an edge exactly…
* `void clip_reset(^ClipStack s, f32 width, f32 height)` — Empty the stack and set the frame's size.
* `base.Rect clip_current(^ClipStack s)` — The current clip: the top of the stack, or the whole frame when it is empty.
* `bool clip_active(^ClipStack s)` — Whether anything is pushed.
* `void clip_stack_push(^ClipStack s, base.Rect r)` — Push device rectangle `r`, snapped, intersected with the current clip.
* `void clip_stack_pop(^ClipStack s)` — Pop the top rectangle (nothing when the stack is empty).
* `(i32 x, i32 y, i32 w, i32 h) scissor_of(base.Rect r, f32 width, f32 height)` — The scissor for clip `r` (already whole pixels): x, y, w, h, top-left…
* `type Rgba8` — A colour as bytes, premultiplied by its alpha (everything here is drawn…
* `Rgba8 premul(base.Color c)` — `c` premultiplied, as bytes.
* `base.Rect to_device(^SokolBackend b, base.Rect r)` — CSS px (the innermost transform level's local space) → target px.
* `const i32 CACHE_TARGET = 1048576` — Target codes at and above this are kept transform layers (transform.dado).
* `void commit(^SokolBackend b)` — End the commit window: sg_commit, after which every image may be updated…
* `void seg_begin(^SokolBackend b, i32 t)` — Start recording a segment for target `t`.
* `void seg_close(^SokolBackend b)` — Close the open segment into a render pass on its target: the first pass on…
* `bool ensure_room(^SokolBackend b, i32 verts)` — Make room for one draw of `verts` vertices in the open segment, closing it…
* `void apply_scissor(^SokolBackend b)` — Set sokol_gp's scissor to the clip stack's top (or none).
* `void clip_push(^SokolBackend b, base.Rect r)`
* `void clip_pop(^SokolBackend b)`
* `void paint_rect(^SokolBackend b, base.Rect r, base.Color c)`
* `void paint_device_rect(^SokolBackend b, base.Rect d, base.Color c)` — A rect already in device px.
* `void paint_quad(^SokolBackend b, base.Point p0, base.Point p1, base.Point p2, base.Point p3, base.Color c)`
* `void draw_textured(^SokolBackend b, sokol_gfx.sg_view tv, base.Rect src, base.Rect dst, Rgba8 tint)` — Draw `src` of the texture behind `view` into `dst` (device px), tinted…
* `void paint_ellipse(^SokolBackend b, base.Rect bounds, base.Color c)`
* `i32 current_target(^SokolBackend b)` — The target drawing goes to now: the innermost open layer's, or -1 (the frame).
* `i32 acquire_layer(^SokolBackend b)`
* `void layer_push(^SokolBackend b, f32 opacity)`
* `void layer_pop(^SokolBackend b)`
* `void glBindTexture(u32 target, u32 texture)`
* `void glGetTexImage(u32 target, i32 level, u32 format, u32 type_, rawptr pixels)`
* `void glPixelStorei(u32 pname, i32 param)`
* `bool read_back_built()` — Whether this build can read frames back (`read_pixels`, `save_png`): an…
* `[]const char8 renderer_name()` — What this build renders with, for messages: sokol_gfx.BACKEND, with…
* `ref []u8 gl_read_image(sokol_gfx.sg_image img, i32 w, i32 h)` — The pixels of 2D RGBA8 image `img` (`w` × `h`) as GL stores them (row 0 is…
* `const i32 SUBPIXEL_STEPS = 4` — Subpixel positions per device pixel.
* `type GlyphSlot` — A cached image: where it is (`atlas` -1: nothing to draw), and its offsets…
* `u64 glyph_key(i32 scale_idx, i32 font, u32 id, i32 lum, i32 bucket)` — The cache key of a glyph: scale index (6 bits), font handle (20 bits),…
* `i32 glyph_slot(^SokolBackend b, i32 font, u32 id, f32 scale, i32 bucket, i32 lum)` — The slot of glyph `id` of font `font` at device scale `scale`, pen…
* `GlyphSlot pack_image(^SokolBackend b, text.GlyphImage img, i32 lum)` — Copies image `img` into an atlas, coverage corrected for luminance bucket…
* `void atlas_make_tex(^SokolBackend b, i32 a)` — Make atlas `a`'s sokol image and view (once sokol is set up).
* `void atlas_make_tex_at(^SokolBackend b, ^Atlas at)` — Make atlas `at`'s sokol image and view (a glyph or a mask atlas).
* `(i32 atlas, i32 x, i32 y) place_in(^SokolBackend b, ^ref []Atlas list, i32 w, i32 h)` — Room for a `w` × `h` box in the atlases of `list`: the atlas and the box's…
* `void upload_atlases(^SokolBackend b)` — Upload every changed atlas, glyphs' and masks' (outside a pass).
* `(f32 pen, i32 bucket) subpixel_pen(f32 px)` — The pen for a glyph at device x `px`: its whole pixel plus the quarter…
* `void glyphs_draw(^SokolBackend b, []text.PlacedGlyph glyphs, base.Point origin, base.Color c)` — Draw placed glyphs (CSS px from `origin`, the left end of the baseline).
* `u64 ellipse_key(i32 wq, i32 hq, i32 fx, i32 fy)` — The cache key of an ellipse mask: size and sub-pixel offset in quarter…
* `ref []u8 ellipse_coverage(i32 wq, i32 hq, i32 fx, i32 fy, i32 tw, i32 th)` — Coverage (0..255, 4 × 4 samples per pixel) of the ellipse of `wq` × `hq`
* `i32 ellipse_slot(^SokolBackend b, i32 wq, i32 hq, i32 fx, i32 fy)` — The slot of an ellipse coverage mask (see `ellipse_coverage`), packed into…
* `const u32 IMAGE_KEEP_FRAMES = 600` — Frames an image texture is kept without being drawn.
* `const i64 IMAGE_BUDGET = 268435456` — Texture bytes kept before textures unused in the last frame are dropped.
* `type ImageTex` — A cached image texture.
* `sokol_gfx.sg_sampler image_sampler(^SokolBackend b)` — The linear sampler images are drawn with (made on first use).
* `void paint_image(^SokolBackend b, base.Rect dst, images.Image img, base.Rect src, f32 opacity)`
* `void images_frame_start(^SokolBackend b)` — Releases image textures left unused (between frames, outside any segment).
* `void images_release(^SokolBackend b)` — Releases every image texture and the sampler.
* `const u8 MOD_SHIFT = 1` — Modifier bits (live.MOD_*: shiftKey, ctrlKey, altKey, metaKey).
* `const u8 MOD_CTRL = 2`
* `const u8 MOD_ALT = 4`
* `const u8 MOD_META = 8`
* `const i32 BUTTON_PRIMARY = 0` — Mouse buttons (DOM MouseEvent.button; live.BUTTON_* for the first three).
* `const i32 BUTTON_AUXILIARY = 1`
* `const i32 BUTTON_SECONDARY = 2`
* `const f32 WHEEL_STEP = 48.0` — CSS px of scrolling per wheel notch, the default of `InputState.wheel_step`
* `enum i32 InputKind: (Move, Leave, Down, Up, KeyDown, KeyUp, Wheel)` — What an input event is; the members are live.InputKind's, in its order.
* `type InputEvent` — One input event of a frame. `key` and `text` are spans of…
* `type InputFrame` — The input since the host last cleared it (`input_clear`), in the order it…
* `enum i32 Cursor: (Default, Arrow, Text, Pointer, Crosshair, Move, NotAllowed, ResizeEW, ResizeNS, ResizeNWSE, ResizeNESW)` — The mouse cursor's shapes (CSS `cursor` keywords map to them with…
* `type InputState` — What the input keeps. Make it with `input_state()`.
* `InputState input_state()` — A fresh input state: nothing hovered yet, focused, WHEEL_STEP per notch,…
* `void input_free(^InputState s)` — Frees what the state holds.
* `void input_clear(^InputState s)` — Drops the gathered events and text (after the host handed them on); the…
* `[]const char8 event_key(^InputFrame f, ^InputEvent e)` — KeyboardEvent.key of `e` ("" for an event that is not a key), a view of…
* `[]const char8 event_text(^InputFrame f, ^InputEvent e)` — The text `e` types ("" for none), a view of `f.chars` valid until the next…
* `u8 mods_of(u32 m)` — The MOD_* bits of sokol_app modifier bits `m` (SAPP_MODIFIER_*; the mouse…
* `bool is_shortcut(u8 mods)` — Whether Ctrl or Meta is held without Alt: letter and digit keys are…
* `bool types_text(u32 cp, u8 mods)` — Whether a CHAR event of code point `cp` with `mods` held types text: a…
* `[]const char8 key_name(sokol_app.sapp_keycode k)` — The DOM key name of named key `k` ("" for a key that is not one of them:
* `char8 shortcut_char(sokol_app.sapp_keycode k, u8 mods)` — The shortcut character of letter or digit key `k` with `mods` held: 'a'…'z'…
* `i32 button_of(sokol_app.sapp_mousebutton b)` — DOM MouseEvent.button of sokol_app button `b` (-1 for none).
* `void input_event(^InputState s, ^const sokol_app.sapp_event ev)` — Takes one sokol_app event into `s.frame`. Call from `sapp_desc.event_cb`.
* `ref []char8 append_utf8(ref []char8 out, i32 cp)` — `out` with the UTF-8 of code point `cp` appended (U+FFFD for a surrogate…
* `ref []char8 clipboard_get()` — The system clipboard's text (UTF-8, empty when it holds none or the…
* `void clipboard_set([]const char8 s)` — Put `s` on the system clipboard (same conditions as `clipboard_get`).
* `Cursor cursor_for_css([]const char8 k)` — The cursor shape for CSS `cursor` keyword `k` (a computed value: `auto` is…
* `void set_cursor(^InputState s, Cursor c)` — Show cursor shape `c` over the window; sokol_app is told only when it…
* `sokol_app.sapp_mouse_cursor sapp_cursor(Cursor c)` — sokol_app's shape for `c`.
* `const i64 MASK_BUDGET = 4194304` — Mask pixels kept between frames, at most.
* `type MaskSlot` — A rendered mask: where it is in the mask atlases, or (`atlas` -1) a…
* `void paint_mask(^SokolBackend b, base.Rect dst, masks.Mask m, base.Color c)`
* `void masks_frame_start(^SokolBackend b)` — Forgets every mask when the cache is over budget (between frames): over…
* `void masks_release(^SokolBackend b)` — Destroys the mask atlases and forgets every mask.
* `const i32 LUM_BITS = 3` — Luminance buckets (Skia's SkMaskGamma::kLuminanceBits = 3).
* `const i32 LUM_BUCKETS = 8`
* `const i32 LUM_RAW = 8` — The "bucket" of raw, uncorrected coverage (text_gamma off).
* `i32 lum_scale255(i32 i)` — Skia's sk_t_scale255<LUM_BITS>: bucket `i` widened back to 0..255.
* `void build_correcting_lut(ref []u8 out, i64 at, i32 src_i, f64 contrast, f64 paint_gamma, f64 device_gamma)` — The correcting table for source luminance byte `src_i`, written to…
* `ref []u8 build_mask_gamma(f32 contrast, f32 paint_gamma, f32 device_gamma)` — The LUM_BUCKETS tables, 256 bytes each, bucket-major (SkTMaskGamma's…
* `i32 luminance_bucket(base.Color c, f32 paint_gamma)` — The luminance bucket (0..LUM_BUCKETS-1) of text colour `c`.
* `text.MaskGamma used_mask_gamma(^SokolBackend b)` — The mask gamma in use, decided once: none with Options.text_gamma off;…
* `i32 text_lum(^SokolBackend b, base.Color c)` — The glyph-cache luminance bucket for drawing in colour `c`: LUM_RAW when…
* `u8 correct_coverage(^SokolBackend b, i32 lum, u8 v)` — Coverage `v` corrected for bucket `lum` (the tables are built on first use).
* `bool gfx_setup(^SokolBackend b, sokol_gfx.sg_environment env)`
* `Target make_target(i32 w, i32 h)` — A frame-sized offscreen target of `w` × `h` device px.
* `void destroy_target(Target t)`
* `bool frame_resize(^SokolBackend b, i32 w, i32 h, i32 device_w, i32 device_h)`
* `void frame_begin(^SokolBackend b, base.Color bg)`
* `bool frame_begin_keep(^SokolBackend b, base.Color bg, base.Rect dirty)`
* `void frame_end(^SokolBackend b)`
* `void frame_present(^SokolBackend b, sokol_gfx.sg_swapchain sc)`
* `ref []u8 frame_read_pixels(^SokolBackend b)`
* `void flip_rows(ref []u8 px, i32 w, i32 h)` — Turn RGBA8 `px` (`w` × `h`) upside down in place.
* `bool frame_save_png(^SokolBackend b, []const char8 path)`
* `void backend_shutdown(^SokolBackend b)`
* `type BitWriter` — Deflate's bit stream: bits are packed from the least significant end.
* `void put_bits(^BitWriter w, u32 v, i32 count)` — Append the low `count` bits of `v`, least significant first.
* `void flush_bits(^BitWriter w)` — Pad the stream to a whole byte with zero bits.
* `u32 reverse_bits(u32 code, i32 len)` — `code`'s low `len` bits in reverse order (Huffman codes are sent most…
* `const [29]i32 LEN_BASE = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258]` — Base lengths and extra bits of length symbols 257..285, and base distances…
* `const [29]i32 LEN_EXTRA = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0]`
* `const [30]i32 DIST_BASE = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577]`
* `const [30]i32 DIST_EXTRA = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13]`
* `(u32 code, i32 len) fixed_lit_code(i32 sym)` — The fixed literal/length code of symbol `sym` (0..287), RFC 1951 §3.2.6.
* `ref []u8 deflate_fixed([]u8 data)` — `data` as raw deflate (one final block, fixed Huffman codes, greedy LZ77).
* `u32 adler32([]u8 data)` — The Adler-32 checksum of `data` (zlib's trailer).
* `ref []u8 zlib_compress([]u8 data)` — `data` as a zlib stream (RFC 1950): header, deflate, Adler-32.
* `i32 paeth(i32 a, i32 b, i32 c)`
* `u8 filter_byte(i32 f, []u8 cur, []u8 up, i64 x, i64 bpp)` — Filter type `f` (0 none, 1 sub, 2 up, 3 average, 4 Paeth) of byte `x` of a…
* `ref []u8 filter_rows([]u8 rgba, i32 w, i32 h)` — The image's scanlines, each led by the filter byte that minimises the sum…
* `ref []u8 encode_png([]u8 rgba, i32 w, i32 h)` — `rgba` (`w` × `h` pixels, 4 bytes each, rows top to bottom) as PNG bytes:
* `bool write_png([]const char8 path, []u8 rgba, i32 w, i32 h)` — Write `rgba` (`w` × `h`, rows top to bottom) to `path` as a PNG; false on…
* `type Options` — The knobs a host may turn; `default_options()` gives sensible values.
* `Options default_options()` — The defaults: scale from `resize`, smooth ellipses, mask gamma as the…
* `type Target` — An offscreen render target: the image, the view it is sampled through and…
* `type Layer` — An open `push_layer`: its target in `layer_targets` (-1 for a layer drawn…
* `type Atlas` — A glyph atlas: an RGBA8 premultiplied image, its pixels on the CPU, and…
* `type SokolBackend using backend.Backend` — The sokol backend. Make one with `create`, call `setup` once the graphics…
* `void SokolBackend.fill_rect(^self, base.Rect r, base.Color c)`
* `void SokolBackend.fill_quad(^self, base.Point a, base.Point b, base.Point c, base.Point d, base.Color col)`
* `void SokolBackend.fill_ellipse(^self, base.Rect bounds, base.Color c)`
* `void SokolBackend.fill_mask(^self, base.Rect dst, masks.Mask m, base.Color c)`
* `void SokolBackend.draw_glyphs(^self, []text.PlacedGlyph glyphs, base.Point origin, base.Color c)`
* `void SokolBackend.draw_image(^self, base.Rect dst, images.Image img, base.Rect src, f32 opacity)`
* `void SokolBackend.push_clip(^self, base.Rect r)`
* `void SokolBackend.pop_clip(^self)`
* `void SokolBackend.push_layer(^self, f32 opacity)`
* `void SokolBackend.pop_layer(^self)`
* `bool SokolBackend.push_transform(^self, base.Affine m, base.Rect bounds, u64 key, i64 serial)`
* `void SokolBackend.pop_transform(^self)`
* `bool SokolBackend.setup(^self, sokol_gfx.sg_environment env)` — Set up sokol_gfx (unless the host already has) with environment `env`
* `bool SokolBackend.resize(^self, i32 w, i32 h, i32 device_w, i32 device_h)` — Size the frame: `w` × `h` CSS px drawn at `device_w` × `device_h`
* `void SokolBackend.begin_frame(^self, base.Color bg)` — Start a frame cleared to `bg`.
* `bool SokolBackend.begin_frame_keep(^self, base.Color bg, base.Rect dirty)` — Start a frame over the last one, for a partial repaint…
* `void SokolBackend.end_frame(^self)` — Finish the frame: close open layers and clips, render everything…
* `void SokolBackend.present(^self, sokol_gfx.sg_swapchain sc)` — Draw the last finished frame into swapchain `sc` (sokol_glue's…
* `ref []u8 SokolBackend.read_pixels(^self)` — The last finished frame's pixels: RGBA8, premultiplied, rows top to…
* `bool SokolBackend.save_png(^self, []const char8 path)` — Write the last finished frame to a PNG file; false on failure.
* `void SokolBackend.shutdown(^self)` — Release every image and view, and shut sokol_gp and (when `setup`
* `SokolBackend create(Options o, ^text.TextSystem ts)` — A backend with options `o` that rasterises glyphs through `ts`, which must…
* `f32 device_scale(^SokolBackend b)` — The device scale in use: target px per CSS px of the innermost transform…
* `const u32 KEEP_FRAMES = 120`
* `const i32 KEEP_MAX = 32`
* `type TCache` — A kept transform layer (see the file comment).
* `void tcache_clear(^SokolBackend b)` — Releases every kept layer.
* `type TLevel` — One open push_transform.
* `type TexVert` — A textured polygon vertex (target px, uv).
* `void transforms_reset(^SokolBackend b)`
* `bool transform_push(^SokolBackend b, base.Affine m, base.Rect bounds, u64 key, i64 serial)`
* `void transform_pop(^SokolBackend b)`
