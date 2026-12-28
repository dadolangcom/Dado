<!-- dadoc 1.0.0-rc.12 -->
<!-- self-hosted (tools/dadoc) -->
# language:gl

The part of the text both targets write alike: functions, places, ops and control flow.

## Declarations

621 declarations, 91 public.

* `const u32 H_F2I = 1`
* `const u32 H_F2U = 2`
* `const u32 H_SHL = 4`
* `const u32 H_SHR = 8`
* `const u32 H_SHL_I = 16`
* `const u32 H_SDIV = 32`
* `const u32 H_SREM = 64`
* `void cpu_prepare(^check.World w)` — Every function of the shader's files, and every Dado function they reach.
* `const u8 MEM_UNIFORM = 0`
* `const u8 MEM_STORAGE = 1`
* `const u8 MEM_TEXTURE = 2`
* `const u8 MEM_SAMPLER = 3`
* `type Resource`
* `type Stream`
* `type Entry`
* `type Mark` — A `@position`, `@flat` or `@depth` member of a stage's struct.
* `type Desc`
* `bool describe(^check.World w, u32 file, []const char8 name, ^Desc out)` — The description of file `file` as a shader called `name`; false when it was refused.
* `bool build(^check.World w, u32 file, []const char8 name, u32 profile, ^ref []char8 out, ^ref []char8 reflect, ^ref []char8 said, ^ref []Part parts, ^ref []Lack lacks, ^Embed into = nil)`
* `type Embed` — What `build` is asked to write, when the program is to carry the shader.
* `void literal(^ref []char8 o, []const char8 t)` — `t` as a Dado string literal.
* `void unavailable(^Embed e, []const char8 profile_id, []const char8 missing)` — The bundle of a profile that lacks what the shader requires.
* `const u32 H_UMUL = 128`
* `const u32 H_IMUL = 256`
* `const u32 H_POPC = 512`
* `const u32 H_POW = 1024`
* `const u32 H_ATAN2 = 2048`
* `const u32 H_SMEAR = 4096`
* `type Part` — One compile unit of a target that has one entry point a text.
* `Target glsl_target()`
* `type HostName: ([]const char8 name, []const char8 type_, []const char8 why, u32 line, bool own)` — One name. `type_` is "" for a texture; `why` is "" where the program can write the type;…
* `void host_names(^check.World w, u32 file, []const char8 name, ^ref []HostName out, ^ref [][]const char8 imports)` — What the checked unit `file` declares for a host to set; `imports` are the lines the…
* `type Other` — The names another shader file declares: a library's belong to its package (`unit` is ""), a…
* `void other_names(^check.World w, u32 file, ^ref []Other out)` — What the shader files read beside `file` declare for a host to set.
* `Target msl_target()`
* `const u32 F_F16 = 1`
* `const u32 F_I64 = 2`
* `const u32 F_F64 = 4`
* `const u32 F_SUBGROUPS = 8`
* `const u32 F_STORAGE = 16`
* `const u32 F_COMPUTE = 32`
* `const u32 F_ATOMICS = 64`
* `const [7][]const char8 FEATURES = ("#F16", "#I64", "#F64", "#SUBGROUPS", "#STORAGE", "#COMPUTE", "#ATOMICS")`
* `type Profile`
* `const [8]Profile PROFILES = ( Profile("wgsl", "WGSL", "WGSL", 0, F_STORAGE | F_COMPUTE | F_ATOMICS, wgsl_target), Profile("wgsl_subgroups", "WGSL with subgroups", "WGSL", 0, F_STORAGE | F_COMPUTE | F_ATOMICS | F_SUBGROUPS, wgsl_target), Profile("msl23", "Metal 2.3", "MSL", 23, F_STORAGE | F_COMPUTE | F_ATOMICS, msl_target), Profile("msl23_subgroups", "Metal 2.3 with SIMD reductions", "MSL", 23, F_STORAGE | F_COMPUTE | F_ATOMICS | F_SUBGROUPS, msl_target), Profile("essl300", "ESSL 3.00 (WebGL 2)", "ESSL", 300, 0, glsl_target), Profile("glsl330", "GLSL 3.30", "GLSL", 330, 0, glsl_target), Profile("glsl410", "GLSL 4.10", "GLSL", 410, 0, glsl_target), Profile("glsl430", "GLSL 4.30", "GLSL", 430, F_STORAGE | F_COMPUTE | F_ATOMICS, glsl_target), )`
* `i64 profile([]const char8 id)` — The profile named `id` (`msl` is `msl23`), or -1.
* `type Lack` — One use of a feature a requested profile does not have (R14.6).
* `u32 wsum_type(u32 ty)` — The element types of `#workgroup_sum`: 0 `i32`, 1 `u32`, 2 `f32`.
* `[]const char8 wsum_name(u32 t)`
* `[]const char8 zero_of(i64 t)`
* `u32 wsum_slots(^Shader s)` — A slot per SIMD group (at least 4 wide), or one per invocation.
* `[]const char8 why_lacking(u32 profile, u32 feature)` — Why `profile` lacks `feature`, as its target says it.
* `[]const char8 profile_list()` — The ids a command line may ask for.
* `const u32 REFLECT_FORMAT = 1`
* `const u8 ST_VERTEX = 0`
* `const u8 ST_FRAGMENT = 1`
* `const u8 ST_COMPUTE = 2`
* `const u8 RES_UNIFORM = 0`
* `const u8 RES_READ = 1`
* `const u8 RES_RW = 2`
* `const u8 RES_TEXTURE = 3`
* `const u8 RES_SAMPLER = 4`
* `const u32 NONE = 0xFFFFFFFF`
* `const u32 USE_STAGE = 48` — Bits of a function's use mask: resource `i`, then the stage values, then the length table.
* `const u32 USE_LENS = 61`
* `const u32 USE_WSUM = 58` — The workgroup array of `#workgroup_sum`, one per element type: i32, u32, f32.
* `const u32 USE_FAULT = 63`
* `const u32 USE_FRONT = 62`
* `bool build_from(^check.World w, ^Desc d, u32 profile, ^ref []char8 out, ^ref []char8 reflect, ^ref []char8 said, ^ref []Part parts, ^ref []Lack lacks, ^Embed into)` — The text of `unit`'s shader for `target`, or false with the refusals said.
* `const u8 K_BAD = 0`
* `const u8 K_SCALAR = 1`
* `const u8 K_VEC = 2`
* `const u8 K_MAT = 3`
* `const u8 K_ARR = 4`
* `const u8 K_STRUCT = 5`
* `void compile_unit([]const char8 path, []const char8 host = "", []const char8 extra = "")`
* `Target wgsl_target()`
* `const u32 W_ADD = 1`
* `const u32 W_SUB = 2`
* `const u32 W_MUL = 4`
* `const u32 W_LTU = 8`
* `const u32 W_LTS = 16`
* `const u32 W_UDIV = 32`
* `const u32 W_SDIV = 64`
* `const u32 W_SHL = 128`
* `const u32 W_SHR = 256`
* `const u32 W_SAR = 512`
* `const u32 W_SEXT = 1024`
* `const u8 COST_CHEAP = 1`
* `const u8 COST_MODERATE = 2`
* `const u8 COST_HEAVY = 3`
