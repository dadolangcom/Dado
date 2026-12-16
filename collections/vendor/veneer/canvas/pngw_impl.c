/* Veneer canvas: stb_image_write v1.19 compiled once, as this package's
 * sidecar unit (see pngw_impl.h): PNG (zlib, filtered) and baseline JPEG
 * encoding to memory for toDataURL/toBlob. Every symbol of stb_image_write
 * is static here. */
#if defined(__GNUC__)
#pragma GCC diagnostic ignored "-Wunused-function"
#pragma GCC diagnostic ignored "-Wunused-parameter"
#pragma GCC diagnostic ignored "-Wsign-compare"
#pragma GCC diagnostic ignored "-Wimplicit-fallthrough"
#pragma GCC diagnostic ignored "-Wmissing-field-initializers"
#pragma GCC diagnostic ignored "-Wtype-limits"
#pragma GCC diagnostic ignored "-Wshadow"
#pragma GCC diagnostic ignored "-Wcast-qual"
#pragma GCC diagnostic ignored "-Wconversion"
#pragma GCC diagnostic ignored "-Wdouble-promotion"
#endif
#include <stdlib.h>
#include <string.h>
#define STB_IMAGE_WRITE_STATIC
#define STB_IMAGE_WRITE_IMPLEMENTATION
#define STBI_WRITE_NO_STDIO
#include "../third_party/stb_image_write/stb_image_write.h"
#include "pngw_impl.h"

unsigned char *veneer_pngw_png(const unsigned char *rgba, int w, int h, int *out_len) {
    *out_len = 0;
    if (rgba == 0 || w <= 0 || h <= 0) return 0;
    return stbi_write_png_to_mem(rgba, w * 4, w, h, 4, out_len);
}

/* stbi_write_jpg_to_func writes through a callback: collect into a growing buffer. */
typedef struct { unsigned char *p; int len, cap, failed; } veneer_pngw_buf;

static void veneer_pngw_put(void *ctx, void *data, int size) {
    veneer_pngw_buf *b = (veneer_pngw_buf *) ctx;
    if (b->failed || size <= 0) return;
    if (b->len + size > b->cap) {
        int cap = b->cap ? b->cap : 4096;
        while (cap < b->len + size) cap *= 2;
        unsigned char *np = (unsigned char *) realloc(b->p, (size_t) cap);
        if (np == 0) { b->failed = 1; return; }
        b->p = np;
        b->cap = cap;
    }
    memcpy(b->p + b->len, data, (size_t) size);
    b->len += size;
}

unsigned char *veneer_pngw_jpeg(const unsigned char *rgb, int w, int h, int quality, int *out_len) {
    veneer_pngw_buf b = {0, 0, 0, 0};
    *out_len = 0;
    if (rgb == 0 || w <= 0 || h <= 0) return 0;
    if (!stbi_write_jpg_to_func(veneer_pngw_put, &b, w, h, 3, rgb, quality) || b.failed) {
        free(b.p);
        return 0;
    }
    *out_len = b.len;
    return b.p;
}

void veneer_pngw_free(unsigned char *bytes) {
    /* stb_image_write allocates with STBIW_MALLOC (malloc), as does the JPEG buffer */
    free(bytes);
}
