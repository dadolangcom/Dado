/* Veneer images: stb_image v2.34 compiled once, as this package's sidecar
 * unit (see stbi_impl.h). Formats: PNG, JPEG (baseline + progressive), GIF
 * (first frame), BMP. Every symbol of stb_image is static here. */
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
#define STB_IMAGE_STATIC
#define STB_IMAGE_IMPLEMENTATION
#define STBI_NO_STDIO
#define STBI_NO_HDR
#define STBI_NO_LINEAR
#define STBI_ONLY_PNG
#define STBI_ONLY_JPEG
#define STBI_ONLY_GIF
#define STBI_ONLY_BMP
/* 16384 x 16384 at most: a hostile header cannot ask for gigabytes. */
#define STBI_MAX_DIMENSIONS 16384
#include "../third_party/stb_image/stb_image.h"
#include "stbi_impl.h"

unsigned char *veneer_stbi_load(const unsigned char *buf, int len, int *w, int *h) {
    int comp = 0;
    *w = 0;
    *h = 0;
    if (buf == 0 || len <= 0) return 0;
    return stbi_load_from_memory(buf, len, w, h, &comp, 4);
}

void veneer_stbi_free(unsigned char *pixels) {
    if (pixels != 0) stbi_image_free(pixels);
}

int veneer_stbi_info(const unsigned char *buf, int len, int *w, int *h) {
    int comp = 0;
    *w = 0;
    *h = 0;
    if (buf == 0 || len <= 0) return 0;
    return stbi_info_from_memory(buf, len, w, h, &comp);
}

const char *veneer_stbi_reason(void) {
    const char *r = stbi_failure_reason();
    return r != 0 ? r : "unknown";
}
