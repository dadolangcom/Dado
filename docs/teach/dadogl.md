# DadoGL: shaders in Dado, with raylib
Read this before you write a `.dadogl` file.

For anything per vertex or pixel, instead of GLSL. Sokol needs `dadogl-sokol` too. Experimental: build with `--experimental-shader`.

## A uniform, a table, 12,000 quads

`Glow.dadogl` is the shader `Glow`; shared types go in a `.dado` file.

```dado file=sparks/shared.dado
package main

// A table item. Each [3]f32 takes the f32 after it: 32 bytes.
type Spark: ([2]f32 centre, [2]f32 velocity, [3]f32 colour, f32 size)
```

```dadogl file=sparks/Glow.dadogl
package main

import "core:linalg"      // a shader imports for itself
import "core:math"

type Corner:
    [3]f32 vertexPosition
    [2]f32 vertexTexCoord

[4,4]f32 mvp              // raylib sets this
f32 strength              // you set this
[]const Spark sparks      // a table
@vertex []Corner corners

type V:
    @position [4]f32 position
    [2]f32 off            // -1..1 across the quad
    [3]f32 colour

// Quad i has texture coordinates i..i+0.5 by 0..1: how a vertex finds its item.
V vertex(Corner c):
    i32 i = i32(c.vertexTexCoord.x + 0.25)
    [2]f32 off = [(c.vertexTexCoord.x - f32(i)) * 4.0 - 1.0, c.vertexTexCoord.y * 2.0 - 1.0]
    Spark s = sparks[i]
    [2]f32 at = s.centre + off * s.size
    return V(#clip_from_gl(mvp * [at.x, at.y, 0.0, 1.0]), off, s.colour)

[4]f32 fragment(V v):
    f32 d = linalg.length(v.off)
    if d > 1.0:
        discard
    [3]f32 white = [1.0, 1.0, 1.0]
    [3]f32 c = linalg.lerp(v.colour, white, math.clamp(1.0 - d * 2.0, f32(0.0), f32(1.0)))
    return (c * (1.0 - d) * strength) ++ 1.0
```

```dado file=sparks/main.dado
@ownership(full)
package main

import "vendor:raylib"
import "vendor:raylib/raylib_shader"

private const i64 COUNT = 12000

i32 main():
    raylib.InitWindow(800, 600, "sparks")
    defer raylib.CloseWindow()
    raylib_shader.Handle glow = raylib_shader.load(#shader_load(Glow))
    defer raylib_shader.free(glow)
    // One white pixel: a quad drawn with it takes its texture coordinates from the source rectangle.
    raylib.Image white = raylib.GenImageColor(1, 1, raylib.Color(255, 255, 255, 255))
    raylib.Texture2D dot = raylib.LoadTextureFromImage(white)
    raylib.UnloadImage(white)
    defer raylib.UnloadTexture(dot)
    ref []Spark sparks = #make([]Spark, COUNT)
    defer #delete(sparks)
    for i in 0..<COUNT:
        [2]f32 at = [f32(i % 120) * 6.6, f32(i / 120) * 6.0]
        sparks[i] = Spark(at, [f32(i % 7) - 3.0, f32(i % 5) - 2.0], [1.0, 0.6, 0.2], 3.0)
    raylib_shader.Table(Spark) table = raylib_shader.table(sparks[:])    // after InitWindow
    defer raylib_shader.free_table(table)

    for !raylib.WindowShouldClose():
        bool back = raylib.IsKeyPressed(raylib.key.SPACE) || raylib.IsMouseButtonPressed(raylib.mouse_button.LEFT)
        for &s in sparks:
            if back: s^.velocity = -s^.velocity
            s^.centre += s^.velocity * raylib.GetFrameTime()
        raylib_shader.update(table, sparks[:])
        raylib.BeginDrawing()
        raylib.ClearBackground(raylib.Color(0, 0, 0, 255))
        raylib_shader.begin(glow)
        _ = raylib_shader.set(glow, Glow.strength, f32(1.5))
        _ = raylib_shader.set_table(glow, Glow.sparks, table)    // once, before the first quad
        for i in 0..<COUNT:
            raylib.DrawTexturePro(dot, raylib.Rectangle(f32(i), 0.0, 0.5, 1.0), raylib.Rectangle(0.0, 0.0, 1.0, 1.0), raylib.Vector2(0.0, 0.0), 0.0, raylib.Color(255, 255, 255, 255))
        raylib_shader.end()
        raylib.EndDrawing()
    return 0
```

- raylib draws its batch by itself every 8,192 quads and the table stays bound: one `begin`, any number.
- The shader places the corners. raylib culls back faces, so make `off` grow with the texture coordinates.
- A full-screen effect: `DrawRectangle(0, 0, w, h, white)` between `begin` and `end`; a `Corner` of `[3]f32 vertexPosition` alone, whose `.xy` is the window pixel.

## `raylib_shader`, all of it

`[]const char8 refusal(shader)`, `Handle load(shader)`, `free(h)`, `raw(h)` (the `raylib.Shader`), `begin(h)`, `end()`, `bool set(h, Name.x, value)`, `bool set_vec(h, Name.x, [1.0, 0.0])`, `bool set_uniforms(h, "x", value)`, `bool has(h, Name.x)`, `bool texture(h, Name.tex, raylib.Texture2D)`, `Table(T) table(items[:])`, `update(table, items[:])` (any length), `bool set_table(h, Name.items, table)`, `free_table(table)`, `i64 flushes()`.

A uniform may be an array (`[8][4]f32 rings`). `set` is silently false where the shader does not reach the name. A `Table` owns: free it once, pass it as `const`; for one in a global, see `dadogl-sokol`.

## In a shader

- A texture is `texture2 skin` plus `sampler(linear, repeat) smp` (or `clamp`): `#sample(skin, smp, uv)`. `texture0` is what raylib draws with.
- `#frag_coord`, `#vertex_index`, `#instance_index`, `discard`, `@flat`, `#min`, `#max`. From `core:math`: `clamp`, `lerp` (mix), `step`, `smoothstep`, `fract`, `mod`, `sine_f32`, `cosine_f32`, `root_f32` (sqrt), `raised_f32` (pow), `abs_f32`, all scalar. From `core:linalg`: `length`, `dot`, `cross`, `normalize`, `lerp(a, b, t)` on vectors. No `#clamp`, no `?:` (`a if p else b`). Conversions are written: `f32(k)`.
- `#sample` first, before any `if` or `return` that differs between pixels; choose after.
- One namespace: a program's global cannot take the name of a shader's uniform or texture (ERR0409, then a cascade).
- A table's `type`: after each `[3]f32` one `f32`, `i32` or `u32` (or use `[4]f32`), the whole a multiple of 16 bytes; else ERR1370.
- Another file's names: a library (no stage function) of your package is bare `lights`; another shader of your package is `Lit.wave`; another package is `lighting.lights`. Two `mvp` in one shader are refused.

Rendering wrong? `dadoc --collections=<from dado where> --experimental-shader=glsl330 -o out Glow.dadogl` writes the GLSL. Compute, WGSL, Metal: `docs/dadogl.md`.
