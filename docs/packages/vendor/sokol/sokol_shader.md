<!-- dadoc 1.0.0-rc.12 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:sokol/sokol_shader

vendor:sokol/sokol_shader: a `core:shader` shader on sokol_gfx's GL backends. Experimental.
`load` answers a `Handle`, a plain value: the library keeps the shader behind it.

## Declarations

75 declarations, 20 public.

* `distinct type Handle: u32` — A loaded shader. Zero names none, and so does one freed: using either stops the program.
* `type Table($T): (u32 id, ref []u8 until_free_table, ^T element)` — A `[]const T` table on the GPU: made once by `table`, given to any number of shaders by…
* `void say_fallback([]const char8 what, []const char8 instead)` — Prints one line: `what` is not used, why `pick` answered `nil`, and what is drawn `instead`.
* `i32 view_slot(Handle h, shader.TextureName texture)` — The place of a texture, `Lit.albedo` or its name, among `sg_bindings.views`; -1 when none.
* `i32 sampler_slot(Handle h, []const char8 sampler)` — The place of a sampler among `sg_bindings.samplers`; -1 when none.
* `sokol_gfx.sg_sampler_desc sampler_desc(Handle h, []const char8 sampler)` — The state the shader declares for `sampler`, to make it with.
* `[]const char8 refusal(shader.Shader s)` — Why sokol_gfx cannot take `s` on the backend it runs on, or "": ask before `load`.
* `Handle load(shader.Shader s)` — Makes `s` for the backend sokol_gfx runs on; call it after `sg_setup`. What sokol_gfx cannot…
* `void free(Handle h)` — Destroys the shader; `h` and its copies name none afterwards.
* `sokol_gfx.sg_shader raw(Handle h)` — The sokol_gfx shader behind `h`, for `sg_pipeline_desc.shader`. `free` ends it.
* `Table(T) table([]const $T items)` — Takes a copy of `items` for the GPU; free it once with `free_table`.
* `void update(const Table($T) t, []const T items)` — Replaces the table's elements, of any number; every shader given it sees them, and bindings…
* `void free_table(Table($T) t)` — Frees the table; a shader given it must be given another before it draws again.
* `bool set_table(Handle h, shader.Name([]const $T) which, const Table(T) t)` — Gives the shader the table it reads as `Lit.items`; `bind_tables` then puts it in place. False,…
* `void bind_tables(Handle h, ^sokol_gfx.sg_bindings bind)` — Puts `h`'s tables among `bind`'s views and samplers, before `sg_apply_bindings`. One never…
* `void vertex_layout(^sokol_gfx.sg_pipeline_desc pd, Handle h)` — The vertex layout of the shader's streams into a pipeline: one buffer a stream, in order.
* `bool set_uniforms(Handle h, []const char8 name, const $T value)` — Sets the uniform the shader names `name` from `value`, after its pipeline is applied; false…
* `bool set(Handle h, shader.Name($V) which, const V value)` — `set_uniforms` by a checked name, `Lit.lights`: the value's type is the uniform's.
* `bool has(Handle h, shader.Name($V) which)` — Whether the shader has the name: its own, or a library's that it reaches.
* `bool set_vec(Handle h, shader.Name([$N]f32) which, []const f32 value)` — `set` for an array of `f32` written in place, `[1.0, 2.0, 3.0]`; a variable goes to `set`.
