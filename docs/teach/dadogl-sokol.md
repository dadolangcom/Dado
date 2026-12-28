# DadoGL with sokol
Read this before you draw with `vendor:sokol` and a `.dadogl` shader.

Read `dadogl` too. GL only: on macOS and Windows add `-D BACKEND=gl`.

## A whole program: instanced dots from a table

No vertex buffer: the shader makes the corners, and `#instance_index` is the item.

```dado file=dots/shared.dado
package main

type Dot: ([2]f32 at, f32 size, f32 heat)
```

```dadogl file=dots/Dots.dadogl
package main

f32 glow
[]const Dot dots
texture2 skin
sampler(linear, repeat) smooth_

type V:
    @position [4]f32 pos
    [2]f32 off
    f32 heat

V vertex():
    [6][2]f32 corners = [[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]]
    [2]f32 off = corners[i32(#vertex_index)]
    Dot d = dots[i32(#instance_index)]
    return V((d.at + off * d.size) ++ [f32(0.0), 1.0], off, d.heat)

[4]f32 fragment(V v):
    if v.off.x * v.off.x + v.off.y * v.off.y > 1.0:
        discard
    return #sample(skin, smooth_, v.off) * [v.heat * glow, 0.3, 0.1, 1.0]
```

```dado file=dots/main.dado
@ownership(full)
package main

// sokol_app is imported above sokol_gfx.
import sapp "vendor:sokol/sokol_app"
import sg "vendor:sokol/sokol_gfx"
import sglue "vendor:sokol/sokol_glue"
import "vendor:sokol/sokol_log"
import "vendor:sokol/sokol_shader"

private const i64 COUNT = 2000

private sokol_shader.Handle fx
private sg.sg_pipeline pipeline
private sokol_shader.Table(Dot) table
private [COUNT]Dot spots
private sg.sg_bindings bind
private sg.sg_image picture

// A texture and its sampler.
private void texture():
    [4]u8 px = [255, 255, 255, 255]
    sg.sg_image_desc image
    image.width = 1
    image.height = 1
    image.usage.dynamic_update = true    // to change it; else give data here
    picture = sg.sg_make_image(&image)
    sg.sg_image_data data
    data.mip_levels[0].ptr = rawptr(&px)
    data.mip_levels[0].size = 4
    sg.sg_update_image(picture, &data)    // at most once a frame
    sg.sg_view_desc vd
    vd.texture.image = picture
    bind.views[sokol_shader.view_slot(fx, Dots.skin)] = sg.sg_make_view(&vd)
    sg.sg_sampler_desc smp = sokol_shader.sampler_desc(fx, "smooth_")
    bind.samplers[sokol_shader.sampler_slot(fx, "smooth_")] = sg.sg_make_sampler(&smp)

private void event(^const sapp.sapp_event e):
    if e.type_ == sapp.sapp_event_type.SAPP_EVENTTYPE_KEY_DOWN:
        sapp.sapp_request_quit()

private void init():
    sg.sg_desc d
    d.environment = sglue.sglue_environment()
    d.logger.func = sokol_log.slog_func
    sg.sg_setup(&d)
    fx = sokol_shader.load(#shader_load(Dots))
    sg.sg_pipeline_desc pd
    pd.shader = sokol_shader.raw(fx)
    pd.depth.compare = sg.sg_compare_func.SG_COMPAREFUNC_LESS_EQUAL
    pd.depth.write_enabled = true
    pipeline = sg.sg_make_pipeline(&pd)
    texture()
    for i in 0..<COUNT:
        spots[i] = Dot([f32(i % 50) / 25.0 - 1.0, f32(i / 50) / 20.0 - 1.0], 0.015, 1.0)
    #delete(table.until_free_table)    // empty here; the check cannot know that of a global
    table = sokol_shader.table(spots[:])

private void frame():
    sokol_shader.update(table, spots[:])
    sg.sg_pass pass
    pass.action.colors[0].load_action = sg.sg_load_action.SG_LOADACTION_CLEAR
    pass.action.colors[0].clear_value.a = 1.0
    pass.swapchain = sglue.sglue_swapchain()
    sg.sg_begin_pass(&pass)
    sg.sg_apply_pipeline(pipeline)
    _ = sokol_shader.set_table(fx, Dots.dots, table)
    sokol_shader.bind_tables(fx, &bind)
    sg.sg_apply_bindings(&bind)
    _ = sokol_shader.set(fx, Dots.glow, f32(1.0))
    sg.sg_draw(0, 6, i32(COUNT))
    sg.sg_end_pass()
    sg.sg_commit()

private void cleanup():
    sokol_shader.Table(Dot) old = table
    table.until_free_table = nil
    sokol_shader.free_table(old)
    sokol_shader.free(fx)
    sg.sg_shutdown()

i32 main():
    sapp.sapp_desc desc
    desc.init_cb = init
    desc.frame_cb = frame
    desc.event_cb = event
    desc.cleanup_cb = cleanup
    desc.width = 400
    desc.height = 400
    sapp.sapp_run(&desc)
    return 0
```

## What differs from raylib

- With vertex buffers, `sokol_shader.vertex_layout(&pd, h)` fills the layout; `sg_bindings.vertex_buffers` is in `@vertex`, `@instance` order.
- Order in a pass: `sg_apply_pipeline`, `set_table`, `bind_tables(h, &bind)`, `sg_apply_bindings`, `set`, `sg_draw(first, vertices, instances)`.
- A vertex buffer: `sg_buffer_desc d`, `d.data.ptr = p`, `d.data.size = #c.size_t(n)`, `bind.vertex_buffers[0] = sg.sg_make_buffer(&d)`. For 3D also `pd.cull_mode = sg.sg_cull_mode.SG_CULLMODE_BACK` and `pd.face_winding = sg.sg_face_winding.SG_FACEWINDING_CCW`.
- C members named like keywords end in `_` (`e.type_`). Mouse: `SAPP_EVENTTYPE_MOUSE_DOWN`, `e.mouse_x`, `e.mouse_y`.
- A 3D camera is a `[4,4]f32` uniform: `linalg.perspective(f32(0.75), aspect, f32(0.1), f32(100.0)) * linalg.look_at(eye, target, up)`; return `#clip_from_gl(view_proj * world)`.
- No sokol text or shape library: draw your own.
- A `Table` in a global or slot needs the lines around it shown above: the check cannot know a global is empty, and its messages name `until_free_table`, a field the library keeps for it.
- `dado test` of a package that imports sokol fails to link (`glGetError`): pass `-D BACKEND=dummy`, to `test` only.
- Time with `vendor:sokol/sokol_time`: `sapp_frame_duration` loses time on slow frames.

## `sokol_shader`, all of it

`[]const char8 refusal(shader)`, `Handle load(shader)` (after `sg_setup`), `free(h)`, `raw(h)` (the `sg_shader`), `vertex_layout(&pd, h)`, `bool set(h, Name.x, value)`, `bool set_vec(h, Name.x, [1.0, 0.0])`, `bool set_uniforms(h, "x", value)` (all after the pipeline is applied), `bool has(h, Name.x)`, `i32 view_slot(h, Name.tex)`, `i32 sampler_slot(h, "smp")`, `sg_sampler_desc sampler_desc(h, "smp")`, `Table(T) table(items[:])`, `update(table, items[:])`, `bool set_table(h, Name.items, table)`, `bind_tables(h, &bind)`, `free_table(table)`.
