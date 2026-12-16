/* Veneer canvas: a small C surface over the vendored stb_image_write v1.19
 * (third_party/stb_image_write/stb_image_write.h), compiled once in
 * pngw_impl.c with STB_IMAGE_WRITE_STATIC so no stbi_write_* symbol can clash
 * with a copy another library (raylib) links in. Declarations only;
 * canvas/png.dado binds these. */
#ifndef VENEER_PNGW_IMPL_H
#define VENEER_PNGW_IMPL_H

/* Encodes w x h straight RGBA8 pixels (rows top to bottom) as a PNG in
 * memory; *out_len receives its length. NULL when it fails. Free the bytes
 * with veneer_pngw_free. */
unsigned char *veneer_pngw_png(const unsigned char *rgba, int w, int h, int *out_len);

/* Encodes w x h RGB8 pixels as a baseline JPEG of quality 1..100 in memory;
 * *out_len receives its length. NULL when it fails. Free with
 * veneer_pngw_free. */
unsigned char *veneer_pngw_jpeg(const unsigned char *rgb, int w, int h, int quality, int *out_len);

/* Frees bytes an encoder above returned. */
void veneer_pngw_free(unsigned char *bytes);

#endif
