/* Veneer images: a small C surface over the vendored stb_image v2.34
 * (third_party/stb_image/stb_image.h), compiled once in stbi_impl.c with
 * STB_IMAGE_STATIC so no stbi_* symbol can clash with a copy another library
 * (raylib) links in. Declarations only; images.dado binds these. */
#ifndef VENEER_STBI_IMPL_H
#define VENEER_STBI_IMPL_H

/* Decode an image in memory to 8-bit RGBA (straight alpha), rows top to
 * bottom; *w and *h receive its size. NULL when it cannot be decoded (see
 * veneer_stbi_reason). Free the pixels with veneer_stbi_free. GIFs give
 * their first frame. */
unsigned char *veneer_stbi_load(const unsigned char *buf, int len, int *w, int *h);

/* Free pixels veneer_stbi_load returned. */
void veneer_stbi_free(unsigned char *pixels);

/* Only the size of an image in memory, without decoding it: 1 when known. */
int veneer_stbi_info(const unsigned char *buf, int len, int *w, int *h);

/* Why the last load failed (stb_image's short reason), never NULL. */
const char *veneer_stbi_reason(void);

#endif
