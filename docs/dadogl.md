# DadoGL: shaders in Dado

DadoGL is the shader dialect of Dado. You write shaders in `.dadogl` files, with Dado's
syntax and types. The compiler turns them into GLSL, WGSL or Metal when it builds your
program.

**It is experimental and opt-in. It may change in any release.** Without
`--experimental-shader` nothing here exists.

If you know GLSL, read [the cheatsheet](dadogl-for-glsl.md) too.

## A first shader

Three files in one directory. `shared.dado` holds types that the program and the shader
both use:

```dado file=first/shared.dado
package main

// raylib hands each corner of what it draws to the shader under this name.
type Corner:
    [3]f32 vertexPosition

// What the program sends to the shader.
type Look:
    [3]f32 colour
    f32 width
```

`Tint.dadogl` is the shader:

```dadogl file=first/Tint.dadogl
package main

[4,4]f32 mvp            // raylib sets this one itself
Look look               // the program sets this one
@vertex []Corner corners

type V:
    @position [4]f32 position

V vertex(Corner c):
    [4]f32 p = mvp * (c.vertexPosition ++ 1.0)
    return V(#clip_from_gl(p))

[4]f32 fragment(V v):
    f32 across = #frag_coord.x / look.width
    return (look.colour * across) ++ 1.0
```

`main.dado` is the program:

```dado file=first/main.dado
package main

import "vendor:raylib"
import "vendor:raylib/raylib_shader"

i32 main():
    raylib.InitWindow(640, 360, "first DadoGL shader")
    defer raylib.CloseWindow()

    raylib_shader.Handle tint = raylib_shader.load(#shader_load(Tint))
    defer raylib_shader.free(tint)
    Look look = ([1.0, 0.6, 0.1], 640.0)

    for !raylib.WindowShouldClose():
        raylib.BeginDrawing()
        raylib.ClearBackground(raylib.Color(0, 0, 0, 255))
        raylib_shader.begin(tint)
        _ = raylib_shader.set(tint, Tint.look, look)
        raylib.DrawRectangle(0, 0, 640, 360, raylib.Color(255, 255, 255, 255))
        raylib_shader.end()
        raylib.EndDrawing()
    return 0
```

Run it from the directory that holds these files:

```sh
dado run . --experimental-shader
```

The window shows orange, black on the left and full on the right. It needs raylib 6. If the
linker cannot find it, set `LIBRARY_PATH` to the directory with `libraylib.a`.

## Where shaders live

- One `.dadogl` file with stage functions is one shader. The file name is the shader's name:
  `Tint.dadogl` is `#shader_load(Tint)`.
- The file is part of its package. It sees the package's `.dado` types and functions.
- There is no shader code inside `.dado` files.
- Declare a type in a `.dado` file when the program must name it. A uniform struct declared
  inside a `.dadogl` file has no checked name in the program.

## Vertex, fragment and the marks

`vertex` runs once for each corner of a triangle. It says where the corner goes.
`fragment` runs once for each pixel the triangle covers. It says what colour the pixel is.
The marks tell the compiler what a declaration is for.

| mark | in plain words |
|---|---|
| `@vertex []T name` | a list of `T`, one for each corner. `vertex` takes one `T`. |
| `@instance []T name` | a list of `T`, one for each copy drawn. `vertex` takes it as a second parameter. |
| `@position` | the member that says where the corner goes on screen. There is exactly one. |
| `@flat` | do not blend this value across the triangle. Integers are never blended. |
| `@depth` | a fragment output that replaces the pixel's depth. |

```dadogl file=marks/Field.dadogl
package main

type Corner: ([2]f32 pos)
type Copy: ([2]f32 offset, f32 kind)

@vertex []Corner corners
@instance []Copy copies

type V:
    @position [4]f32 position
    @flat f32 kind
    [2]f32 uv

type F:
    [4]f32 colour
    @depth f32 depth

V vertex(Corner c, Copy k):
    [2]f32 p = c.pos * 0.1 + k.offset
    return V(p ++ [f32(0.0), 1.0], k.kind, c.pos)

F fragment(V v):
    if v.uv.x * v.uv.x + v.uv.y * v.uv.y > 1.0:
        discard
    [4]f32 colour = [v.kind, v.uv.x, v.uv.y, 1.0]
    return F(colour, 0.5)
```

Depth in a position runs from 0 to w. GL-style matrices (raylib's, `core:linalg`'s) give
-w to w. Pass such a position through `#clip_from_gl`.

A `type` as the varyings holds 32-bit scalars and vectors only: no matrices, no structs.

## Uniforms: declared once

A uniform is a value the program sends to the shader. Declare its type in a `.dado` file,
and declare the uniform in the shader. The program then sets it by a checked name:

```dado
_ = raylib_shader.set(tint, Tint.look, look)
```

`Tint.look` carries the type. A value of another type is a compile error. So is a name the
shader does not have. There is no second copy of the struct to keep in step.

Two ways to set:

- `set` sets by checked name. A literal array written in the call is read as `f64` and
  refused: declare it as `[N]f32` first, or use `set_vec(h, Name.x, [1.0, 0.5, 0.0])`.
- `set_uniforms` sets by a string.

Limits. A `bool` uniform is refused. A struct or array whose layout differs between the
program and the target is refused, not repacked. GL text packs uniforms, so `glsl…` and
`essl300` accept more than `wgsl` and `msl23`. For example, a `[3,3]f32` uniform compiles
for GL only.

`++` joins values into a vector: `n ++ 1.0` is a `[4]f32` when `n` is a `[3]f32`.

## Textures

A texture and the way to read it are two declarations:

```dadogl file=post/Grey.dadogl
package main

type Corner:
    [3]f32 vertexPosition
    [2]f32 vertexTexCoord

[4,4]f32 mvp
@vertex []Corner corners

texture2 texture0
texture2 stain
sampler(linear, clamp) smooth_

type V:
    @position [4]f32 position
    [2]f32 uv

V vertex(Corner c):
    [4]f32 p = mvp * (c.vertexPosition ++ 1.0)
    return V(#clip_from_gl(p), c.vertexTexCoord)

[4]f32 fragment(V v):
    [4]f32 c = #sample(texture0, smooth_, v.uv)
    [4]f32 s = #sample(stain, smooth_, v.uv)
    f32 grey = c.x * 0.299 + c.y * 0.587 + c.z * 0.114
    return [grey * s.x, grey * s.y, grey * s.z, 1.0]
```

```dado file=post/main.dado
package main

import "vendor:raylib"
import "vendor:raylib/raylib_shader"

i32 main():
    raylib.InitWindow(640, 360, "textures")
    defer raylib.CloseWindow()

    raylib.Image checks = raylib.GenImageChecked(64, 64, 8, 8, raylib.Color(255, 200, 120, 255), raylib.Color(255, 255, 255, 255))
    raylib.Texture2D picture = raylib.LoadTextureFromImage(checks)
    raylib_shader.Handle grey = raylib_shader.load(#shader_load(Grey))
    defer raylib_shader.free(grey)

    for !raylib.WindowShouldClose():
        raylib.BeginDrawing()
        raylib_shader.begin(grey)
        _ = raylib_shader.texture(grey, Grey.stain, picture)
        raylib.DrawTexture(picture, 0, 0, raylib.Color(255, 255, 255, 255))
        raylib_shader.end()
        raylib.EndDrawing()
    return 0
```

- raylib binds `texture0` itself: it is the texture being drawn.
- With raylib, the filter and wrap come from the raylib texture (`SetTextureFilter`,
  `SetTextureWrap`), not from the `sampler(..)` line.
- With sokol, make the sampler from the declaration: `sokol_shader.sampler_desc`.
- Texture kinds: `texture2`, `texture2_i32`, `texture2_u32`, `texture2_array`. No cube, 3D
  or depth textures. A `texture2_array` is sampled at a `[3]f32`, the layer last:
  `#sample(layers, smp, uv ++ f32(k))`.

## Loading with raylib and sokol

`#shader_load(Name)` is what the build made. An adapter turns it into a `Handle`.

**raylib** (`vendor:raylib/raylib_shader`):

| call | does |
|---|---|
| `refusal(shader)` | why raylib cannot take it, or "". Ask before `load`. |
| `load(shader)` | a `Handle`. Call after `InitWindow`. Stops the program if it cannot. |
| `begin(h)`, `end()` | draw with the shader in between |
| `set`, `set_uniforms` | send uniforms |
| `texture(h, Name.tex, t)` | give a texture |
| `raw(h)` | the `raylib.Shader` behind it |
| `free(h)` | unload |

raylib feeds four vertex members by name, in this order: `vertexPosition`, `vertexTexCoord`,
`vertexNormal`, `vertexColor`. It sets no matrix uniform but a single `[4,4]f32`. It binds 4
textures besides `texture0`.

**sokol** (`vendor:sokol/sokol_shader`), GL back ends only. On macOS and Windows build with
`-D BACKEND=gl`.

```dadogl file=sokol/Flat.dadogl
package main

[4]f32 tint
type Corner: ([2]f32 pos)
@vertex []Corner corners

type V:
    @position [4]f32 position

V vertex(Corner c):
    return V(c.pos ++ [f32(0.0), 1.0])

[4]f32 fragment(V v):
    return tint
```

```dado file=sokol/main.dado
package main

// sokol_app is imported above sokol_gfx.
import sapp "vendor:sokol/sokol_app"
import sg "vendor:sokol/sokol_gfx"
import "vendor:sokol/sokol_shader"

private sokol_shader.Handle flat_
private sg.sg_pipeline pipeline

private void init():
    sg.sg_desc d
    sg.sg_setup(&d)
    flat_ = sokol_shader.load(#shader_load(Flat))
    sg.sg_pipeline_desc pd
    pd.shader = sokol_shader.raw(flat_)
    sokol_shader.vertex_layout(&pd, flat_)
    pipeline = sg.sg_make_pipeline(&pd)

private void draw(sg.sg_bindings bindings):
    sg.sg_apply_pipeline(pipeline)
    sg.sg_apply_bindings(&bindings)
    [4]f32 orange = [1.0, 0.5, 0.0, 1.0]
    _ = sokol_shader.set(flat_, Flat.tint, orange)
    sg.sg_draw(0, 3, 1)

i32 main():
    sapp.sapp_desc desc
    desc.init_cb = init
    sapp.sapp_run(&desc)
    return 0
```

This shows the calls only; it does not open a pass or fill a buffer.
`example/sokol_shader` is a complete program. Set uniforms after the pipeline is applied.
For textures use `view_slot` and `sampler_slot` to find the place in `sg_bindings`.

A zero or freed handle stops the program, in both adapters.

## Sharing functions between Dado and shaders

A function in a `.dado` file can be called from a shader. It is the same source, compiled
for both. A function from an imported package works too.

```dado file=share/wave.dado
package main

import "core:math"

// The program uses it to place things. The shader uses it to draw them.
f32 wave(f32 x, f32 time):
    return 0.5 * math.sine_f32(x * 4.0 - time)
```

```dadogl file=share/Sea.dadogl
package main

f32 time
type Corner: ([2]f32 pos)
@vertex []Corner corners

type V:
    @position [4]f32 position

V vertex(Corner c):
    return V([c.pos.x, c.pos.y + wave(c.pos.x, time), 0.0, 1.0])

[4]f32 fragment(V v):
    return [0.1, 0.4, 0.8, 1.0]
```

What a shared function cannot do if a shader calls it: recurse, use pointers, `ref` memory,
strings, `f64`, or `foreign` code, or call `panic`. The error shows the chain from the
shader to the line.

`core:math` computes in `f64`. In a shader, use the `_f32` forms, or `f32(math.f(f64(x)))`
for the few that have no `_f32` form (`down`, `up`, `toward_zero`).

## Shaders that use other shaders

A `.dadogl` file may use what other `.dadogl` files declare: functions, types, constants and
globals.

A library in your own package is used by **bare name**, a shader file by its file name, and
another package by its package name:

| where `lights` or `wave` is declared | shaders and the program write |
|---|---|
| a library of the same package (`lighting.dadogl`, no stage function) | `lights`, not `lighting.lights` |
| another shader of the same package (`Lit.dadogl`) | `Lit.wave` |
| a library in another package (`lighting`) | `lighting.lights` |
| a shader in another package | `pkg.Lit.x` |

A `.dadogl` file with no stage function is a **library**. `private` hides a declaration from
other files. A `global` is a uniform, a table or a texture: each shader that reaches one has its
own copy.

This library lights a surface. `lighting.dado` holds the type the program fills:

```dado file=libs/lighting/lighting.dado
package lighting

type Light: ([3]f32 dir, f32 power)
```

```dadogl file=libs/lighting/lighting.dadogl
package lighting

import "core:linalg"

[3]f32 sun
[]const Light lights

private f32 lit([3]f32 n, [3]f32 dir):
    return #max(linalg.dot(n, dir), 0.0)

f32 bright([3]f32 n):
    f32 s = lit(n, sun)
    for l in lights:
        s += lit(n, l.dir) * l.power
    return s
```

Two shaders use it. The second also uses the first one's types and a function:

```dadogl file=libs/Lit.dadogl
package main

import "./lighting"

type Corner: ([3]f32 vertexPosition)

[4,4]f32 mvp
@vertex []Corner corners

type V:
    @position [4]f32 position

V vertex(Corner c):
    return V(#clip_from_gl(mvp * (c.vertexPosition ++ 1.0)))

[4]f32 fragment(V v):
    f32 s = lighting.bright([0.0, 0.0, 1.0])
    return [s, s, s, 1.0]

f32 half(f32 x):
    return x * 0.5
```

```dadogl file=libs/Flat.dadogl
package main

import "./lighting"

[4,4]f32 mvp
@vertex []Lit.Corner corners

Lit.V vertex(Lit.Corner c):
    return Lit.V(#clip_from_gl(mvp * (c.vertexPosition ++ 1.0)))

[4]f32 fragment(Lit.V v):
    return [Lit.half(lighting.bright([0.0, 0.0, 1.0])), 0.0, 0.0, 1.0]
```

The program sets the library's names on every shader that reads them:

```dado file=libs/main.dado
package main

import "core:fmt"
import "vendor:raylib"
import "vendor:raylib/raylib_shader"
import "./lighting"

i32 main():
    raylib.InitWindow(640, 360, "shared globals and tables")
    defer raylib.CloseWindow()

    raylib_shader.Handle lit = raylib_shader.load(#shader_load(Lit))
    defer raylib_shader.free(lit)
    raylib_shader.Handle flat_ = raylib_shader.load(#shader_load(Flat))
    defer raylib_shader.free(flat_)

    [1]lighting.Light ls = [lighting.Light([0.0, 0.0, 1.0], 0.25)]
    raylib_shader.Table(lighting.Light) lights = raylib_shader.table(ls[:])
    defer raylib_shader.free_table(lights)

    for h in [lit, flat_]:
        // false, and nothing happens, where the shader does not reach the name
        _ = raylib_shader.set_vec(h, lighting.sun, [0.0, 0.0, 0.5])
    fmt.println(raylib_shader.has(lit, lighting.lights), " ", raylib_shader.has(flat_, lighting.lights))

    for !raylib.WindowShouldClose():
        // any length; every shader given the table sees it
        raylib_shader.update(lights, ls[:])
        raylib.BeginDrawing()
        raylib.ClearBackground(raylib.Color(0, 0, 0, 255))
        raylib_shader.begin(lit)
        _ = raylib_shader.set_table(lit, lighting.lights, lights)
        raylib.DrawRectangle(0, 0, 320, 360, raylib.Color(255, 255, 255, 255))
        raylib_shader.end()
        raylib_shader.begin(flat_)
        _ = raylib_shader.set_table(flat_, lighting.lights, lights)
        raylib.DrawRectangle(320, 0, 320, 360, raylib.Color(255, 255, 255, 255))
        raylib_shader.end()
        raylib.EndDrawing()
    return 0
```

The left half is light grey and the right half dark red.

- `set(h, lighting.sun, v)` answers **false, silently**, where the shader does not reach the
  name. So one loop can set the lights on every material. `has(h, name)` asks first.
- In the GL text the global is called `lighting_sun`, or `dado_lib_lighting_sun` if that
  clashes with a name of yours.
- With `raylib_shader`, raylib fills the names it knows from **another** file too: `Lit.mvp`,
  `matView`, `matProjection`, `matModel`, `matNormal`, `boneMatrices`, `colDiffuse` and
  `texture0` to `texture2`. A shader that reaches two of one, its own `mvp` beside `Lit.mvp`,
  is refused at load: declare it in one file.

## Tables

A table is a long list on the GPU. A shader declares it as `[]const T name` and reads it like
a slice: `lights[i]`, `#len(lights)`, `for l in lights`. In the program it is an object of its
own, as in the example above.

| call | does |
|---|---|
| `Table(T) t = raylib_shader.table(items[:])` | uploads the items. Call after `InitWindow`. |
| `set_table(h, Lit.items, t)` | gives it to a shader; any number of shaders. False where the shader reads no such name. |
| `update(t, items[:])` | new contents, of any length. Every shader that has it sees them. |
| `free_table(t)` | frees it |

- raylib: call `set_table` after `begin`, each time.
- sokol: call `set_table`, then `bind_tables(h, &bind)` before `sg_apply_bindings`.
- Under `@ownership(full)` a table is an owner, like a `ref`. Forgetting `free_table` is
  LNT0837 and freeing twice is LNT0832. Both messages name a field, `t.until_free_table`.

### How a table's `type` must be laid out

A table's items are read where the program put them, without repacking, so the program's
layout and the shader's have to agree. The shader starts a `[3]f32` or `[4]f32` on a
multiple of 16 bytes and a `[2]f32` on a multiple of 8, and steps from item to item by a
multiple of the largest of these. The program packs a `[3]f32` in 12 bytes, so:

- follow each `[3]f32` with one `f32`, `i32` or `u32`, or declare it `[4]f32`;
- make a `type` that holds a `[3]f32` or `[4]f32` a multiple of 16 bytes long, and one that
  holds only `[2]f32` and scalars a multiple of 8.

Anything else is `ERR1370`, "is at byte … in host memory and byte … in the shader". A
`[3]f32` alone is refused too: it is 12 bytes and the shader steps by 16. (The message
mentions `#gpu`, which does not exist; pad the `type`.)

```dado file=layout/lamp.dado
package main

// 32 bytes: each [3]f32 takes the f32 after it into its 16.
type Lamp:
    [3]f32 position
    f32 radius
    [3]f32 colour
    f32 power
```

```dadogl file=layout/Lamps.dadogl
package main

[]const Lamp lamps

type Corner: ([2]f32 pos)
@vertex []Corner corners

type V:
    @position [4]f32 position

V vertex(Corner c):
    return V(c.pos ++ [f32(0.0), 1.0])

[4]f32 fragment(V v):
    [3]f32 sum = [0.0, 0.0, 0.0]
    for l in lamps:
        sum += l.colour * l.power
    return sum ++ f32(1.0)
```

```dado file=layout/main.dado
package main

i32 main():
    _ = #shader_load(Lamps)
    return 0
```

## Profiles and `--experimental-shader`

A profile is one target language and version. A build makes each shader once per profile.

| id | what | compute, storage |
|---|---|---|
| `glsl330` | OpenGL 3.3 | no |
| `glsl410` | OpenGL 4.1 (macOS) | no |
| `glsl430` | OpenGL 4.3 | yes |
| `essl300` | WebGL 2 | no |
| `wgsl` | WebGPU | yes |
| `wgsl_subgroups` | WebGPU with subgroups | yes |
| `msl23` (or `msl`) | Metal 2.3 | yes |
| `msl23_subgroups` | Metal with SIMD reductions | yes |

There is no HLSL or SPIR-V yet.

`--experimental-shader` alone picks one profile: `essl300` for the web, `glsl410` for
macOS, else `glsl330`. Or name a list: `--experimental-shader=glsl330,essl300`. The flag
works with `dado build`, `run`, `test` and `check`.

The adapters run GL only. For WebGPU or Metal, take the text and the reflection and drive
the API yourself. To get files without a program:

```sh
dadoc --experimental-shader=wgsl,msl23 -o out Tint.dadogl
```

A shader can ask which profile it is being built for. `#GL` is `#GLSL`, `#ESSL`, `#WGSL` or
`#MSL`, and `#CPU` in the program. `#GL_VERSION` is the number. `#GL_HAS(#F)` says whether
the target has a feature itself.

```dadogl file=when/Where.dadogl
package main

type Corner: ([2]f32 pos)
@vertex []Corner corners

type V:
    @position [4]f32 position

V vertex(Corner c):
    return V(c.pos ++ [f32(0.0), 1.0])

[4]f32 fragment(V v):
    f32 y = #frag_coord.y
    when #GL == #WGSL || #GL == #MSL:
        return [y / 360.0, 0.0, 0.0, 1.0]
    else:
        return [1.0 - y / 360.0, 0.0, 0.0, 1.0]
```

## When a target cannot do something

The build stops. It does not skip the shader or drop the feature. This kernel cannot build
for WebGL 2:

```dadogl file=nocompute/Double.dadogl profiles=essl300,wgsl error="compute is not available in ESSL 3.00 (WebGL 2) [essl300]"
package main

[]const f32 source
[]f32 result

@compute(64) void double_all():
    u32 i = #global_id.x
    if i < u32(#len(source)):
        result[i] = source[i] * 2.0
```

The error names the feature, the line, why, which profiles do support it, and what you can
do. One way out is to say the shader needs the feature. It is then left out of the profiles
without it, and reported as unavailable there:

```dadogl file=requires/Double.dadogl profiles=essl300,wgsl
package main

@requires(#COMPUTE)

[]const f32 source
[]f32 result

@compute(64) void double_all():
    u32 i = #global_id.x
    if i < u32(#len(source)):
        result[i] = source[i] * 2.0
```

No adapter runs compute shaders yet. You get the text and the reflection.

Some features can be copied in software, such as `i64`. A cheap copy is allowed and
reported. A heavy one stops the build unless the file allows it:

```dadogl file=heavy/Wide.dadogl profiles=wgsl,glsl430 error="needs a heavy emulation"
package main

[]const i32 source
[]i32 result

@compute(64) void widen():
    u32 i = #global_id.x
    i64 big = i64(source[i]) * i64(source[i])
    result[i] = i32(big / i64(source[i + u32(1)]))
```

```dadogl file=allowed/Wide.dadogl profiles=wgsl,glsl430
package main

@emulate(#I64)

[]const i32 source
[]i32 result

@compute(64) void widen():
    u32 i = #global_id.x
    i64 big = i64(source[i]) * i64(source[i])
    result[i] = i32(big / i64(source[i + u32(1)]))
```

`@no_emulation` at the top of a file refuses every software copy in it. The build flag
`--no-emulation` does the same for every shader.

The feature names are `#F16`, `#I64`, `#F64`, `#SUBGROUPS`, `#STORAGE`, `#COMPUTE` and
`#ATOMICS`.

## What is different from GLSL on purpose

- Trigonometry varies by driver: within 0.0000004 on an Apple M4, up to 0.0004 (arcsine) on
  Mesa's software driver.
- A shader never does something undefined where Dado can define it. An index out of range
  reads 0 and drops writes. Integer division by zero gives 0. Out-of-range shifts give 0.
- No automatic conversions. Write `f32(k)`.
- `view`, `type`, `in`, `enum` and `distinct` are Dado keywords and cannot name anything
  (`ERR0209`): write `to_eye`, `kind`.
- One `type` carries values from `vertex` to `fragment`. The compiler checks both ends.
- `#sample` where neighbouring fragments may not all arrive is a compile error.
- Uniform names and types are checked in the program.
- A target that cannot do something is an error, not a silent fallback.

The full list, with the measured differences, is in [the cheatsheet](dadogl-for-glsl.md).

## What does not work yet

- HLSL and SPIR-V output.
- Cube, 3D and depth textures; shadow samplers; mip filtering; mirrored repeat; LOD bias.
- `^T` parameters (`out`, `inout`). Return a tuple or a `type`.
- `bool` uniforms. Matrix and array uniforms whose layout differs, outside GL.
- A texture or sampler as a function parameter.
- `f64`, and most of `core:math`'s `f64` functions.
- Point size, clip distances, centroid and no-perspective varyings, matrix varyings.
- Compute in the adapters. Adapters for WebGPU, Metal or Direct3D.
- `#shader_load` from a DadoScript.
- `#frag_coord.y` is not the same way up on every target. Check `#GL` if you use it.
- There are no precision qualifiers: GL text is `highp`.

Known driver trouble: on Mesa 25.2.8, a loop whose counter overflows can run wrong or never
end. The GLSL is correct; the driver is not.

## Trying it, and telling us

1. Add `--experimental-shader` to `dado run`, `build`, `test` or `check`.
2. A program that must also build without it declares `DADOGL_ON` and puts shader code under
   `when`. The flag makes it `true`:

```dado file=on/main.dado
package main

import "core:fmt"

@const bool DADOGL_ON = false

i32 main():
    when DADOGL_ON:
        fmt.println("shaders are built")
    else:
        fmt.println("built without shaders")
    return 0
```

3. To read the GLSL the compiler wrote, ask `dadoc`. `dado where` prints the collections path.

```sh
dadoc --collections=<collections> --experimental-shader=glsl330 -o out Lit.dadogl
# writes out.vert, out.frag and out.json
```

A report should hold:

- the shader file, or the smallest one that shows it;
- the profile (`glsl330`, `glsl410`, `essl300`, …);
- the driver lines raylib prints at start: `Vendor`, `Renderer`, `Version`;
- a picture of what you got, and what you expected;
- the output of `dado --version`.
