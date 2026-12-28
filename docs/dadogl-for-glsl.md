# DadoGL for people who write GLSL

GLSL on the left, DadoGL on the right. It covers GLSL 3.30 and GLSL ES 3.00.
DadoGL is experimental, opt-in, and may change. The guide is in [dadogl.md](dadogl.md).

Every row is compiled by `docs/dadogl_docs_test.py`. The last column says what happens:

| word | meaning |
|---|---|
| same | written as in GLSL, apart from type names |
| spelled | works, written differently |
| GL only | compiles for `glsl330` and `essl300`; `wgsl` and `msl23` refuse it |
| no | not available; the code shown is refused |

Except for "GL only", "works" means: compiles for `glsl330`, `essl300`, `wgsl` and `msl23`.
Compiling is what was checked for each row. Differences in results are listed
[at the end](#where-results-differ), with what they were measured on.

The snippets use these names:

- `a`, `b`: `f32`. `k`, `j`: `i32`. `u`: `u32`. `p`, `q`: `bool`.
- `v2`, `v3`, `v4`: `[2]f32`, `[3]f32`, `[4]f32`. `m3`: `[3,3]f32`. `mvp`: a `[4,4]f32` uniform.
- `tex`: a `texture2`. `smp`: a `sampler(linear, repeat)`. `v`: the fragment's input, with `v.uv` and `v.normal`.
- `math` is `core:math`, `linalg` is `core:linalg`. Both need an `import`.

## Stages, inputs and outputs

A shader is one `.dadogl` file. It has a `vertex` function and a `fragment` function.

The vertex input is a `type`, and a stream of it: `@vertex []In verts`. What passes to the
fragment stage is another `type`, with one `@position [4]f32` member.

<!-- ctx: in -->
| GLSL | DadoGL | |
|---|---|---|
| `in vec2 pos;` (vertex) | `[2]f32 extra_pos` | spelled |
| `layout(location = 1) in float z;` | `@location(1) f32 z` | no |

<!-- ctx: top -->
| GLSL | DadoGL | |
|---|---|---|
| `#version 330` | `#version 330` | no |

A second stream is one more parameter of `vertex`; see the guide. Locations are numbered in
declaration order. The compiler writes `#version` itself.

<!-- ctx: member -->
| GLSL | DadoGL | |
|---|---|---|
| `out vec2 uv;` | `[2]f32 extra` | spelled |
| `flat out int id;` | `i32 id` | spelled |
| `flat out float k;` | `@flat f32 kind` | spelled |
| `smooth out float k;` | `@smooth f32 kind` | no |
| `centroid out float k;` | `@centroid f32 kind` | no |
| `noperspective out float k;` (3.30) | `@noperspective f32 kind` | no |
| `invariant gl_Position;` | `@invariant f32 kind` | no |
| `out mat2 m;` | `[2,2]f32 m` | no |
| `out float w[2];` | `[2]f32 w` | spelled |
| `out float w[5];` | `[5]f32 w` | no |

A varying is a 32-bit scalar or a vector of 2 to 4. Integers are flat without a mark.
`[2]f32` is a vector, so it stands for `float w[2]` too. The GL text declares `gl_Position`
invariant already.

<!-- ctx: vert -->
| GLSL | DadoGL | |
|---|---|---|
| `gl_Position = p;` | `return V(v3 ++ 1.0, v2, v3)` | spelled |
| `gl_VertexID` | `u32 n = #vertex_index` | spelled |
| `gl_InstanceID` | `u32 n = #instance_index` | spelled |
| `gl_PointSize = 4.0;` | `#point_size = 4.0` | no |
| `gl_ClipDistance` | `f32 d = #clip_distance` | no |
| (depth `-w..w`, as GL matrices give) | `[4]f32 c = #clip_from_gl(mvp * v4)` | spelled |
| `textureLod` in a vertex shader | `[4]f32 r = #sample_level(tex, smp, i.pos, 0.0)` | spelled |
| `texture` in a vertex shader | `[4]f32 r = #sample(tex, smp, i.pos)` | no |

`vertex` returns the whole output value. DadoGL's clip depth runs 0 to w. Wrap a position
made with GL-style matrices in `#clip_from_gl`.

<!-- ctx: frag -->
| GLSL | DadoGL | |
|---|---|---|
| `gl_FragCoord` | `[4]f32 r = #frag_coord` | spelled |
| `gl_FrontFacing` | `bool r = #front_facing` | spelled |
| `gl_PointCoord` | `[2]f32 r = #point_coord` | no |
| `gl_PrimitiveID` (3.30) | `i32 r = #primitive_id` | no |
| `discard;` | `if a > 0.5: discard` | same |

`#frag_coord.y` counts from the bottom in GL and from the top in WebGPU and Metal. See
[at the end](#where-results-differ).

<!-- ctx: out -->
| GLSL | DadoGL | |
|---|---|---|
| `out vec4 color;` | `[4]f32 color` | spelled |
| `layout(location = 1) out vec4 more;` | `[4]f32 first` `[4]f32 more` | spelled |
| `out ivec4 ids;` | `[4]i32 ids` | spelled |
| `out uvec4 bits;` | `[4]u32 bits` | spelled |
| `gl_FragDepth = 0.5;` | `@depth f32 z` | spelled |
| `out vec3 rgb;` | `[4]f32 color` `[3]f32 rgb` | spelled |
| `out float x;` | `f32 x` `[4]f32 color` | spelled |

`fragment` returns `[4]f32`, `[4]i32`, `[4]u32`, or a `type` of outputs. Outputs take their
locations in declaration order.

Geometry shaders (3.30) do not exist in DadoGL.

## Uniforms and textures

Declare a uniform at the top of the `.dadogl` file. The host sets it by a checked name,
such as `Lit.tint`.

<!-- ctx: top -->
| GLSL | DadoGL | |
|---|---|---|
| `uniform float time;` | `f32 time2` | spelled |
| `uniform int n; uniform uint m;` | `i32 n` `u32 m` | spelled |
| `uniform vec3 c;` | `[3]f32 c` | spelled |
| `uniform ivec2 size;` | `[2]i32 size` | spelled |
| `uniform bool on;` | `bool on` `f32 use_it():` `    return 1.0 if on else 0.0` `const f32 Z = 0.0` | no |
| `uniform mat4 m;` | `[4,4]f32 model` | spelled |
| `uniform mat2 r;` | `[2,2]f32 rot` | spelled |
| `uniform Light light;` (a struct) | `type Sun: ([3]f32 dir, f32 power)` `Sun sun` | spelled |
| `uniform Block { float a; float b; };` | `type Pair: (f32 a, f32 b)` `Pair pair` | spelled |
| `uniform Light lights[4];` | `type Lamp: ([3]f32 dir, f32 power)` `[4]Lamp lamps` | spelled |
| `uniform samplerBuffer items;`, a read-only buffer | `[]const f32 items` `f32 use_it():` `    return items[0]` | spelled |
| `uniform vec4 cs[4];` | `[4][4]f32 cs` | spelled |
| `sampler2D tex;` | `texture2 other` `sampler(linear, clamp) other_sampler` | spelled |
| `isampler2D`, `usampler2D` | `texture2_i32 ti` `texture2_u32 tu` | spelled |
| `sampler2DArray`, `texture(arr, vec3(uv, layer))` | `texture2_array layers` `sampler(linear, clamp) ls` `[4]f32 look():` `    [2]f32 uv = [0.5, 0.5]` `    return #sample(layers, ls, uv ++ f32(2.0))` | spelled |
| `sampler3D` | `texture3 t` | no |
| `samplerCube` | `texture_cube t` | no |
| `sampler2DShadow` | `sampler_shadow s` | no |
| mirrored repeat | `sampler(linear, mirror) s` | no |
| mipmap filter | `sampler(mipmap, repeat) s` | no |

A texture and its sampler are two declarations. A sampler is `nearest` or `linear`, with
`clamp` or `repeat`. 1D, rectangle, buffer and multisample samplers do not exist either.

Some uniforms work in GL text only. The other targets lay memory out differently, and the
compiler refuses instead of repacking:

<!-- ctx: unit -->
| GLSL | DadoGL | |
|---|---|---|
| `uniform mat3 n;` | `[3,3]f32 n` | GL only |
| `uniform float w[8];` | `[8]f32 w` | GL only |
| `uniform vec3 ps[2];` | `[2][3]f32 ps` | GL only |

For all targets, pass a `mat3` as three padded columns (`[3][4]f32`).

## Types and building values

`view`, `type`, `in`, `enum` and `distinct` are Dado keywords, so `vec3 view` needs another
name, such as `to_eye` (`ERR0209`).

<!-- ctx: frag -->
| GLSL | DadoGL | |
|---|---|---|
| `float x = 1.5;` | `f32 x = 1.5` | spelled |
| `int i = 1; uint n = 1u;` | `i32 i = 1` `u32 n = 1` | spelled |
| `1u`, `1.0f` | `u32 n = 1u` | no |
| `bool t = true;` | `bool t = true` | same |
| `double` (not in 3.30) | `f64 d = 1.0` | no |
| `vec2 r = vec2(a, b);` | `[2]f32 r = [a, b]` | spelled |
| `vec3 r = vec3(1.0);` | `[3]f32 r = [1.0, 1.0, 1.0]` | spelled |
| `vec3 r = vec3(a);` (one variable) | `[3]f32 r = a` | no |
| `vec3(a)` | `[3]f32 r = vec3(a)` | no |
| `vec4(n, 1.0)` | `[4]f32 r = v3 ++ 1.0` | spelled |
| `vec4(v2, v2)` | `[4]f32 r = v2 ++ v2` | spelled |
| `vec3(a, v2)` | `[3]f32 r = a ++ v2` | spelled |
| `ivec3`, `uvec3`, `bvec4` | `[3]i32 i3 = [k, j, 0]` `[3]u32 u3 = [u, u, u]` `[4]bool b4 = [p, q, p, q]` | spelled |
| `vec3(ivec3)` | `[3]f32 r = [f32(k), f32(j), f32(k)]` | spelled |
| `vec3 r = vec3(i3);` | `[3]i32 i3 = [k, j, 0]` `[3]f32 r = f32(i3)` | no |
| `float(k)`, `int(a)`, `uint(a)` | `f32 x = f32(k)` `i32 y = i32(a)` `u32 z = u32(a)` | same |
| `float(p)` | `f32 x = 1.0 if p else 0.0` | spelled |
| `float(p)` as a call | `f32 x = f32(p)` | no |
| `bool(k)` | `bool t = k != 0` | spelled |
| `k * a` (int converts by itself) | `f32 r = k * a` | no |
| `mat3 m = mat3(1.0);` | `[3,3]f32 m = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]` | spelled |
| `mat3 m = mat3(c0, c1, c2);` | `[3,3]f32 m = [v3, v3, v3]` | spelled |
| `mat3 m = mat3(m4);` | `[3,3]f32 m = [[mvp[0][0], mvp[0][1], mvp[0][2]], [mvp[1][0], mvp[1][1], mvp[1][2]], [mvp[2][0], mvp[2][1], mvp[2][2]]]` | spelled |
| `mat3x2` (3 columns, 2 rows) | `[2][3]f32 cols = [[a, b], [b, a], [a, a]]` `[2,3]f32 m` | no |
| `mat3x2 m;` then fill it | `[2,3]f32 m` `m[0][1] = a` `[2]f32 r = m * v3` | spelled |
| `struct S { vec3 d; float p; };` | `Light l = Light(v3, a)` | spelled |
| `float w[4] = float[](...);` | `[4]f32 w = [a, b, a, b]` | spelled |
| `w.length()` | `[4]f32 w = [a, b, a, b]` `i32 n = i32(#len(w))` | spelled |
| `float g[2][2];` | `[2][2]f32 g = [[1.0, 2.0], [3.0, 4.0]]` | spelled |
| `const float K = 2.0;` | `const f32 K = 2.0` | spelled |
| `float x;` (undefined) | `f32 x` | spelled |

`Light` is `type Light: ([3]f32 dir, f32 power)`. A declaration with no value is zero.
`[R,C]f32` has R rows and C columns. `m[i]` is column `i`, as in GLSL. A literal lists
columns.

## Operators and swizzles

<!-- ctx: frag -->
| GLSL | DadoGL | |
|---|---|---|
| `+ - * /` on vectors | `[3]f32 r = v3 + v3 - v3 * v3 / v3` | same |
| vector and scalar | `[3]f32 r = v3 * a + b` | same |
| `-v` | `[3]f32 r = -v3` | same |
| `+a` | `f32 r = +a` | no |
| `m * m`, `m * v` | `[3,3]f32 n = m3 * m3` `[3]f32 r = m3 * v3` | same |
| `v * m` | `[3]f32 r = v3 * m3` | no |
| `v * m`, written | `[3]f32 r = #transpose(m3) * v3` | spelled |
| `m * 2.0`, `m + m` | `[3,3]f32 r = m3 * 2.0 + m3` | same |
| `m / a` | `[3,3]f32 r = m3 / a` | no |
| `%` | `i32 r = k % j` | same |
| `%` on floats | `f32 r = a % b` | no |
| `& \| << >>` | `i32 r = (k & j) \| (k << 2) \| (k >> 1)` | same |
| `^` (exclusive or) | `i32 r = k ~ j` | spelled |
| `~k` | `i32 r = ~k` | same |
| `== != < <= > >=` | `bool r = a <= b && k != j` | same |
| `&& \|\| !` | `bool r = !p && q \|\| p` | same |
| `^^` | `bool r = p != q` | spelled |
| `v == w` (one bool) | `bool r = v3 == v3` | same |
| `p ? x : y` | `f32 r = a if p else b` | spelled |
| `p ? x : y` as in C | `f32 r = p ? a : b` | no |
| `+= -= *= /=` | `f32 r = a` `r += b` `r *= 2.0` `r /= 2.0` | same |
| `%= <<= >>= &= \|= ^=` | `i32 x = k` `x %= 3` `x <<= 2` `x &= j` `x ~= j` | spelled |
| `i++`, `++i` | `i32 i = k` `i++` | no |
| `a, b` (comma operator) | `f32 r = (a, b)` | no |
| `v.x`, `v.rgb`, `v.zyx`, `v.xyxy` | `[3]f32 r = v4.rgb + v3.zyx` `[4]f32 s = v2.xyxy` `f32 t = v3.x` | same |
| `v[i]` | `f32 r = v3[k]` | same |
| `v.x = 1.0;` | `[3]f32 r = v3` `r.x = 1.0` | same |
| `v.xy = w;` | `[3]f32 r = v3` `r.xy = v2` | same |
| `m[1][0]` | `f32 r = m3[1][0]` | same |

Several axes are read and written: `v.xy = v.yx` swaps, and `v.xy += w` works too.

## Functions

`math` names are `core:math`'s. Their `_f32` forms take and give `f32`. A function on a
vector lives in `linalg`, or is written per axis.

### Angles and exponentials

<!-- ctx: frag -->
| GLSL | DadoGL | |
|---|---|---|
| `radians(a)` | `f32 r = math.radians_f32(a)` | spelled |
| `degrees(a)` | `f32 r = math.degrees_f32(a)` | spelled |
| `sin(a)` | `f32 r = math.sine_f32(a)` | spelled |
| `cos(a)` | `f32 r = math.cosine_f32(a)` | spelled |
| `tan(a)` | `f32 r = math.tangent_f32(a)` | spelled |
| `asin(a)` | `f32 r = math.arcsine_f32(a)` | spelled |
| `acos(a)` | `f32 r = math.arccosine_f32(a)` | spelled |
| `atan(a)` | `f32 r = math.arctangent_f32(a)` | spelled |
| `atan(y, x)` | `f32 r = math.angle_f32(a, b)` | spelled |
| `sin(vec3)` and the like | `[3]f32 r = [math.sine_f32(v3.x), math.sine_f32(v3.y), math.sine_f32(v3.z)]` | spelled |
| `sin(vec3)` in one call | `[3]f32 r = math.sine_f32(v3)` | no |
| `sinh(a)` | `f32 r = 0.5 * (math.e_to_f32(a) - math.e_to_f32(-a))` | spelled |
| `cosh(a)` | `f32 r = 0.5 * (math.e_to_f32(a) + math.e_to_f32(-a))` | spelled |
| `tanh(a)` | `f32 x = math.e_to_f32(a)` `f32 y = math.e_to_f32(-a)` `f32 r = (x - y) / (x + y)` | spelled |
| `sinh` from `core:math` | `f32 r = f32(math.hyperbolic_sine(f64(a)))` | no |
| `atanh(a)` | `f32 r = 0.5 * math.ln_f32((1.0 + a) / (1.0 - a))` | spelled |
| `asinh(a)` | `f32 r = math.ln_f32(a + math.root_f32(a * a + 1.0))` | spelled |
| `acosh(a)` | `f32 r = math.ln_f32(a + math.root_f32(a * a - 1.0))` | spelled |
| `pow(a, b)` | `f32 r = math.raised_f32(a, b)` | spelled |
| `exp(a)` | `f32 r = math.e_to_f32(a)` | spelled |
| `log(a)` | `f32 r = math.ln_f32(a)` | spelled |
| `exp2(a)` | `f32 r = math.two_to_f32(a)` | spelled |
| `log2(a)` | `f32 r = math.log_2_f32(a)` | spelled |
| `sqrt(a)` | `f32 r = math.root_f32(a)` | spelled |
| `inversesqrt(a)` | `f32 r = 1.0 / math.root_f32(a)` | spelled |

The spelled-out hyperbolics are formulas, not the built-ins. Their rounding was not measured.

### Common functions

<!-- ctx: frag -->
| GLSL | DadoGL | |
|---|---|---|
| `abs(a)` | `f32 r = math.abs_f32(a)` | spelled |
| `abs(k)` | `i32 r = k if k >= 0 else -k` | spelled |
| `math.abs` of an `int` | `i32 r = math.abs(k)` | no |
| `sign(a)`, `sign(k)` | `f32 r = math.sign(a)` `i32 s = math.sign(k)` | spelled |
| `floor(a)` | `f32 r = f32(math.down(f64(a)))` | spelled |
| `ceil(a)` | `f32 r = f32(math.up(f64(a)))` | spelled |
| `trunc(a)` | `f32 r = f32(math.toward_zero(f64(a)))` | spelled |
| `round(a)` | `f32 r = f32(math.down(f64(a + 0.5)))` | spelled |
| `math.nearest` | `f32 r = f32(math.nearest(f64(a)))` | no |
| `roundEven(a)` | `f32 r = f32(math.nearest_even(f64(a)))` | no |
| `fract(a)` | `f32 r = math.fract(a)` | spelled |
| `mod(a, b)` | `f32 r = math.mod(a, b)` | spelled |
| `modf(a, i)` | `f32 whole = f32(math.toward_zero(f64(a)))` `f32 part = a - whole` | spelled |
| `min(a, b)`, `max(a, b)` | `f32 r = math.min(a, b)` `i32 s = math.max(k, j)` | spelled |
| `clamp(x, lo, hi)`, scalars (there is no `#clamp`) | `f32 r = math.clamp(a, 0.0, 1.0)` | spelled |
| `mix(a, b, t)` | `f32 r = math.lerp(a, b, 0.5)` | spelled |
| `mix(x, y, bool)` | `f32 r = b if p else a` | spelled |
| `step(edge, x)` | `f32 r = math.step(0.5, a)` | spelled |
| `smoothstep(e0, e1, x)` | `f32 r = math.smoothstep(0.0, 1.0, a)` | spelled |
| `isnan(a)` | `bool r = a != a` | spelled |
| `isinf(a)` | `bool r = math.abs_f32(a) > 3.4e38` | spelled |
| `floatBitsToInt`, `floatBitsToUint` | `u32 r = math.f32_bits(a)` | no |
| `intBitsToFloat`, `uintBitsToFloat` | `f32 r = #from_bits(f32, u)` | no |
| `packSnorm2x16` and the other packs (ES 3.00) | `u32 r = math.pack_snorm2x16(v2)` | no |
| `noise1` and the others | `f32 r = math.noise1(a)` | no |

`isnan` and `isinf` may not work on a GPU that assumes no NaN or infinity. This was not measured.

### Geometry and matrices

<!-- ctx: frag -->
| GLSL | DadoGL | |
|---|---|---|
| `length(v)` | `f32 r = linalg.length(v3)` | spelled |
| `math.length` | `f32 r = math.length(v3)` | no |
| `distance(v, w)` | `f32 r = linalg.distance(v3, v3)` | spelled |
| `dot(v, w)` | `f32 r = linalg.dot(v3, v3)` | spelled |
| `cross(v, w)` | `[3]f32 r = linalg.cross(v3, v3)` | spelled |
| `normalize(v)` | `[3]f32 r = linalg.normalize(v3)` | spelled |
| `reflect(i, n)` | `[3]f32 r = linalg.reflect(v3, v.normal)` | spelled |
| `refract(i, n, eta)` | `[3]f32 r = linalg.refract(v3, v.normal, a)` | spelled |
| `faceforward(n, i, nref)` | `[3]f32 r = linalg.faceforward(v.normal, v3, v.normal)` | spelled |
| `abs`, `sign` on vectors | `[3]f32 r = linalg.abs(v3) + linalg.sign(v3)` | spelled |
| `fract`, `mod`, `step` on vectors | `[3]f32 r = linalg.fract(v3) + linalg.mod(v3, v3) + linalg.step(v3, v3)` | spelled |
| `min`, `max`, `clamp` on vectors | `[3]f32 lo = [0.0, 0.0, 0.0]` `[3]f32 r = linalg.clamp(linalg.max(linalg.min(v3, v3), v3), lo, v3)` | spelled |
| `clamp(vec3, float, float)` | `[3]f32 r = linalg.clamp(v3, f32(0.0), f32(1.0))` | no |
| `math.min` on vectors | `[3]f32 r = math.min(v3, v3)` | no |
| `mix(v, w, t)` with a float `t` | `[3]f32 r = linalg.lerp(v3, v3, a)` | spelled |
| `mix(v, w, t)` with a vector `t` | `[3]f32 r = linalg.mix(v3, v3, v3)` | spelled |
| `transpose(m)` | `[3,3]f32 r = #transpose(m3)` | spelled |
| `determinant(m)` | `f32 r = linalg.determinant3(m3)` `f32 s = linalg.determinant4(mvp)` | spelled |
| `inverse(m)` | `[3,3]f32 r = linalg.inverse3(m3)` `[4,4]f32 s = linalg.inverse4(mvp)` | spelled |
| `inverse(mat2)` | `[2,2]f32 m = [[a, 0.0], [0.0, b]]` `[2,2]f32 r = linalg.inverse2(m)` | spelled |
| `outerProduct(c, r)` | `[3,3]f32 r = linalg.outer_product(v3, v3)` | spelled |
| `matrixCompMult(m, n)` | `[3,3]f32 r = [[m3[0][0] * m3[0][0], m3[0][1] * m3[0][1], m3[0][2] * m3[0][2]], m3[1], m3[2]]` | spelled |
| `lessThan`, `lessThanEqual` | `[3]bool r = linalg.less(v3, v3)` `[3]bool s = linalg.less_equal(v3, v3)` | spelled |
| `greaterThan`, `greaterThanEqual` | `[3]bool r = linalg.greater(v3, v3)` `[3]bool s = linalg.greater_equal(v3, v3)` | spelled |
| `equal`, `notEqual` | `[3]bool r = linalg.equal(v3, v3)` `[3]bool s = linalg.not_equal(v3, v3)` | spelled |
| `any`, `all` | `[2]bool t = [p, q]` `bool r = linalg.any(t) && linalg.all(t)` | spelled |
| `not(bvec3)` | `[3]bool r = [!p, !q, !p]` | spelled |

`matrixCompMult` is written column by column; the row above does the first column only.
`linalg.perspective`, `linalg.look_at` and the quaternion builders do not compile in a shader.
Build those in the program and pass the matrix in.

### Texture functions and derivatives

<!-- ctx: frag -->
| GLSL | DadoGL | |
|---|---|---|
| `texture(s, uv)` | `[4]f32 r = #sample(tex, smp, v2)` | spelled |
| `texture(s, uv, bias)` | `[4]f32 r = #sample(tex, smp, v2, 1.0)` | no |
| `textureLod` | `[4]f32 r = #sample_level(tex, smp, v2, 1.0)` | spelled |
| `textureGrad` | `[4]f32 r = #sample_grad(tex, smp, v2, v2, v2)` | spelled |
| `textureProj` | `[4]f32 r = #sample(tex, smp, v3.xy / v3.z)` | spelled |
| `textureOffset` | `[4]f32 r = #sample(tex, smp, v2 + [1.0, 0.0] / [f32(#texture_size(tex, 0).x), f32(#texture_size(tex, 0).y)])` | spelled |
| `texelFetch` | `[4]f32 r = #texel(tex, [k, j], 0)` | spelled |
| `texelFetchOffset` | `[4]f32 r = #texel(tex, [k + 1, j + 2], 0)` | spelled |
| `textureSize` | `[2]i32 r = #texture_size(tex, 0)` | spelled |
| `textureGather` (not in 3.30) | `[4]f32 r = #gather(tex, smp, v2)` | no |
| `dFdx`, `dFdy`, `fwidth` of a float | `f32 r = #dfdx(a) + #dfdy(a) + #fwidth(a)` | spelled |
| `dFdx` of a vector | `[2]f32 r = #dfdx(v2)` | no |
| `dFdx` of a vector, per axis | `[2]f32 r = [#dfdx(v2.x), #dfdx(v2.y)]` | spelled |
| `texture` inside an `if` on a varying | `if a > 0.5:` `    [4]f32 r = #sample(tex, smp, v2)` | no |

The other `textureProj…` and `…Offset` forms are built from the rows above.
`#sample` and the derivatives must be reached by every neighbouring fragment. GLSL leaves
the other case undefined; DadoGL refuses it.

## Control flow and your own functions

<!-- ctx: frag -->
| GLSL | DadoGL | |
|---|---|---|
| `if / else if / else` | `if p:` `    a = 1.0` `else if q:` `    a = 2.0` `else:` `    a = 3.0` | spelled |
| `for (int i = 0; i < 4; i++)` | `for i in 0..<4:` `    a += 1.0` | spelled |
| `while (c)` | `for a < 3.0:` `    a += 1.0` | spelled |
| `do { } while (c);` | `do:` `    a += 1.0` | no |
| `do`, written | `for:` `    a += 1.0` `    if a > 3.0: break` | spelled |
| `break`, `continue` | `for i in 0..<4:` `    if i == k: continue` `    if i == j: break` `    a += 1.0` | same |
| `switch` with fallthrough | `switch k:` `    case 0:` `        a = 1.0` `        fallthrough` `    case 1, 2:` `        a += 1.0` `    else:` `        a = 3.0` | spelled |
| `return` in the middle | `if a > 0.5: return [1.0, 0.0, 0.0, 1.0]` | spelled |
| (no such thing) | `defer a += 1.0` | spelled |

A `case` does not fall through unless it says so. A `switch` on an enum needs `else`.

<!-- ctx: top -->
| GLSL | DadoGL | |
|---|---|---|
| `float half_of(float x) { ... }` | `f32 half_of(f32 x):` `    return x * 0.5` | spelled |
| several results through `out` | `(f32, f32) two(f32 x):` `    return (x, x)` | spelled |
| `out`, `inout` parameters | `void set_one(^f32 x):` `    x^ = 1.0` `[4]f32 use_it():` `    f32 x = 0.0` `    set_one(&x)` `    return [x, x, x, x]` | no |
| overloading | `f32 g(f32 x):` `    return x` `f32 g([2]f32 x):` `    return x.x` | no |
| (no such thing) generics | `$T twice($T x):` `    return x + x` | spelled |
| (no such thing) default values | `f32 scaled(f32 x, f32 k = 2.0):` `    return x * k` | spelled |
| recursion (refused by GLSL too) | `i32 down(i32 n):` `    if n <= 0: return 0` `    return down(n - 1)` `i32 start = 0` | no |
| writable global | `f32 counter` `void bump():` `    counter = 1.0` | no |
| `const float W[3]` | `const [3]f32 W = [0.25, 0.5, 0.25]` | spelled |
| passing a `sampler2D` to a function | `[4]f32 get(texture2 t, [2]f32 uv):` `    return #sample(t, smp, uv)` | no |
| `precision mediump float;` | `precision mediump f32` | no |

An unused function is not compiled, so a row that must be refused is called by the test.
There are no precision qualifiers: GL text is always `highp`.

## Preprocessor

There is no preprocessor. These do its jobs.

<!-- ctx: top -->
| GLSL | DadoGL | |
|---|---|---|
| `#define SCALE 2.0` | `const f32 SCALE = 2.0` | spelled |
| `#define SQ(x) ((x) * (x))` | `$T sq($T x):` `    return x * x` | spelled |
| `#define` itself | `#define A 1` | no |
| `#ifdef SHADOWS` | `@const bool SHADOWS = true` `when SHADOWS:` `    const f32 SHADE = 0.5` `else:` `    const f32 SHADE = 1.0` | spelled |
| `#if __VERSION__ >= 410` | `when #GL == #GLSL && #GL_VERSION >= 410:` `    const f32 NEW = 1.0` `else:` `    const f32 NEW = 0.0` | spelled |
| `#ifdef GL_ES` | `when #GL == #ESSL:` `    const f32 MOBILE = 1.0` `else:` `    const f32 MOBILE = 0.0` | spelled |
| `#extension` | `#extension GL_OES_standard_derivatives : enable` | no |
| `#line`, `#pragma` | `#pragma optimize(off)` | no |

<!-- ctx: head -->
| GLSL | DadoGL | |
|---|---|---|
| `#include` | `import "core:strings"` | spelled |

`@const` values can be set from the command line with `-D NAME=value`.

Shared shader code needs no include. A shader names what another `.dadogl` file declares:
`Lit.wave` in the same package, `pkg.Lit.x` or `pkg.name` through an import. See
[the guide](dadogl.md#shaders-that-use-other-shaders).

## Different on purpose

| case | GLSL | DadoGL |
|---|---|---|
| array index out of range | undefined | a read gives 0, a write is dropped; a constant index is a compile error |
| `k / 0`, `k % 0` | undefined | 0 |
| `%` with a negative operand | undefined | the sign of the left side, as in C |
| shift by 32 or more, or by a negative count | undefined | 0, or -1 for `>>` of a negative value |
| float to int out of range, or NaN | undefined | the nearest end of the range; NaN gives 0 |
| `pow` of a negative base | undefined | as C's `pow` |
| `atan(0.0, 0.0)` | undefined | 0 |
| `texture` in non-uniform control flow | undefined | a compile error |
| conversions | some are automatic | all are written |
| clip depth | -w to w | 0 to w (`#clip_from_gl`) |

## Where results differ

**Trigonometry varies by driver:** within 0.0000004 on an Apple M4, and up to 0.0004
(arcsine) on Mesa's software driver. The tables below do not cover it.

Measured on 2026-12-27 with Mesa 25.2.8 llvmpipe (software), GLSL 4.30, in compute. Each
line compares hand-written GLSL with the GLSL DadoGL wrote, on the same inputs. A real GPU
may differ.

| expression | hand-written GLSL | DadoGL |
|---|---|---|
| `step(1.0, NaN)`, `step(NaN, 1.0)` | 0.0 | 1.0 |
| `sign(0.0)`, `sign(NaN)` | 0.0 | -0.0 (compares equal to 0.0) |
| `pow(-2.0, 2.0)`, `pow(-2.0, 3.0)` | NaN | 4.0, -8.0 |
| `pow(0.0, 0.0)`, `pow(0.0, -1.0)` | 0.0 | 1.0, infinity |
| `pow(1.0, NaN)` | NaN | 1.0 |
| `atan(0.0, 0.0)` | 2.3561912 | 0.0 |
| `mix(-8.0, 1.0/3.0, 0.5)` against `math.lerp` | -3.8333333 | -3.8333335 (one unit in the last place) |
| `mix(inf, 1.0, 0.5)` against `math.lerp` | infinity | NaN |
| `-7 % 2`, `7 % -2` | 1, 7 | -1, 1 |
| `5 % 0` | -1 | 0 |
| `1 << 33`, `1 << -1` | 2, -2147483648 | 0, 0 |
| `-8 >> 32` | -8 | -1 |

The same expressions for `min`, `max`, `clamp`, `smoothstep`, `mod`, `fract`, `sqrt`,
`abs`, `floor`, `a / b`, `int(a)`, `k / j`, `+` and `*` gave the same bits.

The same Dado expression on the CPU (gcc, `--release`) against DadoGL on llvmpipe:

| expression | CPU | llvmpipe |
|---|---|---|
| `math.min(NaN, 1.0)`, `math.max(NaN, 1.0)` | NaN | 1.0 |
| `math.clamp(NaN, 0.0, 1.0)`, `math.smoothstep(0.0, 1.0, NaN)` | NaN | 0.0 |
| `math.sign(NaN)`, `math.sign(0.0)` | 0.0 | -0.0 |

Integer division by zero stops a program on the CPU and gives 0 in a shader.
Other float results in these runs (`atan(y, x)` is the one trigonometric function among them)
agreed to within 1 part in 100,000.

Between targets:

- `#frag_coord.y` counts from the bottom in GL text and from the top in WGSL and MSL. The GL
  side was measured with raylib on llvmpipe. The others are the targets' own rule.
- A `@flat` value comes from the last vertex in GL and the first in WebGPU and Metal. Give
  all three vertices the same value.
- A matrix product may be fused by a GPU, so its last bits can differ from the CPU's.
