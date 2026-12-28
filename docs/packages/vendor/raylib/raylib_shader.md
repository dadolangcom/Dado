<!-- dadoc 1.0.0-rc.12.1 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:raylib/raylib_shader

vendor:raylib/raylib_shader: a `core:shader` shader as a raylib `Shader`. Experimental.
raylib's matrices give depth -w..w: return such a position `p` as `#clip_from_gl(p)`.
`load` answers a `Handle`, a plain value: the library keeps the shader behind it.

## Declarations

99 declarations, 18 public.

* `distinct type Handle: u32` — A loaded shader. Zero names none, and so does one freed: using either stops the program.
* `i64 flushes()` — How many times a `set` or a `texture` has made raylib draw its batch early.
* `type Table($T): (u32 id, ref []u8 until_free_table, ^T element)` — A `[]const T` table on the GPU: made once by `table`, given to any number of shaders by…
* `[]const char8 refusal(shader.Shader s)` — Why raylib cannot take `s`, or "": ask before `load` to go on without it.
* `Handle load(shader.Shader s)` — Loads `s` for the OpenGL raylib runs on; call it after `InitWindow`. What raylib cannot carry,…
* `void free(Handle h)` — Unloads the shader; `h` and its copies name none afterwards.
* `raylib.Shader raw(Handle h)` — The raylib shader behind `h`, for a program that also calls raylib itself. `free` ends it.
* `void begin(Handle h)` — Draw with the shader from here to `end`. Between the two, a `set`, `texture`, `set_table` or…
* `void end()`
* `bool set_uniforms(Handle h, []const char8 name, const $T value)` — Sets the uniform named `name` from `value`, skipping unread members; false if it cannot.
* `bool set(Handle h, shader.Name($V) which, const V value)` — `set_uniforms` by a checked name, `Lit.lights`: the value's type is the uniform's.
* `bool has(Handle h, shader.Name($V) which)` — Whether the shader has the name: its own, or a library's that it reaches.
* `bool set_vec(Handle h, shader.Name([$N]f32) which, []const f32 value)` — `set` for an array of `f32` written in place, `[1.0, 2.0, 3.0]`; a variable goes to `set`.
* `Table(T) table([]const $T items)` — Uploads `items`; call it after `InitWindow`, and `free_table` once when done.
* `void update(const Table($T) t, []const T items)` — Uploads `items` over the table's, of any length; every shader given it sees them. Draws already…
* `void free_table(Table($T) t)` — Frees the table; a shader given it must be given another before it draws again.
* `bool set_table(Handle h, shader.Name([]const $T) which, const Table(T) t)` — Gives the shader the table it reads as `Lit.items`; false, and nothing, when it reads none by…
* `bool texture(Handle h, shader.TextureName name, raylib.Texture2D value)` — Sets a texture, `Lit.albedo` or its name. `texture0`, raylib binds itself.
