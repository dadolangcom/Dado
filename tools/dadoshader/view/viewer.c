// The window of `dado shader --window`: sokol_app for the window and its GL context, plain GL for
// the drawing (the compiler's GLSL 4.10 is handed to the driver as it is, with its own uniforms).
// Everything else is decided by the tool's `--serve`, which this asks for each picture that differs.
//
// Built once. Linux: X11 (XWayland under Wayland). macOS: compiled as Objective-C with ARC.
#define SOKOL_IMPL
#define SOKOL_GLCORE
#define SOKOL_NO_ENTRY
#if !defined(__APPLE__)
#define _GNU_SOURCE
#define GL_GLEXT_PROTOTYPES
#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <X11/Xutil.h>
#include <GL/glcorearb.h>
// sokol_app maps its window itself; what must be on a window before it is mapped is set here.
static int view_map_window(Display *d, Window w);
#define XMapWindow(d, w) view_map_window(d, w)
#else
#import <Cocoa/Cocoa.h>
#include <OpenGL/gl3.h>
#endif
#include "sokol_app.h"

#include <signal.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <dirent.h>
#include <unistd.h>

enum { J_SIZE = 1, J_FLAGS = 2, J_DRAW = 3, J_DATA = 4, J_STREAM = 5, J_TEXTURE = 6, J_SAMPLER = 7,
       V_VERTEX = 20, V_FRAGMENT = 21, V_STREAM = 22, V_UNIFORM = 23, V_TEXTURE = 24, V_ANIMATED = 25, V_OUTPUTS = 29, V_TABLE = 30, J_OUTPUT = 11 };
#define SLOTS 64
#define UNITS 16

typedef struct { uint8_t *p; size_t n; } Blob;

static struct {
    // options
    double time, yaw, pitch, mouse_x, mouse_y;
    int width, height;
    bool top, paused, accessory, sized;
    const char *capture, *watch, *cache;
    // the server
    FILE *to, *from;
    pid_t child;
    // what is drawn
    GLuint program, vao;
    Blob data[SLOTS], stream[8];
    Blob stream_desc[8], uniform[SLOTS];
    GLuint buffer[8], texture[SLOTS];
    struct { int texture, sampler; char name[128]; bool used; GLenum made_as, bound_as; } unit[UNITS];
    Blob pixels[SLOTS];
    uint32_t sampler_bits[SLOTS];
    uint32_t flags, clear, vertices, instances;
    bool animated, loaded;
    // the fragment shader's outputs, and the one shown: -1 is the depth as grey
    struct { char name[64]; char scalar; int n; } out[8];
    int outs, shown, many_count, many_width, many_height;
    bool chosen;
    // buffers the shader reads as textures, by unit
    struct { bool used, stale; int data, stride; char name[128]; GLuint texture; } table[UNITS];
    GLuint many, target[8], target_depth, show[4];
    // state
    bool dirty, reload, dragging, failed;
    long long stamp;
    double since_check;
    int frames;
    int x, y;                // where to open
    bool placed;
} V;

static void keep(Blob *b, const uint8_t *p, size_t n) {
    free(b->p);
    b->p = malloc(n + 1);
    memcpy(b->p, p, n);
    b->p[n] = 0;
    b->n = n;
}

static uint32_t le(const uint8_t *p) { return p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24; }

// --- the server -------------------------------------------------------------------------------

static void start_server(char **argv) {
    int in[2], out[2];
    if (pipe(in) || pipe(out)) { perror("pipe"); exit(1); }
    V.child = fork();
    if (V.child == 0) {
        dup2(in[0], 0);
        dup2(out[1], 1);
        close(in[0]); close(in[1]); close(out[0]); close(out[1]);
        execvp(argv[0], argv);
        perror(argv[0]);
        _exit(127);
    }
    close(in[0]);
    close(out[1]);
    V.to = fdopen(in[1], "w");
    V.from = fdopen(out[0], "r");
}

// --- GL ---------------------------------------------------------------------------------------

static GLuint compile(GLenum kind, const uint8_t *text) {
    GLuint s = glCreateShader(kind);
    const char *t = (const char *)text;
    glShaderSource(s, 1, &t, NULL);
    glCompileShader(s);
    GLint ok = 0;
    glGetShaderiv(s, GL_COMPILE_STATUS, &ok);
    if (!ok) {
        char log[4096];
        glGetShaderInfoLog(s, sizeof log, NULL, log);
        fprintf(stderr, "dado shader: the driver refused the %s shader:\n%s\n", kind == GL_VERTEX_SHADER ? "vertex" : "fragment", log);
        glDeleteShader(s);
        return 0;
    }
    return s;
}

// Kinds of a texture: floats, `i32`, `u32`, an array of float layers.
static void upload_texture(int u) {
    int t = V.unit[u].texture;
    Blob *px = &V.pixels[t];
    if (!px->p || px->n < 16) return;
    uint32_t w = le(px->p), h = le(px->p + 4), layers = le(px->p + 8), kind = le(px->p + 12);
    size_t size = (size_t)w * h * layers * 4;
    if (px->n < 16 + size) return;
    bool whole = kind == 1 || kind == 2;
    uint32_t bits = !whole && V.unit[u].sampler >= 0 ? V.sampler_bits[V.unit[u].sampler] : 0;
    GLenum to = kind == 3 ? GL_TEXTURE_2D_ARRAY : GL_TEXTURE_2D;
    if (!V.texture[u] || V.unit[u].made_as != to) glGenTextures(1, &V.texture[u]), V.unit[u].made_as = to;
    V.unit[u].bound_as = to;
    glActiveTexture(GL_TEXTURE0 + u);
    glBindTexture(to, V.texture[u]);
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    if (kind == 3) glTexImage3D(to, 0, GL_RGBA8, w, h, layers, 0, GL_RGBA, GL_UNSIGNED_BYTE, px->p + 16);
    else if (whole) {
        // The bytes as they are, 0..255, whichever sign the shader reads them with.
        uint32_t *wide = malloc(size * 4);
        for (size_t i = 0; i < size; i++) wide[i] = px->p[16 + i];
        glTexImage2D(to, 0, kind == 1 ? GL_RGBA32I : GL_RGBA32UI, w, h, 0, GL_RGBA_INTEGER, kind == 1 ? GL_INT : GL_UNSIGNED_INT, wide);
        free(wide);
    } else glTexImage2D(to, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, px->p + 16);
    GLint mag = bits & 1 ? GL_LINEAR : GL_NEAREST, min = mag, wrap = bits & 2 ? GL_REPEAT : GL_CLAMP_TO_EDGE;
    if ((V.flags & 2) && !whole) {
        glGenerateMipmap(to);
        min = bits & 1 ? GL_LINEAR_MIPMAP_NEAREST : GL_NEAREST_MIPMAP_NEAREST;
    } else glTexParameteri(to, GL_TEXTURE_MAX_LEVEL, 0);
    glTexParameteri(to, GL_TEXTURE_MIN_FILTER, min);
    glTexParameteri(to, GL_TEXTURE_MAG_FILTER, mag);
    glTexParameteri(to, GL_TEXTURE_WRAP_S, wrap);
    glTexParameteri(to, GL_TEXTURE_WRAP_T, wrap);
}

// One answer's records. A new program is linked first; when the driver refuses it, nothing changes.
static bool apply(const uint8_t *p, size_t n, bool fresh) {
    GLuint program = 0;
    if (fresh) {
        const uint8_t *vs = NULL, *fs = NULL;
        Blob vtext = {0}, ftext = {0}, names[8] = {{0}};
        for (size_t at = 0; at + 12 <= n;) {
            uint32_t tag = le(p + at), index = le(p + at + 4), len = le(p + at + 8);
            at += 12;
            if (len > n - at) return false;
            if (tag == V_VERTEX) keep(&vtext, p + at, len), vs = vtext.p;
            if (tag == V_FRAGMENT) keep(&ftext, p + at, len), fs = ftext.p;
            if (tag == V_STREAM && index < 8) keep(&names[index], p + at, len);
            at += len;
        }
        if (!vs || !fs) return false;
        GLuint v = compile(GL_VERTEX_SHADER, vs), f = v ? compile(GL_FRAGMENT_SHADER, fs) : 0;
        free(vtext.p);
        free(ftext.p);
        if (v && f) {
            program = glCreateProgram();
            glAttachShader(program, v);
            glAttachShader(program, f);
            for (int s = 0; s < 8; s++) {
                if (!names[s].p) continue;
                for (char *l = strchr((char *)names[s].p, '\n'); l && l[1]; l = strchr(l + 1, '\n')) {
                    int loc, cols, off; char type[8], name[128];
                    if (sscanf(l + 1, "%d %7s %d %d %127s", &loc, type, &cols, &off, name) == 5) glBindAttribLocation(program, loc, name);
                }
            }
            glLinkProgram(program);
            GLint ok = 0;
            glGetProgramiv(program, GL_LINK_STATUS, &ok);
            if (!ok) {
                char log[4096];
                glGetProgramInfoLog(program, sizeof log, NULL, log);
                fprintf(stderr, "dado shader: the driver could not link the shader:\n%s\n", log);
                glDeleteProgram(program);
                program = 0;
            }
        }
        if (v) glDeleteShader(v);
        if (f) glDeleteShader(f);
        for (int s = 0; s < 8; s++) free(names[s].p);
        if (!program) return false;
        if (V.program) glDeleteProgram(V.program);
        V.program = program;
        V.animated = false;
        for (int i = 0; i < 8; i++) { free(V.stream_desc[i].p); free(V.stream[i].p); V.stream_desc[i] = V.stream[i] = (Blob){0}; }
        for (int i = 0; i < SLOTS; i++) { free(V.uniform[i].p); free(V.data[i].p); free(V.pixels[i].p); V.uniform[i] = V.data[i] = V.pixels[i] = (Blob){0}; V.sampler_bits[i] = 0; }
        for (int u = 0; u < UNITS; u++) V.unit[u].used = V.table[u].used = false;
        V.loaded = true;
    }
    bool textures = false;
    for (size_t at = 0; at + 12 <= n;) {
        uint32_t tag = le(p + at), index = le(p + at + 4), len = le(p + at + 8);
        at += 12;
        if (len > n - at) return false;
        const uint8_t *b = p + at;
        at += len;
        if (tag == J_FLAGS && len >= 8) V.flags = le(b), V.clear = le(b + 4);
        else if (tag == J_DRAW && len >= 8) V.vertices = le(b), V.instances = le(b + 4);
        else if (tag == J_DATA && index < SLOTS) {
            bool changed = V.data[index].n != len || !V.data[index].p || memcmp(V.data[index].p, b, len);
            keep(&V.data[index], b, len);
            for (int u = 0; u < UNITS; u++) if (V.table[u].used && V.table[u].data == (int)index && changed) V.table[u].stale = true;
        }
        else if (tag == V_TABLE && index < SLOTS) {
            char text[200];
            snprintf(text, sizeof text, "%.*s", (int)len, (const char *)b);
            int u, stride;
            char name[128];
            if (sscanf(text, "%d %127s %d", &u, name, &stride) == 3 && u >= 0 && u < UNITS && stride > 0) {
                V.table[u].data = index;
                V.table[u].stride = stride;
                snprintf(V.table[u].name, 128, "%s", name);
                V.table[u].used = V.table[u].stale = true;
            }
        }
        else if (tag == J_STREAM && index < 8) {
            if (V.stream[index].n == len && V.stream[index].p && !memcmp(V.stream[index].p, b, len)) continue;
            keep(&V.stream[index], b, len);
            if (!V.buffer[index]) glGenBuffers(1, &V.buffer[index]);
            glBindBuffer(GL_ARRAY_BUFFER, V.buffer[index]);
            glBufferData(GL_ARRAY_BUFFER, len, b, GL_DYNAMIC_DRAW);
        }
        else if (tag == J_TEXTURE && index < SLOTS) keep(&V.pixels[index], b, len), textures = true;
        else if (tag == J_SAMPLER && index < SLOTS && len >= 4) V.sampler_bits[index] = le(b);
        else if (tag == V_STREAM && index < 8) keep(&V.stream_desc[index], b, len);
        else if (tag == V_UNIFORM && index < SLOTS) keep(&V.uniform[index], b, len);
        else if (tag == V_TEXTURE && index < UNITS) {
            // The record is not terminated: the next record's tag would end up in the name.
            char text[200];
            snprintf(text, sizeof text, "%.*s", (int)len, (const char *)b);
            V.unit[index].used = sscanf(text, "%d %d %127s", &V.unit[index].texture, &V.unit[index].sampler, V.unit[index].name) == 3
                && V.unit[index].texture >= 0 && V.unit[index].texture < SLOTS && V.unit[index].sampler < SLOTS;
        }
        else if (tag == V_ANIMATED) V.animated = true;
        else if (tag == J_OUTPUT && len >= 4 && !V.chosen) V.shown = le(b) == 255 ? -1 : (int)le(b), V.chosen = true;
        else if (tag == V_OUTPUTS) {
            char *text = strndup((const char *)b, len);
            V.outs = 0;
            V.many_count = -1;
            for (char *l = text; l && *l; l = strchr(l, '\n'), l = l ? l + 1 : NULL) {
                char name[64], scalar[8];
                int count;
                if (V.outs < 8 && sscanf(l, "%63s %7s %d", name, scalar, &count) == 3) {
                    snprintf(V.out[V.outs].name, 64, "%s", name);
                    V.out[V.outs].scalar = scalar[0];
                    V.out[V.outs++].n = count;
                }
            }
            free(text);
            if (V.shown >= V.outs) V.shown = 0;
        }
    }
    if (textures) for (int u = 0; u < UNITS; u++) if (V.unit[u].used) upload_texture(u);
    return true;
}

static int components(const char *type) {
    size_t n = strlen(type);
    return n && type[n - 1] >= '2' && type[n - 1] <= '4' ? type[n - 1] - '0' : 1;
}

// Texel 0 is the element count, the bytes follow as the host lays them; 1024 texels wide.
static void upload_table(int u) {
    Blob *d = &V.data[V.table[u].data];
    size_t rows = ((d->n + 15) / 16 + 1 + 1023) / 1024;
    uint32_t *into = calloc(rows * 1024, 16);
    into[0] = (uint32_t)(d->n / V.table[u].stride);
    if (d->n) memcpy(into + 4, d->p, d->n);
    if (!V.table[u].texture) glGenTextures(1, &V.table[u].texture);
    glActiveTexture(GL_TEXTURE0 + u);
    glBindTexture(GL_TEXTURE_2D, V.table[u].texture);
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32UI, 1024, (GLsizei)rows, 0, GL_RGBA_INTEGER, GL_UNSIGNED_INT, into);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
    free(into);
    V.table[u].stale = false;
}

static void set_uniforms(int i) {
    if (!V.uniform[i].p) return;
    char *l = (char *)V.uniform[i].p;
    while (*l) {
        char name[128], type[16];
        int count, off;
        if (sscanf(l, "%127s %15s %d %d", name, type, &count, &off) == 4 && count > 0 && off >= 0) {
            GLint at = glGetUniformLocation(V.program, name);
            if (at >= 0) {
                bool mat = !strncmp(type, "mat", 3);
                int cols = mat ? type[3] - '0' : 1;
                int rows = mat ? (strlen(type) > 4 ? type[5] - '0' : cols) : components(type);
                size_t step = mat ? 16u * cols : count > 1 ? 16u : 4u * rows;
                size_t need = step * count;
                uint8_t *tight = calloc(count * cols * rows, 4);
                uint8_t *full = calloc(need, 1);
                if ((size_t)off < V.data[i].n) memcpy(full, V.data[i].p + off, V.data[i].n - off < need ? V.data[i].n - off : need);
                for (int k = 0; k < count; k++)
                    for (int c = 0; c < cols; c++) memcpy(tight + (k * cols + c) * rows * 4, full + k * step + c * 16, rows * 4);
                const GLfloat *f = (const GLfloat *)tight;
                const GLint *s = (const GLint *)tight;
                const GLuint *u = (const GLuint *)tight;
                if (mat) {
                    if (cols == 4 && rows == 4) glUniformMatrix4fv(at, count, GL_FALSE, f);
                    else if (cols == 3 && rows == 3) glUniformMatrix3fv(at, count, GL_FALSE, f);
                    else if (cols == 2 && rows == 2) glUniformMatrix2fv(at, count, GL_FALSE, f);
                    else if (cols == 3 && rows == 4) glUniformMatrix3x4fv(at, count, GL_FALSE, f);
                    else if (cols == 4 && rows == 3) glUniformMatrix4x3fv(at, count, GL_FALSE, f);
                    else if (cols == 2 && rows == 4) glUniformMatrix2x4fv(at, count, GL_FALSE, f);
                    else if (cols == 4 && rows == 2) glUniformMatrix4x2fv(at, count, GL_FALSE, f);
                    else if (cols == 2 && rows == 3) glUniformMatrix2x3fv(at, count, GL_FALSE, f);
                    else glUniformMatrix3x2fv(at, count, GL_FALSE, f);
                } else if (type[0] == 'f' || type[0] == 'v') {
                    if (rows == 1) glUniform1fv(at, count, f); else if (rows == 2) glUniform2fv(at, count, f);
                    else if (rows == 3) glUniform3fv(at, count, f); else glUniform4fv(at, count, f);
                } else if (type[0] == 'u') {
                    if (rows == 1) glUniform1uiv(at, count, u); else if (rows == 2) glUniform2uiv(at, count, u);
                    else if (rows == 3) glUniform3uiv(at, count, u); else glUniform4uiv(at, count, u);
                } else {
                    if (rows == 1) glUniform1iv(at, count, s); else if (rows == 2) glUniform2iv(at, count, s);
                    else if (rows == 3) glUniform3iv(at, count, s); else glUniform4iv(at, count, s);
                }
                free(tight);
                free(full);
            }
        }
        l = strchr(l, '\n');
        if (!l) break;
        l++;
    }
}

static void draw_scene(void);
static bool apart(void);
static void draw_apart(void);

static void draw(void) {
    glViewport(0, 0, sapp_width(), sapp_height());
    glDisable(GL_DITHER);
    glDisable(GL_CULL_FACE);
    glDisable(GL_BLEND);
    if (V.loaded && apart()) { draw_apart(); return; }
    glBindFramebuffer(GL_FRAMEBUFFER, 0);
    glClearColor((V.clear & 255) / 255.0f, (V.clear >> 8 & 255) / 255.0f, (V.clear >> 16 & 255) / 255.0f, (V.clear >> 24) / 255.0f);
    if (!V.loaded) glClearColor(0.12f, 0.05f, 0.05f, 1.0f);
    glDepthMask(GL_TRUE);
    glClearDepth(1.0);
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    if (V.loaded) draw_scene();
}

static void draw_scene(void) {
    if (V.flags & 1) { glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LESS); }
    // Nothing is tested, and the depth is asked for: every fragment writes it.
    else if (V.shown < 0) { glEnable(GL_DEPTH_TEST); glDepthFunc(GL_ALWAYS); }
    else glDisable(GL_DEPTH_TEST);
    glUseProgram(V.program);
    for (int i = 0; i < SLOTS; i++) set_uniforms(i);
    for (int u = 0; u < UNITS; u++) {
        if (!V.unit[u].used) continue;
        glActiveTexture(GL_TEXTURE0 + u);
        glBindTexture(V.unit[u].bound_as, V.texture[u]);
        glUniform1i(glGetUniformLocation(V.program, V.unit[u].name), u);
    }
    for (int u = 0; u < UNITS; u++) {
        if (!V.table[u].used) continue;
        if (V.table[u].stale) upload_table(u);
        glActiveTexture(GL_TEXTURE0 + u);
        glBindTexture(GL_TEXTURE_2D, V.table[u].texture);
        glUniform1i(glGetUniformLocation(V.program, V.table[u].name), u);
    }
    glBindVertexArray(V.vao);
    for (GLuint a = 0; a < 16; a++) glDisableVertexAttribArray(a);
    for (int s = 0; s < 8; s++) {
        if (!V.stream_desc[s].p || !V.buffer[s]) continue;
        char step[16];
        int stride;
        if (sscanf((char *)V.stream_desc[s].p, "%15s %d", step, &stride) != 2) continue;
        glBindBuffer(GL_ARRAY_BUFFER, V.buffer[s]);
        for (char *l = strchr((char *)V.stream_desc[s].p, '\n'); l && l[1]; l = strchr(l + 1, '\n')) {
            int loc, cols, off; char type[8], name[128];
            if (sscanf(l + 1, "%d %7s %d %d %127s", &loc, type, &cols, &off, name) != 5 || loc < 0 || loc > 15) continue;
            glEnableVertexAttribArray(loc);
            if (type[0] == 'f') glVertexAttribPointer(loc, cols, GL_FLOAT, GL_FALSE, stride, (const void *)(intptr_t)off);
            else glVertexAttribIPointer(loc, cols, type[0] == 'i' ? GL_INT : GL_UNSIGNED_INT, stride, (const void *)(intptr_t)off);
            glVertexAttribDivisor(loc, step[0] == 'i' ? 1 : 0);
        }
    }
    glDrawArraysInstanced(GL_TRIANGLES, 0, V.vertices, V.instances);
}

// --- several outputs --------------------------------------------------------------------------

// Whether the outputs are drawn into textures of their own and one of them then shown.
static bool apart(void) {
    return V.shown < 0 || V.outs > 1 || (V.outs == 1 && (V.out[0].scalar != 'f' || V.out[0].n != 4));
}

static void target(GLuint t, GLint internal, int w, int h, GLenum format, GLenum kind) {
    glBindTexture(GL_TEXTURE_2D, t);
    glTexImage2D(GL_TEXTURE_2D, 0, internal, w, h, 0, format, kind, NULL);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
}

static GLuint shader_of(GLenum kind, const char *text) {
    GLuint s = glCreateShader(kind);
    glShaderSource(s, 1, &text, NULL);
    glCompileShader(s);
    return s;
}

// Kind 0 floats, 1 `i32`, 2 `u32`, 3 the depth.
static GLuint shower(int kind) {
    static const char *sampler[] = { "sampler2D", "isampler2D", "usampler2D", "sampler2D" };
    static const char *vector[] = { "vec4", "ivec4", "uvec4", "vec4" };
    static const char *value[] = { "v.rgb", "vec3(clamp(v.rgb, 0, 255)) / 255.0", "vec3(min(v.rgb, uvec3(255u))) / 255.0", "v.rrr" };
    if (V.show[kind]) return V.show[kind];
    char f[1024];
    snprintf(f, sizeof f, "#version 410 core\nuniform %s t;\nuniform int n;\nout vec4 o;\nvoid main() {\n    %s v = texelFetch(t, ivec2(gl_FragCoord.xy), 0);\n    vec3 c = %s;\n    if (n == 1) c = c.rrr;\n    else if (n == 2) c.b = 0.0;\n    o = vec4(c, 1.0);\n}\n", sampler[kind], vector[kind], value[kind]);
    GLuint v = shader_of(GL_VERTEX_SHADER, "#version 410 core\nvoid main() { gl_Position = vec4(gl_VertexID == 1 ? 3.0 : -1.0, gl_VertexID == 2 ? 3.0 : -1.0, 0.0, 1.0); }\n");
    GLuint s = shader_of(GL_FRAGMENT_SHADER, f);
    GLuint p = glCreateProgram();
    glAttachShader(p, v);
    glAttachShader(p, s);
    glLinkProgram(p);
    glDeleteShader(v);
    glDeleteShader(s);
    return V.show[kind] = p;
}

static void draw_apart(void) {
    int w = sapp_width(), h = sapp_height(), count = V.outs < 8 ? V.outs : 8;
    if (!V.many) {
        glGenFramebuffers(1, &V.many);
        glGenTextures(8, V.target);
        glGenTextures(1, &V.target_depth);
        V.many_count = -1;
    }
    glActiveTexture(GL_TEXTURE0 + 15);
    glBindFramebuffer(GL_FRAMEBUFFER, V.many);
    if (w != V.many_width || h != V.many_height || count != V.many_count) {
        GLenum list[8];
        for (int i = 0; i < 8; i++) {
            list[i] = GL_COLOR_ATTACHMENT0 + i;
            if (i >= count) { glFramebufferTexture2D(GL_FRAMEBUFFER, list[i], GL_TEXTURE_2D, 0, 0); continue; }
            if (V.out[i].scalar == 'i') target(V.target[i], GL_RGBA32I, w, h, GL_RGBA_INTEGER, GL_INT);
            else if (V.out[i].scalar == 'u') target(V.target[i], GL_RGBA32UI, w, h, GL_RGBA_INTEGER, GL_UNSIGNED_INT);
            else target(V.target[i], GL_RGBA8, w, h, GL_RGBA, GL_UNSIGNED_BYTE);
            glFramebufferTexture2D(GL_FRAMEBUFFER, list[i], GL_TEXTURE_2D, V.target[i], 0);
        }
        target(V.target_depth, GL_DEPTH_COMPONENT24, w, h, GL_DEPTH_COMPONENT, GL_UNSIGNED_INT);
        glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, V.target_depth, 0);
        glDrawBuffers(count, list);
        V.many_width = w, V.many_height = h, V.many_count = count;
    }
    glViewport(0, 0, w, h);
    GLfloat first[4] = { (V.clear & 255) / 255.0f, (V.clear >> 8 & 255) / 255.0f, (V.clear >> 16 & 255) / 255.0f, (V.clear >> 24) / 255.0f };
    GLfloat none[4] = {0}, far_ = 1.0f;
    GLint none_i[4] = {0};
    GLuint none_u[4] = {0};
    glDepthMask(GL_TRUE);
    for (int i = 0; i < count; i++) {
        if (V.out[i].scalar == 'i') glClearBufferiv(GL_COLOR, i, none_i);
        else if (V.out[i].scalar == 'u') glClearBufferuiv(GL_COLOR, i, none_u);
        else glClearBufferfv(GL_COLOR, i, i ? none : first);
    }
    glClearBufferfv(GL_DEPTH, 0, &far_);
    draw_scene();
    int at = V.shown < count ? V.shown : count - 1;
    int kind = 3, lanes = 1;
    if (at >= 0) kind = V.out[at].scalar == 'i' ? 1 : V.out[at].scalar == 'u' ? 2 : 0, lanes = V.out[at].n;
    GLuint p = shower(kind);
    glBindFramebuffer(GL_FRAMEBUFFER, 0);
    glViewport(0, 0, w, h);
    glDisable(GL_DEPTH_TEST);
    glUseProgram(p);
    glActiveTexture(GL_TEXTURE0 + 15);
    glBindTexture(GL_TEXTURE_2D, at >= 0 ? V.target[at] : V.target_depth);
    glUniform1i(glGetUniformLocation(p, "t"), 15);
    glUniform1i(glGetUniformLocation(p, "n"), lanes);
    glBindVertexArray(V.vao);
    for (GLuint a = 0; a < 16; a++) glDisableVertexAttribArray(a);
    glDrawArrays(GL_TRIANGLES, 0, 3);
}

// --- asking -----------------------------------------------------------------------------------

static void title(const char *state) {
    char t[512];
    const char *name = strrchr(V.watch, '/');
    snprintf(t, sizeof t, "%s%s%s", name ? name + 1 : V.watch, state[0] ? " - " : "", state);
    sapp_set_window_title(t);
}

static void ask(bool reload) {
    fprintf(V.to, "frame %.6f %.6f %.6f %.6f %.6f %d %d %d\n", V.time, V.yaw, V.pitch, V.mouse_x, V.mouse_y, sapp_width(), sapp_height(), reload ? 1 : 0);
    fflush(V.to);
    char line[64];
    if (!fgets(line, sizeof line, V.from)) {
        fprintf(stderr, "dado shader: the tool behind the window stopped\n");
        sapp_quit();
        return;
    }
    bool ok = false;
    if (!strncmp(line, "OK ", 3)) {
        size_t n = strtoul(line + 3, NULL, 10);
        uint8_t *p = malloc(n + 1);
        if (p && fread(p, 1, n, V.from) == n) ok = apply(p, n, reload);
        free(p);
    }
    if (reload) {
        V.failed = !ok;
        title(ok ? "" : V.loaded ? "error, showing the last good picture (see the terminal)" : "error (see the terminal)");
        if (ok && V.frames > 0) fprintf(stderr, "dado shader: reloaded\n");
    }
}

// The newest write among the shader and its neighbours, with their sizes: what a save changes.
static long long stamp(void) {
    char dir[4096];
    snprintf(dir, sizeof dir, "%s", V.watch);
    char *slash = strrchr(dir, '/');
    if (slash) *slash = 0; else strcpy(dir, ".");
    DIR *d = opendir(dir);
    if (!d) return 0;
    long long sum = 0;
    for (struct dirent *e; (e = readdir(d));) {
        size_t n = strlen(e->d_name);
        if (n < 7 || strcmp(e->d_name + n - 7, ".dadogl") || e->d_name[0] == '.') continue;
        char path[4600];
        snprintf(path, sizeof path, "%s/%s", dir, e->d_name);
        struct stat st;
        if (stat(path, &st)) continue;
#if defined(__APPLE__)
        long long ns = st.st_mtimespec.tv_sec * 1000000000LL + st.st_mtimespec.tv_nsec;
#else
        long long ns = st.st_mtim.tv_sec * 1000000000LL + st.st_mtim.tv_nsec;
#endif
        sum = sum * 31 + ns + st.st_size;
    }
    closedir(d);
    return sum;
}

// --- the window: what each system calls "above the others" ------------------------------------

static void saved_path(char *out, size_t n) { snprintf(out, n, "%s/window", V.cache); }

static void restore_place(void) {
    char path[4096];
    saved_path(path, sizeof path);
    FILE *f = fopen(path, "r");
    if (!f) return;
    int x, y, w, h;
    if (fscanf(f, "%d %d %d %d", &x, &y, &w, &h) == 4 && w >= 64 && h >= 64 && w <= 8192 && h <= 8192) {
        V.x = x;
        V.y = y;
        V.placed = true;
        if (!V.sized) V.width = w, V.height = h;
    }
    fclose(f);
}

static void save_place(int x, int y, int w, int h) {
    if (V.capture) return;
    char path[4096];
    saved_path(path, sizeof path);
    FILE *f = fopen(path, "w");
    if (!f) return;
    fprintf(f, "%d %d %d %d\n", x, y, w, h);
    fclose(f);
}

#if !defined(__APPLE__)

static Window had_focus;
static int focus_tries;

static void net_message(Display *d, Window w, const char *kind, long a, long b, long c) {
    XEvent e = {0};
    e.xclient.type = ClientMessage;
    e.xclient.window = w;
    e.xclient.message_type = XInternAtom(d, kind, False);
    e.xclient.format = 32;
    e.xclient.data.l[0] = a;
    e.xclient.data.l[1] = b;
    e.xclient.data.l[2] = c;
    XSendEvent(d, DefaultRootWindow(d), False, SubstructureRedirectMask | SubstructureNotifyMask, &e);
}

static void above(Display *d, Window w, bool on) {
    net_message(d, w, "_NET_WM_STATE", on ? 1 : 0, (long)XInternAtom(d, "_NET_WM_STATE_ABOVE", False), 0);
    if (on) XRaiseWindow(d, w);
    XFlush(d);
}

static int view_map_window(Display *d, Window w) {
#undef XMapWindow
    if (V.top) {
        Atom a = XInternAtom(d, "_NET_WM_STATE_ABOVE", False);
        XChangeProperty(d, w, XInternAtom(d, "_NET_WM_STATE", False), XA_ATOM, 32, PropModeReplace, (unsigned char *)&a, 1);
    }
    long none = 0;     // a user time of zero asks the window manager not to give this window the keyboard
    XChangeProperty(d, w, XInternAtom(d, "_NET_WM_USER_TIME", False), XA_CARDINAL, 32, PropModeReplace, (unsigned char *)&none, 1);
    XSizeHints h = {0};
    h.flags = USPosition | PPosition | PWinGravity;
    h.win_gravity = StaticGravity;   // the position is the picture's, not the frame's
    h.x = V.x;
    h.y = V.y;
    XSetWMNormalHints(d, w, &h);
    XMoveWindow(d, w, V.x, V.y);
    int r = XMapWindow(d, w);
    XMoveWindow(d, w, V.x, V.y);
    return r;
}

static bool display_and_place(void) {
    Display *d = XOpenDisplay(NULL);
    if (!d) return false;
    int revert;
    XGetInputFocus(d, &had_focus, &revert);
    if (!V.placed) {
        V.x = DisplayWidth(d, DefaultScreen(d)) - V.width - 24;
        V.y = DisplayHeight(d, DefaultScreen(d)) - V.height - 64;
    }
    if (V.x > DisplayWidth(d, DefaultScreen(d)) - 64) V.x = DisplayWidth(d, DefaultScreen(d)) - V.width;
    if (V.y > DisplayHeight(d, DefaultScreen(d)) - 64) V.y = DisplayHeight(d, DefaultScreen(d)) - V.height;
    if (V.x < 0) V.x = 0;
    if (V.y < 0) V.y = 0;
    XCloseDisplay(d);
    return true;
}

static void window_ready(void) {
    Display *d = (Display *)sapp_x11_get_display();
    Window w = (Window)(uintptr_t)sapp_x11_get_window();
    above(d, w, V.top);
    if (getenv("WAYLAND_DISPLAY") && V.top)
        fprintf(stderr, "dado shader: Wayland has no request to stay above other windows, so the editor may cover this one\n");
}

// A window manager that gave the new window the keyboard anyway is asked to give it back, once,
// in the first moments. It is never taken back after that: the person may have clicked.
static void window_tick(void) {
    if (V.frames > 30 || focus_tries || had_focus == None || had_focus == PointerRoot) return;
    Display *d = (Display *)sapp_x11_get_display();
    Window w = (Window)(uintptr_t)sapp_x11_get_window(), now;
    int revert;
    XGetInputFocus(d, &now, &revert);
    if (now != w) return;
    XWindowAttributes a;
    if (XGetWindowAttributes(d, had_focus, &a) && a.map_state == IsViewable) {
        XSetInputFocus(d, had_focus, RevertToParent, CurrentTime);
        net_message(d, had_focus, "_NET_ACTIVE_WINDOW", 2, CurrentTime, (long)w);
    }
    focus_tries = 1;
}

static void window_keep_above(bool on) {
    above((Display *)sapp_x11_get_display(), (Window)(uintptr_t)sapp_x11_get_window(), on);
}

static void window_closing(void) {
    Display *d = (Display *)sapp_x11_get_display();
    Window w = (Window)(uintptr_t)sapp_x11_get_window(), child;
    int x, y;
    XTranslateCoordinates(d, w, DefaultRootWindow(d), 0, 0, &x, &y, &child);
    save_place(x, y, sapp_width(), sapp_height());
}

static int quiet_x_errors(Display *d, XErrorEvent *e) { (void)d; (void)e; return 0; }

#else

static NSRunningApplication *had_focus;

static bool display_and_place(void) {
    CFDictionaryRef session = CGSessionCopyCurrentDictionary();
    if (!session) return false;
    CFRelease(session);
    had_focus = [[NSWorkspace sharedWorkspace] frontmostApplication];
    return true;
}

static NSWindow *the_window(void) { return (__bridge NSWindow *)sapp_macos_get_window(); }

static void window_keep_above(bool on) {
    [the_window() setLevel:on ? NSFloatingWindowLevel : NSNormalWindowLevel];
}

static void give_focus_back(void) {
    if (!had_focus || had_focus.terminated || [had_focus isEqual:[NSRunningApplication currentApplication]]) return;
#if __MAC_OS_X_VERSION_MAX_ALLOWED >= 140000
    if (@available(macOS 14.0, *)) {
        [NSApp yieldActivationToApplication:had_focus];
        [had_focus activateWithOptions:0];
        return;
    }
#endif
    [had_focus activateWithOptions:NSApplicationActivateIgnoringOtherApps];
}

static void window_ready(void) {
    NSWindow *w = the_window();
    if (V.accessory) [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];
    // Over an editor that has a full-screen Space of its own.
    w.collectionBehavior = NSWindowCollectionBehaviorCanJoinAllSpaces | NSWindowCollectionBehaviorFullScreenAuxiliary;
    w.hidesOnDeactivate = NO;
    window_keep_above(V.top);
    NSScreen *screen = [NSScreen mainScreen];
    NSRect area = screen.visibleFrame, frame = w.frame;
    NSPoint at = NSMakePoint(NSMaxX(area) - frame.size.width - 16, NSMinY(area) + 16);
    if (V.placed) {
        NSRect saved = NSMakeRect(V.x, V.y, frame.size.width, frame.size.height);
        for (NSScreen *s in [NSScreen screens])
            if (NSContainsRect(s.visibleFrame, saved)) at = saved.origin;
    }
    [w setFrameOrigin:at];
    [w orderFrontRegardless];
    give_focus_back();
}

// sokol activates the application as it opens; the second look catches what came after the first.
static void window_tick(void) {
    if (V.frames == 3 && [NSApp isActive]) give_focus_back();
}

static void window_closing(void) {
    NSRect f = the_window().frame;
    save_place((int)f.origin.x, (int)f.origin.y, sapp_width(), sapp_height());
}

#endif

// --- sokol ------------------------------------------------------------------------------------

static void init(void) {
    glGenVertexArrays(1, &V.vao);
    window_ready();
    V.stamp = stamp();
    ask(true);
}

static void write_capture(void) {
    int w = sapp_width(), h = sapp_height();
    uint8_t *px = malloc((size_t)w * h * 4);
    glPixelStorei(GL_PACK_ALIGNMENT, 1);
    glReadPixels(0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE, px);
    FILE *f = fopen(V.capture, "wb");
    if (f) {
        for (int y = h - 1; y >= 0; y--) fwrite(px + (size_t)y * w * 4, 4, w, f);
        fclose(f);
    }
    free(px);
    fprintf(stderr, "dado shader: captured %dx%d\n", w, h);
}

static void frame(void) {
    V.frames++;
    window_tick();
    double dt = sapp_frame_duration();
    if (dt > 0.1) dt = 0.1;
    V.since_check += dt;
    if (V.since_check > 0.2 || V.reload) {
        V.since_check = 0;
        long long now = stamp();
        if (now != V.stamp || V.reload) {
            V.stamp = now;
            V.reload = false;
            ask(true);
            V.dirty = false;
        }
    }
    bool moving = V.loaded && V.animated && !V.paused;
    if (moving) V.time += dt;
    if (V.loaded && (moving || V.dirty)) {
        ask(false);
        V.dirty = false;
    }
    draw();
    if (V.capture && V.frames == 5) {
        write_capture();
        sapp_request_quit();
    }
}

static void event(const sapp_event *e) {
    switch (e->type) {
    case SAPP_EVENTTYPE_KEY_DOWN:
        if (e->key_repeat) break;
        if (e->key_code == SAPP_KEYCODE_SPACE) V.paused = !V.paused, title(V.paused ? "paused" : "");
        else if (e->key_code == SAPP_KEYCODE_O && V.outs > 0) {
            V.shown = V.shown == V.outs - 1 ? -1 : V.shown + 1;
            char said[96];
            snprintf(said, sizeof said, "showing %s", V.shown < 0 ? "depth" : V.out[V.shown].name);
            title(said);
            V.dirty = true;
        }
        if (e->key_code == SAPP_KEYCODE_T) {
            V.top = !V.top;
            window_keep_above(V.top);
            title(V.top ? "on top" : "not on top");
        }
        if (e->key_code == SAPP_KEYCODE_ESCAPE) sapp_request_quit();
        break;
    case SAPP_EVENTTYPE_MOUSE_DOWN:
        V.dragging = true;
        break;
    case SAPP_EVENTTYPE_MOUSE_UP:
        V.dragging = false;
        break;
    case SAPP_EVENTTYPE_MOUSE_MOVE:
        if (!V.dragging) break;
        V.yaw += e->mouse_dx * 0.01;
        V.pitch += e->mouse_dy * 0.01;
        V.mouse_x = e->mouse_x / sapp_width();
        V.mouse_y = e->mouse_y / sapp_height();
        V.dirty = true;
        break;
    case SAPP_EVENTTYPE_RESIZED:
        V.dirty = true;
        break;
    case SAPP_EVENTTYPE_QUIT_REQUESTED:
        window_closing();
        break;
    default:
        break;
    }
}

static void cleanup(void) {
    if (V.to) fclose(V.to);
    if (V.child > 0) waitpid(V.child, NULL, 0);
}

static void logger(const char *tag, uint32_t level, uint32_t item, const char *message, uint32_t line, const char *file, void *user) {
    (void)user; (void)file;
    if (level <= 1) fprintf(stderr, "dado shader: %s: %s (item %u, line %u)\n", tag, message ? message : "", item, line);
}

int main(int argc, char **argv) {
    V.time = 1.5; V.yaw = 0.6; V.pitch = 0.45; V.mouse_x = V.mouse_y = 0.5;
    V.width = 480; V.height = 360;
    V.top = true;
    V.watch = "shader.dadogl";
    V.cache = "/tmp";
    int i = 1;
    for (; i < argc && strcmp(argv[i], "--"); i++) {
        const char *a = argv[i], *v = i + 1 < argc ? argv[i + 1] : "";
        if (!strcmp(a, "--no-top")) V.top = false;
        else if (!strcmp(a, "--paused")) V.paused = true;
        else if (!strcmp(a, "--accessory")) V.accessory = true;
        else if (!strcmp(a, "--sized")) V.sized = true;
        else {
            i++;
            if (!strcmp(a, "--time")) V.time = atof(v);
            else if (!strcmp(a, "--yaw")) V.yaw = atof(v);
            else if (!strcmp(a, "--pitch")) V.pitch = atof(v);
            else if (!strcmp(a, "--size")) sscanf(v, "%dx%d", &V.width, &V.height);
            else if (!strcmp(a, "--capture")) V.capture = v;
            else if (!strcmp(a, "--watch")) V.watch = v;
            else if (!strcmp(a, "--cache")) V.cache = v;
        }
    }
    if (i + 1 >= argc) {
        fprintf(stderr, "usage: started by `dado shader FILE.dadogl --window`\n");
        return 2;
    }
    if (!V.capture) restore_place();
    if (!display_and_place()) {
        fprintf(stderr, "dado shader: there is no display for a window here; run it without --window for a still (-o picture.png)\n");
        return 1;
    }
#if !defined(__APPLE__)
    XSetErrorHandler(quiet_x_errors);
#endif
    signal(SIGPIPE, SIG_IGN);
    start_server(argv + i + 1);
    sapp_desc d = {0};
    d.init_cb = init;
    d.frame_cb = frame;
    d.event_cb = event;
    d.cleanup_cb = cleanup;
    d.width = V.width;
    d.height = V.height;
    d.window_title = "dado shader";
    d.sample_count = 1;
    d.swap_interval = 1;
    d.high_dpi = false;
    d.gl.major_version = 4;
    d.gl.minor_version = 1;
    d.logger.func = logger;
    sapp_run(&d);
    return 0;
}
