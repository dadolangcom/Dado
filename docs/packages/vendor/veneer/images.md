<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/images

package images — decoded images, one `Store` per document.

An `Image` is premultiplied RGBA8, row-major, top row first, owned by the
store (on the heap: a document's images outlive the generation arenas a
live page restyles and lays out in). Backends draw one with
`Backend.draw_image` and cache its texture by (`id`, `generation`): `id`
is unique in the process (never reused, across stores), and `generation`
moves whenever the pixels change (`replace_rgba`, `touch`), so a backend
uploads an image once, and again only after it changed.

Decoding goes through stb_image v2.34 (third_party/stb_image), compiled once
as this package's sidecar unit (stbi_impl.c, every stb symbol static):
PNG, JPEG, GIF (first frame) and BMP.

## Declarations

63 declarations, 50 public.

* `enum u8 GradientShape` — What a gradient is.
* `type GradientStop` — One colour stop: a colour (straight alpha) at `offset` along the gradient…
* `type GradientGeom` — A gradient's geometry, in CSS px of the image it fills:
* `const i32 GRADIENT_LUT = 1024` — Entries of the colour lookup table.
* `ref []u8 rasterize(GradientGeom g, []GradientStop stops, i32 w, i32 h, f32 scale, bool premul_interp)` — A `w` × `h` device-pixel premultiplied RGBA8 raster of gradient `g`
* `void expand_hint(GradientStop a, GradientStop b, f32 h, bool premul_interp, ^ref []GradientStop out)` — CSS colour hint (Images 3 §3.4.3): between stops `a` and `b`, the hint at…
* `(f32 t, bool ok) gradient_param(^GradientGeom g, f32 x, f32 y)` — The offset of point (x, y) in gradient `g` and whether the point is…
* `void fill_lut(^[GRADIENT_LUT][4]u8 lut, []GradientStop stops, bool premul_interp)` — Fills `lut` with the premultiplied colours of `stops` at offsets…
* `^u8 veneer_stbi_load(^const u8 buf, i32 len, ^i32 w, ^i32 h)`
* `void veneer_stbi_free(^u8 pixels)`
* `i32 veneer_stbi_info(^const u8 buf, i32 len, ^i32 w, ^i32 h)`
* `cstring veneer_stbi_reason()`
* `type Image` — One image: its process-unique id, its size in pixels, the generation of…
* `type Store` — A document's images, addressed by index (stable: an index is never…
* `i32 add_rgba(^Store s, i32 w, i32 h, ref []u8 premul)` — Adds an image of `w` × `h` pixels whose premultiplied RGBA8 pixels are…
* `void premultiply(ref []u8 px)` — Converts straight-alpha RGBA8 pixels to premultiplied, in place.
* `!i32 decode(^Store s, []u8 bytes)` — Decodes `bytes` (PNG, JPEG, GIF's first frame, BMP) into a new image of…
* `(i32 w, i32 h) probe_size([]u8 bytes)` — The size of the image in `bytes` without decoding it; (0, 0) when the…
* `[]const char8 last_reason()` — Why the last `decode` failed, as stb_image says it (a short phrase).
* `bool valid(^Store s, i32 index)` — Whether `index` names an image of the store.
* `Image get(^Store s, i32 index)` — The image at `index` (by value: its pixels stay the store's; do not keep…
* `i32 count(^Store s)` — Number of images in the store.
* `void replace_rgba(^Store s, i32 index, i32 w, i32 h, ref []u8 premul)` — Replaces the pixels of image `index` with `premul` (`w` × `h`,…
* `void touch(^Store s, i32 index)` — Marks image `index`'s pixels as changed in place (the caller wrote into…
* `void free_image(^Store s, i32 index)` — Frees the pixels of image `index` (it stays, empty; its index is not…
* `void free_store(^Store s)` — Frees every image's pixels and the store's table.
* `i64 bytes_held(^Store s)` — Bytes of pixels the store holds.
* `enum u8 LoadState` — Where a URL's image is.
* `type UrlEntry` — One URL of the library.
* `type Waiter` — A node waiting for URL entry `url` (a styletree node index, and whether…
* `type Raster` — A cached gradient raster.
* `type Library` — The library (zero value: empty; set `loader`, `base_dir` and `sync`).
* `const i64 RASTER_BUDGET = 67108864` — Gradient raster bytes kept before rasters unused for a while are freed.
* `u64 hash_text([]const char8 s)` — FNV-1a over `s`.
* `i32 find_url(^Library l, []const char8 url)` — The entry for `url` (as written), or -1 when it was never requested.
* `i32 request(^Library l, ^Store s, []const char8 url, i32 node = -1, bool layout = false)` — The entry for `url`, made (and loaded at once when `sync`, else queued)
* `void load_entry(^Library l, ^Store s, i32 at)` — Fetches and decodes entry `at` now.
* `LoadState state_of(^Library l, i32 at)` — The state of entry `at`.
* `i32 image_of(^Library l, i32 at)` — The store index of entry `at`'s image, or -1 when it is not Ready.
* `[]const char8 url_of(^Library l, i32 at)` — The URL entry `at` was requested with (a view into the library's pool,…
* `bool has_queued(^Library l)` — Whether any URL waits to load.
* `type Loaded` — What `load_queued` loaded: the nodes waiting for what finished (loaded…
* `Loaded load_queued(^Library l, ^Store s, i32 max)` — Loads queued URLs, at most `max` of them (≤ 0: all), and answers the…
* `void free_loaded(^Loaded x)` — Frees what `load_queued` answered.
* `void forget_waiters(^Library l)` — Forgets every waiter (the node indices changed: a new styled tree).
* `i32 find_raster(^Library l, u64 key)` — The store index of the cached raster with key `key`, or -1 (and the…
* `i32 put_raster(^Library l, ^Store s, u64 key, i32 w, i32 h, ref []u8 premul)` — Adds a raster (`premul`, `w` × `h`, heap) under `key`; its store index.
* `void begin_paint(^Library l, ^Store s)` — Marks the start of a paint; when the rasters hold more than…
* `void set_source(^Library l, ^resources.LoaderRef loader, []const char8 base_dir)` — Sets the loader and base directory (copied).
* `void free_library(^Library l)` — Frees the library's tables (the images are the Store's).
