/* dwshim.h — a small flat C API over DirectWrite, for textsys_directwrite.
 *
 * Implemented by dwshim.c beside it (a sidecar unit). This header is plain C
 * with no Windows types, because Dado includes a `foreign` header in every
 * generated unit: it must compile on every target. On targets other than
 * Windows dwshim.c compiles to stubs: dw_create answers NULL and everything
 * else answers "nothing".
 *
 * Faces are small integers (>= 0) into the shim's own table of
 * IDWriteFont/IDWriteFontFace pairs; a face carries its simulations (bold,
 * oblique) and has no size. Sizes are passed per call, in px.
 * Text crosses as UTF-8 (pointer + byte length, no NUL needed).
 */
#ifndef DWSHIM_H
#define DWSHIM_H

typedef struct DwShim DwShim;

/* dw_shape flags. */
#define DW_NO_LIGATURES 1
#define DW_SMALL_CAPS 2
#define DW_NO_FALLBACK 4

/* Load dwrite.dll and create a shared factory, the system font collection,
   a text analyzer and (Windows 8.1+) the system font fallback. NULL when
   DirectWrite is unavailable (or not on Windows). */
DwShim *dw_create(void);

/* Release every COM object and free the shim. NULL is ignored. */
void dw_destroy(DwShim *s);

/* What dw_create got: bit 0 IDWriteFactory2 (grayscale rasterising),
   bit 1 IDWriteFontFallback, bit 2 IDWriteTextAnalyzer2. */
int dw_capabilities(DwShim *s);

/* The face of `family` (UTF-8, `len` bytes) best matching weight (1..999),
   stretch (DWRITE_FONT_STRETCH 1..9) and style (0 normal, 1 oblique,
   2 italic), as IDWriteFontFamily::GetFirstMatchingFont chooses it, with the
   bold/oblique simulations it decided on. -1 when no such family is
   installed. */
int dw_match(DwShim *s, const unsigned char *family, int len, int weight, int stretch, int style);

/* The face of the system collection's first family (a last resort), or -1. */
int dw_any_face(DwShim *s);

/* The face's family name (en-us, else the first), UTF-8, into `buf`
   (`cap` bytes). Answers the full length, which may exceed `cap`. */
int dw_face_family(DwShim *s, int face, unsigned char *buf, int cap);

/* out[0..3] = weight, stretch, style, simulations (bit 0 bold, bit 1
   oblique) of the face. Answers 0, or -1 for a bad face. */
int dw_face_info(DwShim *s, int face, int *out);

/* DWRITE_FONT_METRICS in design units: out[0..9] = designUnitsPerEm, ascent,
   descent, lineGap, capHeight, xHeight, underlinePosition,
   underlineThickness, strikethroughPosition, strikethroughThickness.
   Answers 0, or -1 for a bad face. */
int dw_face_metrics(DwShim *s, int face, int *out);

/* The design-unit advance of the glyph the face maps `cp` to, or -1 when it
   maps it to .notdef. */
int dw_advance(DwShim *s, int face, unsigned int cp);

/* 1 when the face's GSUB has the OpenType feature `tag` (as
   DWRITE_MAKE_OPENTYPE_TAG builds it: first letter in the low byte) for the
   Latin script, 0 when not, -1 for a bad face. */
int dw_has_feature(DwShim *s, int face, unsigned int tag);

/* Shape `text` (UTF-8, `len` bytes, one LTR line) in `face` at `size` px.
   `lang` is a BCP 47 tag (UTF-8, may be empty). weight/stretch/style are the
   request's, used to choose fallback faces. Up to `cap` glyphs are written:
   faces[i] (the face that has glyph i: `face` or a fallback), glyphs[i],
   advances[i], x_off[i], y_off[i] (px, y down) and clusters[i] (the UTF-8
   byte offset where glyph i's cluster starts). Answers the glyph count; when
   it exceeds `cap` the arrays are incomplete and the caller retries with a
   larger cap. -1 on failure. */
int dw_shape(DwShim *s, int face, float size,
             const unsigned char *text, int len,
             const unsigned char *lang, int lang_len,
             int weight, int stretch, int style, int flags,
             int *faces, unsigned int *glyphs, float *advances,
             float *x_off, float *y_off, int *clusters, int cap);

/* Web fonts. Copies `len` bytes of a font file (TrueType/OpenType) into
   the shim, which reads them through an in-memory IDWriteFontFileLoader.
   Answers a blob index, or -1 when DirectWrite does not take the bytes as
   a font. */
int dw_add_font_data(DwShim *s, const unsigned char *data, int len);

/* The face of blob `blob` (face 0 of the file) with simulations `sims`
   (bit 0 bold, bit 1 oblique); weight/stretch/style are what dw_face_info
   reports for it (the @font-face descriptors). Shaping a web face does not
   fall back to other faces. -1 on failure. */
int dw_web_face(DwShim *s, int blob, int weight, int stretch, int style, int sims);

/* Rasterise `glyph` of `face` at `em_px` device px with the pen at
   (subpixel_x, 0), as 1-byte coverage. box[0..3] = left, top (distance from
   the baseline up to the first row), width, height, in device px. Answers
   width*height; the pixels are written only when that is <= cap (otherwise
   call again with a larger buffer). -1 on failure. */
int dw_rasterize(DwShim *s, int face, unsigned int glyph, float em_px, float subpixel_x,
                 int *box, unsigned char *pixels, int cap);

#endif
