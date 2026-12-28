//@ gpu/reserved 10
//@ ### What a build does with a shader
//@
//@ **A `.dadogl` file is DadoGL.** One with vertex and fragment functions, or a
//@ compute kernel, is one shader; one with no stage function is a library for
//@ others. A build without `--experimental-shader` reads none of them.
//@
//@ **`#shader_load(Lit)` compiles `Lit.dadogl`** in this package, or
//@ `#shader_load(pkg.Lit)` one in an imported package, and answers a `Shader`, the
//@ trait `core:shader` declares. It needs `--experimental-shader` on dado build,
//@ run, test or check; without it the call is refused, `ERR0001`, naming the
//@ flag. The flag alone builds essl300 for the web, glsl410 on macOS and
//@ glsl330 elsewhere; `--experimental-shader=glsl430,wgsl,msl` names profiles.
//@
//@ **A backend reads the `Shader`.** `vendor:raylib/raylib_shader` and
//@ `vendor:sokol/sokol_shader` run the GL text. For WGSL or Metal, take the text
//@ and the reflection and drive the API yourself.
//@
//@ **`--shader=` is not that flag.** It names formats from the closed set
//@ `wgsl,glsl,essl,hlsl,msl,spirv,dxil,metallib` and is still reserved: a name
//@ outside the set is refused, naming the set, and a build naming any is refused
//@ `ERR0001`, with `--experimental-shader` or without.
