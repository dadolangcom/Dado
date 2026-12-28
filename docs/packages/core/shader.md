<!-- dadoc 1.0.0-rc.12.1 -->
<!-- self-hosted (tools/dadoc) -->
# core:shader

core:shader — what a compiled DadoGL shader looks like to the program that
hands it to a graphics backend. DadoGL is experimental: `#shader_load`
answers a `Shader` in a build with `--experimental-shader`, and is refused
`ERR0001` in any other.

**Outside the standard library's 1.0 promise while DadoGL is experimental.**
It may change in any release while DadoGL is experimental.

    import "core:shader"

    void upload(shader.Shader s):
        switch s.format():
            case shader.Format.Wgsl:
                create_module(s.to_string())
            case shader.Format.Spirv:
                create_module_spirv(s.to_bytes())
            else:
                pass

A shader carries its **interface** as well as its code — which entry points
it has and in which stage, what it binds where, and what vertex input it
reads — so a backend lays out its pipeline from these answers instead of
parsing the shader again.

**Tier N W H.** Declarations only, with no `foreign` block and no state:
the package builds freestanding (`#NONE`), on the web and hosted, Windows
included, and any thread may use it. Which formats a backend can use is
the backend's question, not this package's.

**What raises into a script.** `is_text`, promised by the `#assert_raises`
above it. The rest is types and a trait, which declare no body to promise;
a `Shader`'s methods are its implementer's, and raise or not as that
implementer's code does.

## Declarations

40 declarations, 39 public.

* `enum Format: (Wgsl, Glsl, Essl, Hlsl, Msl, Spirv, Dxil, Metallib)` — The closed set of formats a shader is compiled to, one per `--shader=`
* `bool is_text(Format f)` — Whether `f` is a text format, answered by `to_string`, rather than a binary…
* `enum Stage: (Vertex, Fragment, Compute)` — The pipeline stage an entry point runs in.
* `type EntryPoint: ([]const char8 name, Stage stage)` — One entry point: its name in the compiled code, and its stage.
* `enum BindingKind: (UniformBuffer, StorageBuffer, ReadOnlyStorageBuffer, Sampler, ComparisonSampler, SampledTexture, StorageTexture)` — What a binding slot holds.
* `type Binding: (u32 group, u32 slot, BindingKind kind, []const char8 name)` — One resource binding: the group (WebGPU; a descriptor set in Vulkan, a…
* `enum VertexFormat: (F32, F32x2, F32x3, F32x4, I32, I32x2, I32x3, I32x4, U32, U32x2, U32x3, U32x4, U8x4Norm, I8x4Norm, U16x2Norm, U16x4Norm, F16x2, F16x4)` — The type of one vertex attribute as the vertex buffer holds it.
* `type VertexAttribute: (u32 location, u32 buffer, u64 offset, VertexFormat format, []const char8 name)` — A vertex attribute: location, buffer, byte offset there, format and its name in the text.
* `type VertexBuffer: (u32 slot, u64 stride, bool per_instance)` — One vertex buffer: its slot, the bytes from one element to the next, and…
* `enum UniformType: (Float, Vec2, Vec3, Vec4, Int, Ivec2, Ivec3, Ivec4, Uint, Uvec2, Uvec3, Uvec4, Mat2, Mat2x3, Mat2x4, Mat3x2, Mat3, Mat3x4, Mat4x2, Mat4x3, Mat4)` — The type of one value a GL backend sets by name.
* `type Uniform: (u32 slot, []const char8 name, UniformType kind, u32 count, u64 offset)` — A uniform of GL text, set from `offset` of its block's struct; matrix columns lie 16 apart.
* `type Block: (u32 slot, []const char8 name, u64 size, bool vertex, bool fragment, bool compute, bool packed)` — A uniform: binding, source name, bytes to hand over, the stages reading it, and in GL text…
* `type Move: (u32 slot, u64 from, u64 to, u64 bytes, u64 count, u64 from_step, u64 to_step)` — One run of a packed uniform's copy plan: `count` pieces of `bytes`, from the host's `from` to…
* `type Texture: ([]const char8 name, []const char8 sampler, []const char8 gl_name, u32 slot, u32 sampler_slot, bool linear, bool repeat, u32 unit, u32 kind)` — A texture with its sampler: source and GL names, bindings, sampler state and unit. `kind` is…
* `type Kernel: ([]const char8 name, []const char8 text)` — A compute kernel: its entry point's name and its whole text.
* `type Table: ([]const char8 name, []const char8 gl_name, u32 slot, u32 unit, u64 stride)` — A `[]const T` buffer. `gl_name` "": a storage buffer at binding `slot`; on `glsl430` in a shader…
* `type Bundle` — A shader for one profile: each stage's whole text, its interface, and `reflection` as JSON.
* `const i64 TABLE_WIDTH = 1024` — Where a table is a texture, it is RGBA32UI this wide: texel 0 the element count, data after.
* `const i64 TABLE_ROWS = 2048`
* `i64 table_rows(i64 bytes)` — Rows of the texture holding a table of `bytes` bytes.
* `void table_words([]u32 into, []const u8 bytes, i64 count)` — Fills `into`, `table_rows(#len(bytes))` rows of 4 words a texel, with `count` and `bytes`.
* `type Name($V): ([]const char8 shader, []const char8 name, []const V witness)` — `Lit.lights` of a shader `Lit` the program loads: which resource, and what a host hands over…
* `type TextureName: ([]const char8 name)` — `Lit.albedo`: which texture, as `package.Lit:albedo`; a library's is `package:albedo`. A…
* `bool is_named([]const char8 mine, []const char8 origin, []const char8 name, []const char8 resource)` — Whether the bundle of shader `mine` calls `resource` what `origin` declares as `name`. `origin`
* `bool is_shared([]const char8 origin)` — Whether a name is a library's, which a shader may rightly not reach.
* `bool is_texture([]const char8 mine, TextureName texture, []const char8 resource)` — `is_named` for a texture's name, in the shader called `mine`.
* `trait Shader` — What `#shader_load` answers; these methods speak for the first profile built.
* `^Bundle bundle(Shader s, []const char8 profile)` — The bundle built for `profile`, or `nil` when there is none.
* `i64 lay([]const Move moves, u32 slot, []const u8 from, []u8 to)` — Lays the host's `from` into `to` as a bundle's `moves` say for `slot`; answers the bytes…
* `type Embedded using Shader` — The bundles the build made; asking for code no profile has panics.
* `i64 Embedded.first(self)`
* `[]const char8 Embedded.to_string(self)`
* `[]u8 Embedded.to_bytes(self)`
* `Format Embedded.format(self)`
* `[]EntryPoint Embedded.entry_points(self)`
* `[]Binding Embedded.bindings(self)`
* `[]VertexAttribute Embedded.vertex_attributes(self)`
* `[]VertexBuffer Embedded.vertex_buffers(self)`
* `[]Bundle Embedded.bundles(self)`
