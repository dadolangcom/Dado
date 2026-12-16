/* dwshim.c — DirectWrite behind the flat C API of dwshim.h.
 *
 * DirectWrite is COM: an interface pointer points at an object whose first
 * member is a pointer to a table of function pointers (the vtable), slots in
 * declaration order, IUnknown's three first, then each base interface's, then
 * the interface's own. The Windows SDK's dwrite*.h declare those only as C++
 * classes, so this file declares the vtables it needs itself, as C structs
 * (`Dws*Vtbl`), slot for slot. Slots it never calls are `void *` placeholders
 * that keep the offsets right.
 *
 * The slot orders were taken from MinGW-w64's widl-generated dwrite.h,
 * dwrite_1.h and dwrite_2.h (which do carry C vtables). When this file is
 * compiled by a MinGW toolchain (gcc or zig cc for *-windows-gnu), it also
 * includes those headers and _Static_asserts every slot offset and every
 * struct size against them, so a wrong slot is a build error, not a crash.
 * Define DWSHIM_NO_LAYOUT_CHECK to skip that.
 *
 * Everything is compiled only on Windows; elsewhere the API is stubs.
 */
#include "dwshim.h"

#ifdef _WIN32

#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#include <windows.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>

/* x86 COM methods are __stdcall; x64 and arm64 have one convention, and
   some compilers warn when the attribute is written there. */
#if defined(_M_IX86) || defined(__i386__)
#define DWS_CALL __stdcall
#else
#define DWS_CALL
#endif

/* ── GUIDs (dwrite.h, dwrite_2.h; unknwn.h for IUnknown) ─────────────────── */

static const GUID DWS_IID_IUnknown = {0x00000000, 0x0000, 0x0000, {0xc0, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x46}};
static const GUID DWS_IID_IDWriteFactory = {0xb859ee5a, 0xd838, 0x4b5b, {0xa2, 0xe8, 0x1a, 0xdc, 0x7d, 0x93, 0xdb, 0x48}};
static const GUID DWS_IID_IDWriteFactory2 = {0x0439fc60, 0xca44, 0x4994, {0x8d, 0xee, 0x3a, 0x9a, 0xf7, 0xb7, 0x32, 0xec}};
static const GUID DWS_IID_IDWriteTextAnalyzer2 = {0x553a9ff3, 0x5693, 0x4df7, {0xb5, 0x2b, 0x74, 0x80, 0x6f, 0x7f, 0x2e, 0xb9}};
static const GUID DWS_IID_IDWriteTextAnalysisSource = {0x688e1a58, 0x5094, 0x47c8, {0xad, 0xc8, 0xfb, 0xce, 0xa6, 0x0a, 0xe9, 0x2b}};
static const GUID DWS_IID_IDWriteTextAnalysisSink = {0x5810cd44, 0x0ca0, 0x4701, {0xb3, 0xfa, 0xbe, 0xc5, 0x18, 0x2a, 0xe4, 0xf6}};
static const GUID DWS_IID_IDWriteFontFileLoader = {0x727cad4e, 0xd6af, 0x4c9e, {0x8a, 0x08, 0xd6, 0x95, 0xb1, 0x1c, 0xaa, 0x49}};
static const GUID DWS_IID_IDWriteFontFileStream = {0x6d4865fe, 0x0ab8, 0x4d91, {0x8f, 0x62, 0x5d, 0xd6, 0xbe, 0x34, 0xa3, 0xe0}};

/* ── Plain structs and enums ─────────────────────────────────────────────── */

typedef struct DwsFontMetrics { /* DWRITE_FONT_METRICS */
    UINT16 designUnitsPerEm;
    UINT16 ascent;
    UINT16 descent;
    INT16 lineGap;
    UINT16 capHeight;
    UINT16 xHeight;
    INT16 underlinePosition;
    UINT16 underlineThickness;
    INT16 strikethroughPosition;
    UINT16 strikethroughThickness;
} DwsFontMetrics;

typedef struct DwsGlyphMetrics { /* DWRITE_GLYPH_METRICS */
    INT32 leftSideBearing;
    UINT32 advanceWidth;
    INT32 rightSideBearing;
    INT32 topSideBearing;
    UINT32 advanceHeight;
    INT32 bottomSideBearing;
    INT32 verticalOriginY;
} DwsGlyphMetrics;

typedef struct DwsGlyphOffset { /* DWRITE_GLYPH_OFFSET */
    FLOAT advanceOffset;
    FLOAT ascenderOffset;
} DwsGlyphOffset;

typedef struct DwsScriptAnalysis { /* DWRITE_SCRIPT_ANALYSIS */
    UINT16 script;
    int shapes; /* DWRITE_SCRIPT_SHAPES, an enum */
} DwsScriptAnalysis;

typedef struct DwsFontFeature { /* DWRITE_FONT_FEATURE */
    int nameTag; /* DWRITE_FONT_FEATURE_TAG, an enum */
    UINT32 parameter;
} DwsFontFeature;

typedef struct DwsTypographicFeatures { /* DWRITE_TYPOGRAPHIC_FEATURES */
    DwsFontFeature *features;
    UINT32 featureCount;
} DwsTypographicFeatures;

/* DWRITE_SHAPING_TEXT_PROPERTIES and DWRITE_SHAPING_GLYPH_PROPERTIES are
   16-bit bitfield structs that are only passed through: UINT16 here. */
typedef UINT16 DwsShapingProps;

typedef struct DwsFontFace DwsFontFace;

typedef struct DwsGlyphRun { /* DWRITE_GLYPH_RUN */
    DwsFontFace *fontFace;
    FLOAT fontEmSize;
    UINT32 glyphCount;
    const UINT16 *glyphIndices;
    const FLOAT *glyphAdvances;
    const DwsGlyphOffset *glyphOffsets;
    BOOL isSideways;
    UINT32 bidiLevel;
} DwsGlyphRun;

enum {
    DWS_FACTORY_TYPE_SHARED = 0,
    DWS_RENDERING_MODE_NATURAL_SYMMETRIC = 5,
    DWS_MEASURING_MODE_NATURAL = 0,
    DWS_TEXTURE_ALIASED_1x1 = 0,
    DWS_TEXTURE_CLEARTYPE_3x1 = 1,
    DWS_GRID_FIT_MODE_DEFAULT = 0,
    DWS_TEXT_ANTIALIAS_MODE_GRAYSCALE = 1,
    DWS_READING_DIRECTION_LEFT_TO_RIGHT = 0
};

/* ── Interfaces ──────────────────────────────────────────────────────────── */

typedef struct DwsFactory DwsFactory;
typedef struct DwsFontCollection DwsFontCollection;
typedef struct DwsFontFamily DwsFontFamily;
typedef struct DwsFont DwsFont;
typedef struct DwsLocalizedStrings DwsLocalizedStrings;
typedef struct DwsTextAnalyzer DwsTextAnalyzer;
typedef struct DwsFontFallback DwsFontFallback;
typedef struct DwsGlyphRunAnalysis DwsGlyphRunAnalysis;
typedef struct DwsSource DwsSource;
typedef struct DwsSink DwsSink;
typedef struct DwsFontFile DwsFontFile;
typedef struct DwsMemLoader DwsMemLoader;
typedef struct DwsMemStream DwsMemStream;

#define DWS_IUNKNOWN(T)                                                       \
    HRESULT(DWS_CALL *QueryInterface)(T *self, const GUID *riid, void **out); \
    ULONG(DWS_CALL *AddRef)(T *self);                                         \
    ULONG(DWS_CALL *Release)(T *self);

/* IDWriteFactory (dwrite.h) + IDWriteFactory1 (dwrite_1.h) + IDWriteFactory2
   (dwrite_2.h). Only slots 0–23 may be called on a plain IDWriteFactory. */
typedef struct DwsFactoryVtbl {
    DWS_IUNKNOWN(DwsFactory)                                                          /* 0–2 */
    HRESULT(DWS_CALL *GetSystemFontCollection)(DwsFactory *self, DwsFontCollection **c, BOOL check); /* 3 */
    void *CreateCustomFontCollection;      /* 4 */
    void *RegisterFontCollectionLoader;    /* 5 */
    void *UnregisterFontCollectionLoader;  /* 6 */
    void *CreateFontFileReference;         /* 7 */
    HRESULT(DWS_CALL *CreateCustomFontFileReference)(DwsFactory *self, const void *key, UINT32 keySize,
                                                     void *loader, DwsFontFile **file); /* 8 */
    HRESULT(DWS_CALL *CreateFontFace)(DwsFactory *self, int faceType, UINT32 numFiles, DwsFontFile *const *files,
                                      UINT32 faceIndex, int simulations, DwsFontFace **face); /* 9 */
    void *CreateRenderingParams;           /* 10 */
    void *CreateMonitorRenderingParams;    /* 11 */
    void *CreateCustomRenderingParams;     /* 12 */
    HRESULT(DWS_CALL *RegisterFontFileLoader)(DwsFactory *self, void *loader);   /* 13 */
    HRESULT(DWS_CALL *UnregisterFontFileLoader)(DwsFactory *self, void *loader); /* 14 */
    void *CreateTextFormat;                /* 15 */
    void *CreateTypography;                /* 16 */
    void *GetGdiInterop;                   /* 17 */
    void *CreateTextLayout;                /* 18 */
    void *CreateGdiCompatibleTextLayout;   /* 19 */
    void *CreateEllipsisTrimmingSign;      /* 20 */
    HRESULT(DWS_CALL *CreateTextAnalyzer)(DwsFactory *self, DwsTextAnalyzer **a); /* 21 */
    void *CreateNumberSubstitution;        /* 22 */
    HRESULT(DWS_CALL *CreateGlyphRunAnalysis)(DwsFactory *self, const DwsGlyphRun *run, FLOAT pixelsPerDip,
                                              const void *transform, int renderingMode, int measuringMode,
                                              FLOAT x, FLOAT y, DwsGlyphRunAnalysis **out); /* 23 */
    /* IDWriteFactory1 */
    void *GetEudcFontCollection;           /* 24 */
    void *CreateCustomRenderingParams1;    /* 25 */
    /* IDWriteFactory2 */
    HRESULT(DWS_CALL *GetSystemFontFallback)(DwsFactory *self, DwsFontFallback **out); /* 26 */
    void *CreateFontFallbackBuilder;       /* 27 */
    void *TranslateColorGlyphRun;          /* 28 */
    void *CreateCustomRenderingParams2;    /* 29 */
    HRESULT(DWS_CALL *CreateGlyphRunAnalysis2)(DwsFactory *self, const DwsGlyphRun *run, const void *transform,
                                               int renderingMode, int measuringMode, int gridFitMode,
                                               int antialiasMode, FLOAT x, FLOAT y,
                                               DwsGlyphRunAnalysis **out); /* 30 */
} DwsFactoryVtbl;
struct DwsFactory { const DwsFactoryVtbl *lpVtbl; };

/* IDWriteFontCollection */
typedef struct DwsFontCollectionVtbl {
    DWS_IUNKNOWN(DwsFontCollection)
    UINT32(DWS_CALL *GetFontFamilyCount)(DwsFontCollection *self);                                  /* 3 */
    HRESULT(DWS_CALL *GetFontFamily)(DwsFontCollection *self, UINT32 index, DwsFontFamily **f);     /* 4 */
    HRESULT(DWS_CALL *FindFamilyName)(DwsFontCollection *self, const WCHAR *name, UINT32 *index, BOOL *exists); /* 5 */
    void *GetFontFromFontFace;                                                                      /* 6 */
} DwsFontCollectionVtbl;
struct DwsFontCollection { const DwsFontCollectionVtbl *lpVtbl; };

/* IDWriteFontFamily : IDWriteFontList */
typedef struct DwsFontFamilyVtbl {
    DWS_IUNKNOWN(DwsFontFamily)
    void *GetFontCollection;                                                                /* 3 */
    UINT32(DWS_CALL *GetFontCount)(DwsFontFamily *self);                                    /* 4 */
    HRESULT(DWS_CALL *GetFont)(DwsFontFamily *self, UINT32 index, DwsFont **font);          /* 5 */
    HRESULT(DWS_CALL *GetFamilyNames)(DwsFontFamily *self, DwsLocalizedStrings **names);    /* 6 */
    HRESULT(DWS_CALL *GetFirstMatchingFont)(DwsFontFamily *self, int weight, int stretch, int style,
                                            DwsFont **font);                                /* 7 */
    void *GetMatchingFonts;                                                                 /* 8 */
} DwsFontFamilyVtbl;
struct DwsFontFamily { const DwsFontFamilyVtbl *lpVtbl; };

/* IDWriteFont */
typedef struct DwsFontVtbl {
    DWS_IUNKNOWN(DwsFont)
    HRESULT(DWS_CALL *GetFontFamily)(DwsFont *self, DwsFontFamily **family);  /* 3 */
    int(DWS_CALL *GetWeight)(DwsFont *self);                                  /* 4 */
    int(DWS_CALL *GetStretch)(DwsFont *self);                                 /* 5 */
    int(DWS_CALL *GetStyle)(DwsFont *self);                                   /* 6 */
    void *IsSymbolFont;                                                       /* 7 */
    void *GetFaceNames;                                                       /* 8 */
    void *GetInformationalStrings;                                            /* 9 */
    int(DWS_CALL *GetSimulations)(DwsFont *self);                             /* 10 */
    void *GetMetrics;                                                         /* 11 */
    HRESULT(DWS_CALL *HasCharacter)(DwsFont *self, UINT32 cp, BOOL *exists);  /* 12 */
    HRESULT(DWS_CALL *CreateFontFace)(DwsFont *self, DwsFontFace **face);     /* 13 */
} DwsFontVtbl;
struct DwsFont { const DwsFontVtbl *lpVtbl; };

/* IDWriteFontFace */
typedef struct DwsFontFaceVtbl {
    DWS_IUNKNOWN(DwsFontFace)
    void *GetType;                                                            /* 3 */
    void *GetFiles;                                                           /* 4 */
    void *GetIndex;                                                           /* 5 */
    int(DWS_CALL *GetSimulations)(DwsFontFace *self);                         /* 6 */
    void *IsSymbolFont;                                                       /* 7 */
    void(DWS_CALL *GetMetrics)(DwsFontFace *self, DwsFontMetrics *m);         /* 8 */
    UINT16(DWS_CALL *GetGlyphCount)(DwsFontFace *self);                       /* 9 */
    HRESULT(DWS_CALL *GetDesignGlyphMetrics)(DwsFontFace *self, const UINT16 *glyphs, UINT32 count,
                                             DwsGlyphMetrics *m, BOOL sideways);           /* 10 */
    HRESULT(DWS_CALL *GetGlyphIndices)(DwsFontFace *self, const UINT32 *cps, UINT32 count,
                                       UINT16 *glyphs);                                     /* 11 */
    HRESULT(DWS_CALL *TryGetFontTable)(DwsFontFace *self, UINT32 tag, const void **data, UINT32 *size,
                                       void **context, BOOL *exists);                       /* 12 */
    void(DWS_CALL *ReleaseFontTable)(DwsFontFace *self, void *context);       /* 13 */
    void *GetGlyphRunOutline;                                                 /* 14 */
    void *GetRecommendedRenderingMode;                                        /* 15 */
    void *GetGdiCompatibleMetrics;                                            /* 16 */
    void *GetGdiCompatibleGlyphMetrics;                                       /* 17 */
} DwsFontFaceVtbl;
struct DwsFontFace { const DwsFontFaceVtbl *lpVtbl; };

/* IDWriteLocalizedStrings */
typedef struct DwsLocalizedStringsVtbl {
    DWS_IUNKNOWN(DwsLocalizedStrings)
    UINT32(DWS_CALL *GetCount)(DwsLocalizedStrings *self);                                         /* 3 */
    HRESULT(DWS_CALL *FindLocaleName)(DwsLocalizedStrings *self, const WCHAR *locale, UINT32 *index, BOOL *exists); /* 4 */
    void *GetLocaleNameLength;                                                                     /* 5 */
    void *GetLocaleName;                                                                           /* 6 */
    HRESULT(DWS_CALL *GetStringLength)(DwsLocalizedStrings *self, UINT32 index, UINT32 *length);   /* 7 */
    HRESULT(DWS_CALL *GetString)(DwsLocalizedStrings *self, UINT32 index, WCHAR *buf, UINT32 size); /* 8 */
} DwsLocalizedStringsVtbl;
struct DwsLocalizedStrings { const DwsLocalizedStringsVtbl *lpVtbl; };

/* IDWriteTextAnalyzer (dwrite.h) + IDWriteTextAnalyzer1 (dwrite_1.h) +
   IDWriteTextAnalyzer2 (dwrite_2.h). Slots past 9 only on an analyzer that
   answered QueryInterface for IDWriteTextAnalyzer2. */
typedef struct DwsTextAnalyzerVtbl {
    DWS_IUNKNOWN(DwsTextAnalyzer)
    HRESULT(DWS_CALL *AnalyzeScript)(DwsTextAnalyzer *self, DwsSource *src, UINT32 pos, UINT32 len,
                                     DwsSink *sink);                                        /* 3 */
    void *AnalyzeBidi;                                                                      /* 4 */
    void *AnalyzeNumberSubstitution;                                                        /* 5 */
    void *AnalyzeLineBreakpoints;                                                           /* 6 */
    HRESULT(DWS_CALL *GetGlyphs)(DwsTextAnalyzer *self, const WCHAR *text, UINT32 len, DwsFontFace *face,
                                 BOOL sideways, BOOL rtl, const DwsScriptAnalysis *sa, const WCHAR *locale,
                                 void *numberSubstitution, const DwsTypographicFeatures **features,
                                 const UINT32 *featureRangeLengths, UINT32 featureRanges, UINT32 maxGlyphs,
                                 UINT16 *clusterMap, DwsShapingProps *textProps, UINT16 *glyphIndices,
                                 DwsShapingProps *glyphProps, UINT32 *actualGlyphs);        /* 7 */
    HRESULT(DWS_CALL *GetGlyphPlacements)(DwsTextAnalyzer *self, const WCHAR *text, const UINT16 *clusterMap,
                                          DwsShapingProps *textProps, UINT32 len, const UINT16 *glyphIndices,
                                          const DwsShapingProps *glyphProps, UINT32 glyphCount,
                                          DwsFontFace *face, FLOAT emSize, BOOL sideways, BOOL rtl,
                                          const DwsScriptAnalysis *sa, const WCHAR *locale,
                                          const DwsTypographicFeatures **features,
                                          const UINT32 *featureRangeLengths, UINT32 featureRanges,
                                          FLOAT *advances, DwsGlyphOffset *offsets);        /* 8 */
    void *GetGdiCompatibleGlyphPlacements;                                                  /* 9 */
    /* IDWriteTextAnalyzer1 */
    void *ApplyCharacterSpacing;                                                            /* 10 */
    void *GetBaseline;                                                                      /* 11 */
    void *AnalyzeVerticalGlyphOrientation;                                                  /* 12 */
    void *GetGlyphOrientationTransform;                                                     /* 13 */
    void *GetScriptProperties;                                                              /* 14 */
    void *GetTextComplexity;                                                                /* 15 */
    void *GetJustificationOpportunities;                                                    /* 16 */
    void *JustifyGlyphAdvances;                                                             /* 17 */
    void *GetJustifiedGlyphs;                                                               /* 18 */
    /* IDWriteTextAnalyzer2 */
    void *GetGlyphOrientationTransform2;                                                    /* 19 */
    HRESULT(DWS_CALL *GetTypographicFeatures)(DwsTextAnalyzer *self, DwsFontFace *face, DwsScriptAnalysis sa,
                                              const WCHAR *locale, UINT32 maxTags, UINT32 *actualTags,
                                              int *tags);                                   /* 20 */
    void *CheckTypographicFeature;                                                          /* 21 */
} DwsTextAnalyzerVtbl;
struct DwsTextAnalyzer { const DwsTextAnalyzerVtbl *lpVtbl; };

/* IDWriteFontFallback (dwrite_2.h) */
typedef struct DwsFontFallbackVtbl {
    DWS_IUNKNOWN(DwsFontFallback)
    HRESULT(DWS_CALL *MapCharacters)(DwsFontFallback *self, DwsSource *src, UINT32 pos, UINT32 len,
                                     DwsFontCollection *base, const WCHAR *baseFamily, int weight, int style,
                                     int stretch, UINT32 *mappedLength, DwsFont **mappedFont,
                                     FLOAT *scale); /* 3 */
} DwsFontFallbackVtbl;
struct DwsFontFallback { const DwsFontFallbackVtbl *lpVtbl; };

/* IDWriteGlyphRunAnalysis */
typedef struct DwsGlyphRunAnalysisVtbl {
    DWS_IUNKNOWN(DwsGlyphRunAnalysis)
    HRESULT(DWS_CALL *GetAlphaTextureBounds)(DwsGlyphRunAnalysis *self, int type, RECT *bounds); /* 3 */
    HRESULT(DWS_CALL *CreateAlphaTexture)(DwsGlyphRunAnalysis *self, int type, const RECT *bounds,
                                          BYTE *alpha, UINT32 size);                            /* 4 */
    void *GetAlphaBlendParams;                                                                   /* 5 */
} DwsGlyphRunAnalysisVtbl;
struct DwsGlyphRunAnalysis { const DwsGlyphRunAnalysisVtbl *lpVtbl; };

/* IDWriteTextAnalysisSource — implemented here. */
typedef struct DwsSourceVtbl {
    DWS_IUNKNOWN(DwsSource)
    HRESULT(DWS_CALL *GetTextAtPosition)(DwsSource *self, UINT32 pos, const WCHAR **text, UINT32 *len);      /* 3 */
    HRESULT(DWS_CALL *GetTextBeforePosition)(DwsSource *self, UINT32 pos, const WCHAR **text, UINT32 *len);  /* 4 */
    int(DWS_CALL *GetParagraphReadingDirection)(DwsSource *self);                                            /* 5 */
    HRESULT(DWS_CALL *GetLocaleName)(DwsSource *self, UINT32 pos, UINT32 *len, const WCHAR **locale);        /* 6 */
    HRESULT(DWS_CALL *GetNumberSubstitution)(DwsSource *self, UINT32 pos, UINT32 *len, void **sub);          /* 7 */
} DwsSourceVtbl;
struct DwsSource {
    const DwsSourceVtbl *lpVtbl;
    const WCHAR *text;
    UINT32 len;
    const WCHAR *locale;
};

/* A script run that AnalyzeScript reported. */
typedef struct DwsScriptRun {
    UINT32 pos;
    UINT32 len;
    DwsScriptAnalysis sa;
} DwsScriptRun;

/* IDWriteTextAnalysisSink — implemented here. */
typedef struct DwsSinkVtbl {
    DWS_IUNKNOWN(DwsSink)
    HRESULT(DWS_CALL *SetScriptAnalysis)(DwsSink *self, UINT32 pos, UINT32 len, const DwsScriptAnalysis *sa); /* 3 */
    HRESULT(DWS_CALL *SetLineBreakpoints)(DwsSink *self, UINT32 pos, UINT32 len, const void *bp);            /* 4 */
    HRESULT(DWS_CALL *SetBidiLevel)(DwsSink *self, UINT32 pos, UINT32 len, UINT8 explicitLevel, UINT8 resolvedLevel); /* 5 */
    HRESULT(DWS_CALL *SetNumberSubstitution)(DwsSink *self, UINT32 pos, UINT32 len, void *sub);              /* 6 */
} DwsSinkVtbl;
struct DwsSink {
    const DwsSinkVtbl *lpVtbl;
    DwsScriptRun *runs;
    int count;
    int cap;
    int failed;
};

#define DWS_RELEASE(p)                       \
    do {                                     \
        if ((p) != NULL) {                   \
            (p)->lpVtbl->Release(p);         \
            (p) = NULL;                      \
        }                                    \
    } while (0)

/* IDWriteFontFile */
typedef struct DwsFontFileVtbl {
    DWS_IUNKNOWN(DwsFontFile)
    void *GetReferenceKey; /* 3 */
    void *GetLoader;       /* 4 */
    HRESULT(DWS_CALL *Analyze)(DwsFontFile *self, BOOL *supported, int *fileType, int *faceType,
                               UINT32 *faceCount); /* 5 */
} DwsFontFileVtbl;
struct DwsFontFile { const DwsFontFileVtbl *lpVtbl; };

/* IDWriteFontFileLoader and IDWriteFontFileStream, implemented here: web
   fonts (dw_add_font_data) are files in memory. The key of a file is the
   index of its blob in the shim (an int). */
typedef struct DwsMemLoaderVtbl {
    DWS_IUNKNOWN(DwsMemLoader)
    HRESULT(DWS_CALL *CreateStreamFromKey)(DwsMemLoader *self, const void *key, UINT32 keySize,
                                           DwsMemStream **stream); /* 3 */
} DwsMemLoaderVtbl;
struct DwsMemLoader { const DwsMemLoaderVtbl *lpVtbl; DwShim *shim; };

typedef struct DwsMemStreamVtbl {
    DWS_IUNKNOWN(DwsMemStream)
    HRESULT(DWS_CALL *ReadFileFragment)(DwsMemStream *self, const void **start, UINT64 offset, UINT64 size,
                                        void **context); /* 3 */
    void(DWS_CALL *ReleaseFileFragment)(DwsMemStream *self, void *context); /* 4 */
    HRESULT(DWS_CALL *GetFileSize)(DwsMemStream *self, UINT64 *size);       /* 5 */
    HRESULT(DWS_CALL *GetLastWriteTime)(DwsMemStream *self, UINT64 *time);  /* 6 */
} DwsMemStreamVtbl;
struct DwsMemStream {
    const DwsMemStreamVtbl *lpVtbl;
    LONG refs;
    const unsigned char *data;
    UINT64 size;
};

/* DWRITE_FONT_FACE_TYPE_UNKNOWN */
#define DWS_FONT_FACE_TYPE_UNKNOWN 6

/* ── Layout check against MinGW-w64's C vtables ──────────────────────────── */

#if defined(__MINGW32__) && !defined(DWSHIM_NO_LAYOUT_CHECK)
#include <dwrite_2.h>
#define DWS_SLOT(mine, my_slot, theirs, their_slot) \
    _Static_assert(offsetof(mine, my_slot) == offsetof(theirs, their_slot), #mine "." #my_slot " is not " #theirs "." #their_slot)
#define DWS_SIZE(mine, theirs) _Static_assert(sizeof(mine) == sizeof(theirs), "sizeof " #mine " != sizeof " #theirs)
#define DWS_FIELD(mine, my_f, theirs, their_f) \
    _Static_assert(offsetof(mine, my_f) == offsetof(theirs, their_f), #mine "." #my_f " is misplaced")

DWS_SIZE(DwsFontMetrics, DWRITE_FONT_METRICS);
DWS_FIELD(DwsFontMetrics, xHeight, DWRITE_FONT_METRICS, xHeight);
DWS_FIELD(DwsFontMetrics, strikethroughThickness, DWRITE_FONT_METRICS, strikethroughThickness);
DWS_SIZE(DwsGlyphMetrics, DWRITE_GLYPH_METRICS);
DWS_FIELD(DwsGlyphMetrics, advanceWidth, DWRITE_GLYPH_METRICS, advanceWidth);
DWS_SIZE(DwsGlyphOffset, DWRITE_GLYPH_OFFSET);
DWS_SIZE(DwsScriptAnalysis, DWRITE_SCRIPT_ANALYSIS);
DWS_FIELD(DwsScriptAnalysis, shapes, DWRITE_SCRIPT_ANALYSIS, shapes);
DWS_SIZE(DwsFontFeature, DWRITE_FONT_FEATURE);
DWS_SIZE(DwsTypographicFeatures, DWRITE_TYPOGRAPHIC_FEATURES);
DWS_FIELD(DwsTypographicFeatures, featureCount, DWRITE_TYPOGRAPHIC_FEATURES, featureCount);
DWS_SIZE(DwsShapingProps, DWRITE_SHAPING_TEXT_PROPERTIES);
DWS_SIZE(DwsShapingProps, DWRITE_SHAPING_GLYPH_PROPERTIES);
DWS_SIZE(DwsGlyphRun, DWRITE_GLYPH_RUN);
DWS_FIELD(DwsGlyphRun, glyphOffsets, DWRITE_GLYPH_RUN, glyphOffsets);
DWS_FIELD(DwsGlyphRun, bidiLevel, DWRITE_GLYPH_RUN, bidiLevel);
_Static_assert(DWS_RENDERING_MODE_NATURAL_SYMMETRIC == DWRITE_RENDERING_MODE_NATURAL_SYMMETRIC, "rendering mode");
_Static_assert(DWS_TEXTURE_CLEARTYPE_3x1 == DWRITE_TEXTURE_CLEARTYPE_3x1, "texture type");
_Static_assert(DWS_TEXT_ANTIALIAS_MODE_GRAYSCALE == DWRITE_TEXT_ANTIALIAS_MODE_GRAYSCALE, "antialias mode");

DWS_SIZE(DwsFactoryVtbl, IDWriteFactory2Vtbl);
DWS_SLOT(DwsFactoryVtbl, GetSystemFontCollection, IDWriteFactory2Vtbl, GetSystemFontCollection);
DWS_SLOT(DwsFactoryVtbl, CreateTextAnalyzer, IDWriteFactory2Vtbl, CreateTextAnalyzer);
DWS_SLOT(DwsFactoryVtbl, CreateGlyphRunAnalysis, IDWriteFactory2Vtbl, CreateGlyphRunAnalysis);
DWS_SLOT(DwsFactoryVtbl, CreateGlyphRunAnalysis, IDWriteFactoryVtbl, CreateGlyphRunAnalysis);
DWS_SLOT(DwsFactoryVtbl, GetSystemFontFallback, IDWriteFactory2Vtbl, GetSystemFontFallback);
DWS_SLOT(DwsFactoryVtbl, CreateGlyphRunAnalysis2, IDWriteFactory2Vtbl, IDWriteFactory2_CreateGlyphRunAnalysis);

DWS_SIZE(DwsFontCollectionVtbl, IDWriteFontCollectionVtbl);
DWS_SLOT(DwsFontCollectionVtbl, GetFontFamily, IDWriteFontCollectionVtbl, GetFontFamily);
DWS_SLOT(DwsFontCollectionVtbl, FindFamilyName, IDWriteFontCollectionVtbl, FindFamilyName);

DWS_SIZE(DwsFontFamilyVtbl, IDWriteFontFamilyVtbl);
DWS_SLOT(DwsFontFamilyVtbl, GetFontCount, IDWriteFontFamilyVtbl, GetFontCount);
DWS_SLOT(DwsFontFamilyVtbl, GetFont, IDWriteFontFamilyVtbl, GetFont);
DWS_SLOT(DwsFontFamilyVtbl, GetFamilyNames, IDWriteFontFamilyVtbl, GetFamilyNames);
DWS_SLOT(DwsFontFamilyVtbl, GetFirstMatchingFont, IDWriteFontFamilyVtbl, GetFirstMatchingFont);

DWS_SIZE(DwsFontVtbl, IDWriteFontVtbl);
DWS_SLOT(DwsFontVtbl, GetFontFamily, IDWriteFontVtbl, GetFontFamily);
DWS_SLOT(DwsFontVtbl, GetWeight, IDWriteFontVtbl, GetWeight);
DWS_SLOT(DwsFontVtbl, GetStretch, IDWriteFontVtbl, GetStretch);
DWS_SLOT(DwsFontVtbl, GetStyle, IDWriteFontVtbl, GetStyle);
DWS_SLOT(DwsFontVtbl, GetSimulations, IDWriteFontVtbl, GetSimulations);
DWS_SLOT(DwsFontVtbl, HasCharacter, IDWriteFontVtbl, HasCharacter);
DWS_SLOT(DwsFontVtbl, CreateFontFace, IDWriteFontVtbl, CreateFontFace);

DWS_SLOT(DwsFactoryVtbl, CreateCustomFontFileReference, IDWriteFactoryVtbl, CreateCustomFontFileReference);
DWS_SLOT(DwsFactoryVtbl, CreateFontFace, IDWriteFactoryVtbl, CreateFontFace);
DWS_SLOT(DwsFactoryVtbl, RegisterFontFileLoader, IDWriteFactoryVtbl, RegisterFontFileLoader);
DWS_SLOT(DwsFactoryVtbl, UnregisterFontFileLoader, IDWriteFactoryVtbl, UnregisterFontFileLoader);
DWS_SIZE(DwsFontFileVtbl, IDWriteFontFileVtbl);
DWS_SLOT(DwsFontFileVtbl, Analyze, IDWriteFontFileVtbl, Analyze);
DWS_SIZE(DwsMemLoaderVtbl, IDWriteFontFileLoaderVtbl);
DWS_SLOT(DwsMemLoaderVtbl, CreateStreamFromKey, IDWriteFontFileLoaderVtbl, CreateStreamFromKey);
DWS_SIZE(DwsMemStreamVtbl, IDWriteFontFileStreamVtbl);
DWS_SLOT(DwsMemStreamVtbl, ReadFileFragment, IDWriteFontFileStreamVtbl, ReadFileFragment);
DWS_SLOT(DwsMemStreamVtbl, ReleaseFileFragment, IDWriteFontFileStreamVtbl, ReleaseFileFragment);
DWS_SLOT(DwsMemStreamVtbl, GetFileSize, IDWriteFontFileStreamVtbl, GetFileSize);
DWS_SLOT(DwsMemStreamVtbl, GetLastWriteTime, IDWriteFontFileStreamVtbl, GetLastWriteTime);
_Static_assert(DWS_FONT_FACE_TYPE_UNKNOWN == DWRITE_FONT_FACE_TYPE_UNKNOWN, "face type");

DWS_SIZE(DwsFontFaceVtbl, IDWriteFontFaceVtbl);
DWS_SLOT(DwsFontFaceVtbl, GetSimulations, IDWriteFontFaceVtbl, GetSimulations);
DWS_SLOT(DwsFontFaceVtbl, GetMetrics, IDWriteFontFaceVtbl, GetMetrics);
DWS_SLOT(DwsFontFaceVtbl, GetGlyphCount, IDWriteFontFaceVtbl, GetGlyphCount);
DWS_SLOT(DwsFontFaceVtbl, GetDesignGlyphMetrics, IDWriteFontFaceVtbl, GetDesignGlyphMetrics);
DWS_SLOT(DwsFontFaceVtbl, GetGlyphIndices, IDWriteFontFaceVtbl, GetGlyphIndices);
DWS_SLOT(DwsFontFaceVtbl, TryGetFontTable, IDWriteFontFaceVtbl, TryGetFontTable);
DWS_SLOT(DwsFontFaceVtbl, ReleaseFontTable, IDWriteFontFaceVtbl, ReleaseFontTable);

DWS_SIZE(DwsLocalizedStringsVtbl, IDWriteLocalizedStringsVtbl);
DWS_SLOT(DwsLocalizedStringsVtbl, GetCount, IDWriteLocalizedStringsVtbl, GetCount);
DWS_SLOT(DwsLocalizedStringsVtbl, FindLocaleName, IDWriteLocalizedStringsVtbl, FindLocaleName);
DWS_SLOT(DwsLocalizedStringsVtbl, GetStringLength, IDWriteLocalizedStringsVtbl, GetStringLength);
DWS_SLOT(DwsLocalizedStringsVtbl, GetString, IDWriteLocalizedStringsVtbl, GetString);

DWS_SIZE(DwsTextAnalyzerVtbl, IDWriteTextAnalyzer2Vtbl);
DWS_SLOT(DwsTextAnalyzerVtbl, AnalyzeScript, IDWriteTextAnalyzerVtbl, AnalyzeScript);
DWS_SLOT(DwsTextAnalyzerVtbl, GetGlyphs, IDWriteTextAnalyzerVtbl, GetGlyphs);
DWS_SLOT(DwsTextAnalyzerVtbl, GetGlyphPlacements, IDWriteTextAnalyzerVtbl, GetGlyphPlacements);
DWS_SLOT(DwsTextAnalyzerVtbl, GetTypographicFeatures, IDWriteTextAnalyzer2Vtbl, GetTypographicFeatures);

DWS_SIZE(DwsFontFallbackVtbl, IDWriteFontFallbackVtbl);
DWS_SLOT(DwsFontFallbackVtbl, MapCharacters, IDWriteFontFallbackVtbl, MapCharacters);

DWS_SIZE(DwsGlyphRunAnalysisVtbl, IDWriteGlyphRunAnalysisVtbl);
DWS_SLOT(DwsGlyphRunAnalysisVtbl, GetAlphaTextureBounds, IDWriteGlyphRunAnalysisVtbl, GetAlphaTextureBounds);
DWS_SLOT(DwsGlyphRunAnalysisVtbl, CreateAlphaTexture, IDWriteGlyphRunAnalysisVtbl, CreateAlphaTexture);

DWS_SIZE(DwsSourceVtbl, IDWriteTextAnalysisSourceVtbl);
DWS_SLOT(DwsSourceVtbl, GetTextAtPosition, IDWriteTextAnalysisSourceVtbl, GetTextAtPosition);
DWS_SLOT(DwsSourceVtbl, GetTextBeforePosition, IDWriteTextAnalysisSourceVtbl, GetTextBeforePosition);
DWS_SLOT(DwsSourceVtbl, GetParagraphReadingDirection, IDWriteTextAnalysisSourceVtbl, GetParagraphReadingDirection);
DWS_SLOT(DwsSourceVtbl, GetLocaleName, IDWriteTextAnalysisSourceVtbl, GetLocaleName);
DWS_SLOT(DwsSourceVtbl, GetNumberSubstitution, IDWriteTextAnalysisSourceVtbl, GetNumberSubstitution);

DWS_SIZE(DwsSinkVtbl, IDWriteTextAnalysisSinkVtbl);
DWS_SLOT(DwsSinkVtbl, SetScriptAnalysis, IDWriteTextAnalysisSinkVtbl, SetScriptAnalysis);
DWS_SLOT(DwsSinkVtbl, SetLineBreakpoints, IDWriteTextAnalysisSinkVtbl, SetLineBreakpoints);
DWS_SLOT(DwsSinkVtbl, SetBidiLevel, IDWriteTextAnalysisSinkVtbl, SetBidiLevel);
DWS_SLOT(DwsSinkVtbl, SetNumberSubstitution, IDWriteTextAnalysisSinkVtbl, SetNumberSubstitution);
#endif

/* ── The source and the sink ─────────────────────────────────────────────── */

static int dws_guid_eq(const GUID *a, const GUID *b) { return memcmp(a, b, sizeof(GUID)) == 0; }

static HRESULT DWS_CALL src_qi(DwsSource *self, const GUID *riid, void **out) {
    if (dws_guid_eq(riid, &DWS_IID_IUnknown) || dws_guid_eq(riid, &DWS_IID_IDWriteTextAnalysisSource)) {
        *out = self;
        return S_OK;
    }
    *out = NULL;
    return E_NOINTERFACE;
}
/* Sources and sinks live on the stack for one call: counting is moot. */
static ULONG DWS_CALL src_addref(DwsSource *self) { (void)self; return 1; }
static ULONG DWS_CALL src_release(DwsSource *self) { (void)self; return 1; }
static HRESULT DWS_CALL src_text_at(DwsSource *self, UINT32 pos, const WCHAR **text, UINT32 *len) {
    if (pos >= self->len) {
        *text = NULL;
        *len = 0;
    } else {
        *text = self->text + pos;
        *len = self->len - pos;
    }
    return S_OK;
}
static HRESULT DWS_CALL src_text_before(DwsSource *self, UINT32 pos, const WCHAR **text, UINT32 *len) {
    if (pos == 0 || pos > self->len) {
        *text = NULL;
        *len = 0;
    } else {
        *text = self->text;
        *len = pos;
    }
    return S_OK;
}
static int DWS_CALL src_direction(DwsSource *self) { (void)self; return DWS_READING_DIRECTION_LEFT_TO_RIGHT; }
static HRESULT DWS_CALL src_locale(DwsSource *self, UINT32 pos, UINT32 *len, const WCHAR **locale) {
    *len = pos < self->len ? self->len - pos : 0;
    *locale = self->locale;
    return S_OK;
}
static HRESULT DWS_CALL src_numsub(DwsSource *self, UINT32 pos, UINT32 *len, void **sub) {
    *len = pos < self->len ? self->len - pos : 0;
    *sub = NULL;
    return S_OK;
}
static const DwsSourceVtbl dws_source_vtbl = {
    src_qi, src_addref, src_release, src_text_at, src_text_before, src_direction, src_locale, src_numsub,
};

static HRESULT DWS_CALL sink_qi(DwsSink *self, const GUID *riid, void **out) {
    if (dws_guid_eq(riid, &DWS_IID_IUnknown) || dws_guid_eq(riid, &DWS_IID_IDWriteTextAnalysisSink)) {
        *out = self;
        return S_OK;
    }
    *out = NULL;
    return E_NOINTERFACE;
}
static ULONG DWS_CALL sink_addref(DwsSink *self) { (void)self; return 1; }
static ULONG DWS_CALL sink_release(DwsSink *self) { (void)self; return 1; }
static HRESULT DWS_CALL sink_script(DwsSink *self, UINT32 pos, UINT32 len, const DwsScriptAnalysis *sa) {
    if (self->count == self->cap) {
        int ncap = self->cap ? self->cap * 2 : 8;
        DwsScriptRun *n = (DwsScriptRun *)realloc(self->runs, (size_t)ncap * sizeof(DwsScriptRun));
        if (n == NULL) {
            self->failed = 1;
            return E_OUTOFMEMORY;
        }
        self->runs = n;
        self->cap = ncap;
    }
    self->runs[self->count].pos = pos;
    self->runs[self->count].len = len;
    self->runs[self->count].sa = *sa;
    self->count++;
    return S_OK;
}
static HRESULT DWS_CALL sink_breaks(DwsSink *self, UINT32 pos, UINT32 len, const void *bp) {
    (void)self; (void)pos; (void)len; (void)bp;
    return S_OK;
}
static HRESULT DWS_CALL sink_bidi(DwsSink *self, UINT32 pos, UINT32 len, UINT8 e, UINT8 r) {
    (void)self; (void)pos; (void)len; (void)e; (void)r;
    return S_OK;
}
static HRESULT DWS_CALL sink_numsub(DwsSink *self, UINT32 pos, UINT32 len, void *sub) {
    (void)self; (void)pos; (void)len; (void)sub;
    return S_OK;
}
static const DwsSinkVtbl dws_sink_vtbl = {
    sink_qi, sink_addref, sink_release, sink_script, sink_breaks, sink_bidi, sink_numsub,
};

/* ── The shim ────────────────────────────────────────────────────────────── */

typedef struct DwsFaceEntry {
    DwsFont *font;            /* NULL for a web face */
    int blob;                 /* the web face's blob, else -1 */
    DwsFontFace *face;
    WCHAR *family;            /* NUL-terminated */
    unsigned char *family8;   /* UTF-8, not terminated */
    int family8_len;
    int weight, stretch, style, sims;
} DwsFaceEntry;

struct DwShim {
    HMODULE dll;
    DwsFactory *factory;      /* IDWriteFactory */
    DwsFactory *factory2;     /* IDWriteFactory2, or NULL */
    DwsFontCollection *collection;
    DwsTextAnalyzer *analyzer;
    DwsTextAnalyzer *analyzer2; /* IDWriteTextAnalyzer2, or NULL */
    DwsFontFallback *fallback;  /* or NULL */
    DwsFaceEntry *faces;
    int nfaces, capfaces;
    /* Web fonts: font files in memory (dw_add_font_data), read through
       `loader`, registered with the factory on first use. */
    struct DwsBlob {
        unsigned char *data;
        UINT32 size;
        DwsFontFile *file;
        int face_type;
    } *blobs;
    int nblobs, capblobs;
    DwsMemLoader loader;
    int loader_registered;
    /* Scratch for dw_shape. */
    WCHAR *u16;
    int *u16_byte;
    int cap16;
    UINT16 *cmap;
    DwsShapingProps *tprops;
    int capt;
    UINT16 *gids;
    DwsShapingProps *gprops;
    FLOAT *gadv;
    DwsGlyphOffset *goff;
    int capg;
    BYTE *tex;
    int captex;
};

typedef HRESULT(WINAPI *DwsCreateFactoryFn)(int type, const GUID *iid, void **out);

DwShim *dw_create(void) {
    DwShim *s = (DwShim *)calloc(1, sizeof(DwShim));
    if (s == NULL) return NULL;
    s->dll = LoadLibraryW(L"dwrite.dll");
    if (s->dll == NULL) {
        free(s);
        return NULL;
    }
    /* Through void (*)(void): the one function pointer cast gcc's
       -Wcast-function-type accepts from FARPROC. */
    DwsCreateFactoryFn create = (DwsCreateFactoryFn)(void (*)(void))GetProcAddress(s->dll, "DWriteCreateFactory");
    if (create == NULL) {
        FreeLibrary(s->dll);
        free(s);
        return NULL;
    }
    void *f = NULL;
    if (SUCCEEDED(create(DWS_FACTORY_TYPE_SHARED, &DWS_IID_IDWriteFactory2, &f)) && f != NULL) {
        s->factory2 = (DwsFactory *)f;
        s->factory2->lpVtbl->AddRef(s->factory2);
        s->factory = s->factory2;
    } else if (SUCCEEDED(create(DWS_FACTORY_TYPE_SHARED, &DWS_IID_IDWriteFactory, &f)) && f != NULL) {
        s->factory = (DwsFactory *)f;
    } else {
        FreeLibrary(s->dll);
        free(s);
        return NULL;
    }
    if (FAILED(s->factory->lpVtbl->GetSystemFontCollection(s->factory, &s->collection, FALSE)) ||
        FAILED(s->factory->lpVtbl->CreateTextAnalyzer(s->factory, &s->analyzer))) {
        dw_destroy(s);
        return NULL;
    }
    void *a2 = NULL;
    if (SUCCEEDED(s->analyzer->lpVtbl->QueryInterface(s->analyzer, &DWS_IID_IDWriteTextAnalyzer2, &a2)))
        s->analyzer2 = (DwsTextAnalyzer *)a2;
    if (s->factory2 != NULL && FAILED(s->factory2->lpVtbl->GetSystemFontFallback(s->factory2, &s->fallback)))
        s->fallback = NULL;
    return s;
}

void dw_destroy(DwShim *s) {
    if (s == NULL) return;
    for (int i = 0; i < s->nfaces; i++) {
        DWS_RELEASE(s->faces[i].face);
        DWS_RELEASE(s->faces[i].font);
        free(s->faces[i].family);
        free(s->faces[i].family8);
    }
    free(s->faces);
    for (int i = 0; i < s->nblobs; i++) {
        DWS_RELEASE(s->blobs[i].file);
        free(s->blobs[i].data);
    }
    free(s->blobs);
    if (s->loader_registered) s->factory->lpVtbl->UnregisterFontFileLoader(s->factory, &s->loader);
    DWS_RELEASE(s->fallback);
    DWS_RELEASE(s->analyzer2);
    DWS_RELEASE(s->analyzer);
    DWS_RELEASE(s->collection);
    DWS_RELEASE(s->factory2);  /* the extra reference taken in dw_create */
    DWS_RELEASE(s->factory);
    free(s->u16);
    free(s->u16_byte);
    free(s->cmap);
    free(s->tprops);
    free(s->gids);
    free(s->gprops);
    free(s->gadv);
    free(s->goff);
    free(s->tex);
    if (s->dll != NULL) FreeLibrary(s->dll);
    free(s);
}

int dw_capabilities(DwShim *s) {
    if (s == NULL) return 0;
    return (s->factory2 ? 1 : 0) | (s->fallback ? 2 : 0) | (s->analyzer2 ? 4 : 0);
}

/* ── UTF-8 ⇄ UTF-16 ──────────────────────────────────────────────────────── */

/* Decode one code point at t[*i] (n bytes), advancing *i; U+FFFD for an
   ill-formed sequence (one byte consumed). */
static UINT32 dws_utf8_next(const unsigned char *t, int n, int *i) {
    int at = *i;
    unsigned c = t[at];
    int need;
    UINT32 cp, min;
    if (c < 0x80) { *i = at + 1; return c; }
    if (c >= 0xc2 && c <= 0xdf) { need = 1; cp = c & 0x1f; min = 0x80; }
    else if (c >= 0xe0 && c <= 0xef) { need = 2; cp = c & 0x0f; min = 0x800; }
    else if (c >= 0xf0 && c <= 0xf4) { need = 3; cp = c & 0x07; min = 0x10000; }
    else { *i = at + 1; return 0xfffd; }
    if (at + need >= n) { *i = at + 1; return 0xfffd; }
    for (int k = 1; k <= need; k++) {
        unsigned d = t[at + k];
        if ((d & 0xc0) != 0x80) { *i = at + 1; return 0xfffd; }
        cp = (cp << 6) | (d & 0x3f);
    }
    if (cp < min || cp > 0x10ffff || (cp >= 0xd800 && cp <= 0xdfff)) { *i = at + 1; return 0xfffd; }
    *i = at + need + 1;
    return cp;
}

/* UTF-8 → NUL-terminated UTF-16, malloc'd. With `byte_of` non-NULL, also
   the UTF-8 offset of each UTF-16 unit (malloc'd, len+1 entries). */
static WCHAR *dws_widen(const unsigned char *t, int n, int *out_len, int **byte_of) {
    WCHAR *w = (WCHAR *)malloc(((size_t)n * 2 + 1) * sizeof(WCHAR));
    int *b = byte_of ? (int *)malloc(((size_t)n * 2 + 1) * sizeof(int)) : NULL;
    if (w == NULL || (byte_of && b == NULL)) {
        free(w);
        free(b);
        return NULL;
    }
    int i = 0, k = 0;
    while (i < n) {
        int start = i;
        UINT32 cp = dws_utf8_next(t, n, &i);
        if (cp >= 0x10000) {
            cp -= 0x10000;
            if (b) { b[k] = start; b[k + 1] = start; }
            w[k++] = (WCHAR)(0xd800 + (cp >> 10));
            w[k++] = (WCHAR)(0xdc00 + (cp & 0x3ff));
        } else {
            if (b) b[k] = start;
            w[k++] = (WCHAR)cp;
        }
    }
    w[k] = 0;
    if (b) { b[k] = n; *byte_of = b; }
    *out_len = k;
    return w;
}

/* UTF-16 (NUL-terminated) → UTF-8, malloc'd. */
static unsigned char *dws_narrow(const WCHAR *w, int *out_len) {
    int n = 0;
    while (w[n] != 0) n++;
    unsigned char *o = (unsigned char *)malloc((size_t)n * 3 + 1);
    if (o == NULL) return NULL;
    int k = 0;
    for (int i = 0; i < n; i++) {
        UINT32 c = w[i];
        if (c >= 0xd800 && c <= 0xdbff && i + 1 < n && w[i + 1] >= 0xdc00 && w[i + 1] <= 0xdfff) {
            c = 0x10000 + ((c - 0xd800) << 10) + ((UINT32)w[i + 1] - 0xdc00);
            i++;
        } else if (c >= 0xd800 && c <= 0xdfff) {
            c = 0xfffd;
        }
        if (c < 0x80) o[k++] = (unsigned char)c;
        else if (c < 0x800) { o[k++] = (unsigned char)(0xc0 | (c >> 6)); o[k++] = (unsigned char)(0x80 | (c & 0x3f)); }
        else if (c < 0x10000) {
            o[k++] = (unsigned char)(0xe0 | (c >> 12));
            o[k++] = (unsigned char)(0x80 | ((c >> 6) & 0x3f));
            o[k++] = (unsigned char)(0x80 | (c & 0x3f));
        } else {
            o[k++] = (unsigned char)(0xf0 | (c >> 18));
            o[k++] = (unsigned char)(0x80 | ((c >> 12) & 0x3f));
            o[k++] = (unsigned char)(0x80 | ((c >> 6) & 0x3f));
            o[k++] = (unsigned char)(0x80 | (c & 0x3f));
        }
    }
    *out_len = k;
    return o;
}

/* ── Faces ───────────────────────────────────────────────────────────────── */

/* The family's name: en-us, else the first. malloc'd, NUL-terminated. */
static WCHAR *dws_family_name(DwsFontFamily *fam) {
    DwsLocalizedStrings *names = NULL;
    if (FAILED(fam->lpVtbl->GetFamilyNames(fam, &names)) || names == NULL) return NULL;
    UINT32 index = 0;
    BOOL exists = FALSE;
    if (FAILED(names->lpVtbl->FindLocaleName(names, L"en-us", &index, &exists)) || !exists) index = 0;
    UINT32 len = 0;
    WCHAR *out = NULL;
    if (names->lpVtbl->GetCount(names) > 0 && SUCCEEDED(names->lpVtbl->GetStringLength(names, index, &len))) {
        out = (WCHAR *)malloc(((size_t)len + 1) * sizeof(WCHAR));
        if (out != NULL && FAILED(names->lpVtbl->GetString(names, index, out, len + 1))) {
            free(out);
            out = NULL;
        }
    }
    DWS_RELEASE(names);
    return out;
}

static int dws_wcs_eq(const WCHAR *a, const WCHAR *b) {
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

/* The face index of `font` (a reference the caller gives up), registering
   it when it is new. Faces are keyed by family name, weight, stretch,
   style and simulations. -1 on failure. */
static int dws_register(DwShim *s, DwsFont *font) {
    DwsFontFamily *fam = NULL;
    WCHAR *family = NULL;
    if (SUCCEEDED(font->lpVtbl->GetFontFamily(font, &fam)) && fam != NULL) {
        family = dws_family_name(fam);
        DWS_RELEASE(fam);
    }
    if (family == NULL) {
        DWS_RELEASE(font);
        return -1;
    }
    int weight = font->lpVtbl->GetWeight(font);
    int stretch = font->lpVtbl->GetStretch(font);
    int style = font->lpVtbl->GetStyle(font);
    int sims = font->lpVtbl->GetSimulations(font);
    for (int i = 0; i < s->nfaces; i++) {
        DwsFaceEntry *e = &s->faces[i];
        if (e->weight == weight && e->stretch == stretch && e->style == style && e->sims == sims &&
            dws_wcs_eq(e->family, family)) {
            free(family);
            DWS_RELEASE(font);
            return i;
        }
    }
    DwsFontFace *face = NULL;
    if (FAILED(font->lpVtbl->CreateFontFace(font, &face)) || face == NULL) {
        free(family);
        DWS_RELEASE(font);
        return -1;
    }
    if (s->nfaces == s->capfaces) {
        int ncap = s->capfaces ? s->capfaces * 2 : 16;
        DwsFaceEntry *n = (DwsFaceEntry *)realloc(s->faces, (size_t)ncap * sizeof(DwsFaceEntry));
        if (n == NULL) {
            free(family);
            DWS_RELEASE(face);
            DWS_RELEASE(font);
            return -1;
        }
        s->faces = n;
        s->capfaces = ncap;
    }
    DwsFaceEntry *e = &s->faces[s->nfaces];
    e->font = font;
    e->face = face;
    e->family = family;
    e->family8 = dws_narrow(family, &e->family8_len);
    if (e->family8 == NULL) e->family8_len = 0;
    e->weight = weight;
    e->stretch = stretch;
    e->style = style;
    e->sims = sims;
    e->blob = -1;
    return s->nfaces++;
}

static int dws_clamp(int v, int lo, int hi) { return v < lo ? lo : v > hi ? hi : v; }

int dw_match(DwShim *s, const unsigned char *family, int len, int weight, int stretch, int style) {
    if (s == NULL || len <= 0) return -1;
    int wlen = 0;
    WCHAR *name = dws_widen(family, len, &wlen, NULL);
    if (name == NULL) return -1;
    UINT32 index = 0;
    BOOL exists = FALSE;
    HRESULT hr = s->collection->lpVtbl->FindFamilyName(s->collection, name, &index, &exists);
    free(name);
    if (FAILED(hr) || !exists) return -1;
    DwsFontFamily *fam = NULL;
    if (FAILED(s->collection->lpVtbl->GetFontFamily(s->collection, index, &fam)) || fam == NULL) return -1;
    DwsFont *font = NULL;
    hr = fam->lpVtbl->GetFirstMatchingFont(fam, dws_clamp(weight, 1, 999), dws_clamp(stretch, 1, 9),
                                           dws_clamp(style, 0, 2), &font);
    DWS_RELEASE(fam);
    if (FAILED(hr) || font == NULL) return -1;
    return dws_register(s, font);
}

int dw_any_face(DwShim *s) {
    if (s == NULL) return -1;
    if (s->collection->lpVtbl->GetFontFamilyCount(s->collection) == 0) return -1;
    DwsFontFamily *fam = NULL;
    if (FAILED(s->collection->lpVtbl->GetFontFamily(s->collection, 0, &fam)) || fam == NULL) return -1;
    DwsFont *font = NULL;
    HRESULT hr = fam->lpVtbl->GetFirstMatchingFont(fam, 400, 5, 0, &font);
    DWS_RELEASE(fam);
    if (FAILED(hr) || font == NULL) return -1;
    return dws_register(s, font);
}

static DwsFaceEntry *dws_face(DwShim *s, int face) {
    if (s == NULL || face < 0 || face >= s->nfaces) return NULL;
    return &s->faces[face];
}

int dw_face_family(DwShim *s, int face, unsigned char *buf, int cap) {
    DwsFaceEntry *e = dws_face(s, face);
    if (e == NULL) return 0;
    int n = e->family8_len < cap ? e->family8_len : cap;
    if (n > 0) memcpy(buf, e->family8, (size_t)n);
    return e->family8_len;
}

int dw_face_info(DwShim *s, int face, int *out) {
    DwsFaceEntry *e = dws_face(s, face);
    if (e == NULL) return -1;
    out[0] = e->weight;
    out[1] = e->stretch;
    out[2] = e->style;
    out[3] = e->face->lpVtbl->GetSimulations(e->face);
    return 0;
}

int dw_face_metrics(DwShim *s, int face, int *out) {
    DwsFaceEntry *e = dws_face(s, face);
    if (e == NULL) return -1;
    DwsFontMetrics m;
    memset(&m, 0, sizeof m);
    e->face->lpVtbl->GetMetrics(e->face, &m);
    out[0] = m.designUnitsPerEm;
    out[1] = m.ascent;
    out[2] = m.descent;
    out[3] = m.lineGap;
    out[4] = m.capHeight;
    out[5] = m.xHeight;
    out[6] = m.underlinePosition;
    out[7] = m.underlineThickness;
    out[8] = m.strikethroughPosition;
    out[9] = m.strikethroughThickness;
    return 0;
}

int dw_advance(DwShim *s, int face, unsigned int cp) {
    DwsFaceEntry *e = dws_face(s, face);
    if (e == NULL) return -1;
    UINT32 c = cp;
    UINT16 g = 0;
    if (FAILED(e->face->lpVtbl->GetGlyphIndices(e->face, &c, 1, &g)) || g == 0) return -1;
    DwsGlyphMetrics gm;
    memset(&gm, 0, sizeof gm);
    if (FAILED(e->face->lpVtbl->GetDesignGlyphMetrics(e->face, &g, 1, &gm, FALSE))) return -1;
    return (int)gm.advanceWidth;
}

/* Run AnalyzeScript over `src`; the sink holds the runs (caller frees). */
static int dws_scripts(DwShim *s, DwsSource *src, DwsSink *sink) {
    sink->lpVtbl = &dws_sink_vtbl;
    sink->runs = NULL;
    sink->count = sink->cap = sink->failed = 0;
    if (src->len == 0) return 0;
    HRESULT hr = s->analyzer->lpVtbl->AnalyzeScript(s->analyzer, src, 0, src->len, sink);
    if (FAILED(hr) || sink->failed) return -1;
    /* By position (DirectWrite reports them in order; this makes sure). */
    for (int i = 1; i < sink->count; i++) {
        DwsScriptRun r = sink->runs[i];
        int j = i;
        while (j > 0 && sink->runs[j - 1].pos > r.pos) {
            sink->runs[j] = sink->runs[j - 1];
            j--;
        }
        sink->runs[j] = r;
    }
    return 0;
}

/* Whether the face's GSUB FeatureList names `tag` (any script). */
static int dws_gsub_has(DwsFaceEntry *e, unsigned int tag) {
    const void *data = NULL;
    UINT32 size = 0;
    void *ctx = NULL;
    BOOL exists = FALSE;
    const UINT32 gsub = 0x42555347; /* 'GSUB', DWRITE_MAKE_OPENTYPE_TAG order */
    if (FAILED(e->face->lpVtbl->TryGetFontTable(e->face, gsub, &data, &size, &ctx, &exists)) || !exists) return 0;
    const unsigned char *t = (const unsigned char *)data;
    int found = 0;
    if (size >= 10) {
        UINT32 fl = ((UINT32)t[6] << 8) | t[7];
        if (fl + 2 <= size) {
            UINT32 count = ((UINT32)t[fl] << 8) | t[fl + 1];
            for (UINT32 i = 0; i < count && fl + 2 + i * 6 + 4 <= size; i++) {
                const unsigned char *r = t + fl + 2 + i * 6;
                /* The record's tag is big-endian text; `tag` has its first letter low. */
                UINT32 rt = (UINT32)r[0] | ((UINT32)r[1] << 8) | ((UINT32)r[2] << 16) | ((UINT32)r[3] << 24);
                if (rt == tag) { found = 1; break; }
            }
        }
    }
    e->face->lpVtbl->ReleaseFontTable(e->face, ctx);
    return found;
}

int dw_has_feature(DwShim *s, int face, unsigned int tag) {
    DwsFaceEntry *e = dws_face(s, face);
    if (e == NULL) return -1;
    if (s->analyzer2 == NULL) return dws_gsub_has(e, tag);
    /* The Latin script's analysis, from AnalyzeScript over "a". */
    static const WCHAR a[2] = {'a', 0};
    DwsSource src = {&dws_source_vtbl, a, 1, L"en-us"};
    DwsSink sink;
    int found = -2;
    if (dws_scripts(s, &src, &sink) == 0 && sink.count > 0) {
        int tags[256];
        UINT32 n = 0;
        if (SUCCEEDED(s->analyzer2->lpVtbl->GetTypographicFeatures(s->analyzer2, e->face, sink.runs[0].sa, L"en-us",
                                                                  256, &n, tags))) {
            found = 0;
            for (UINT32 i = 0; i < n && i < 256; i++)
                if ((unsigned int)tags[i] == tag) found = 1;
            if (n > 256 && !found) found = -2; /* more than we asked for: ask the table */
        }
    }
    free(sink.runs);
    return found == -2 ? dws_gsub_has(e, tag) : found;
}

/* ── Shaping ─────────────────────────────────────────────────────────────── */

static int dws_grow_text(DwShim *s, int n) {
    if (n <= s->capt) return 0;
    int c = n + 64;
    UINT16 *cm = (UINT16 *)realloc(s->cmap, (size_t)c * sizeof(UINT16));
    if (cm == NULL) return -1;
    s->cmap = cm;
    DwsShapingProps *tp = (DwsShapingProps *)realloc(s->tprops, (size_t)c * sizeof(DwsShapingProps));
    if (tp == NULL) return -1;
    s->tprops = tp;
    s->capt = c;
    return 0;
}

static int dws_grow_glyphs(DwShim *s, int n) {
    if (n <= s->capg) return 0;
    int c = n + 64;
    UINT16 *g = (UINT16 *)realloc(s->gids, (size_t)c * sizeof(UINT16));
    if (g == NULL) return -1;
    s->gids = g;
    DwsShapingProps *gp = (DwsShapingProps *)realloc(s->gprops, (size_t)c * sizeof(DwsShapingProps));
    if (gp == NULL) return -1;
    s->gprops = gp;
    FLOAT *a = (FLOAT *)realloc(s->gadv, (size_t)c * sizeof(FLOAT));
    if (a == NULL) return -1;
    s->gadv = a;
    DwsGlyphOffset *o = (DwsGlyphOffset *)realloc(s->goff, (size_t)c * sizeof(DwsGlyphOffset));
    if (o == NULL) return -1;
    s->goff = o;
    s->capg = c;
    return 0;
}

#define DWS_TAG(a, b, c, d) ((int)((UINT32)(a) | ((UINT32)(b) << 8) | ((UINT32)(c) << 16) | ((UINT32)(d) << 24)))
#define DWS_INSUFFICIENT_BUFFER ((HRESULT)0x8007007AL)

/* Shape text[pos, pos+len) (one script, one face) and append the glyphs at
   *count (written only below cap). 0, or -1 on failure. */
static int dws_shape_piece(DwShim *s, int face, float size, const WCHAR *text, UINT32 pos, UINT32 len,
                           const DwsScriptAnalysis *sa, const WCHAR *locale, int flags, const int *byte_of,
                           int *faces, unsigned int *glyphs, float *advances, float *x_off, float *y_off,
                           int *clusters, int cap, int *count) {
    DwsFaceEntry *e = &s->faces[face];
    DwsFontFeature feats[3];
    UINT32 nf = 0;
    if (flags & DW_NO_LIGATURES) {
        feats[nf].nameTag = DWS_TAG('l', 'i', 'g', 'a'); feats[nf++].parameter = 0;
        feats[nf].nameTag = DWS_TAG('c', 'l', 'i', 'g'); feats[nf++].parameter = 0;
    }
    if (flags & DW_SMALL_CAPS) {
        feats[nf].nameTag = DWS_TAG('s', 'm', 'c', 'p'); feats[nf++].parameter = 1;
    }
    DwsTypographicFeatures tf = {feats, nf};
    const DwsTypographicFeatures *tfp = &tf;
    UINT32 range = len;
    const DwsTypographicFeatures **features = nf ? &tfp : NULL;
    const UINT32 *ranges = nf ? &range : NULL;
    UINT32 nranges = nf ? 1 : 0;

    if (dws_grow_text(s, (int)len) != 0) return -1;
    UINT32 maxg = len * 3 / 2 + 16;
    UINT32 ng = 0;
    HRESULT hr;
    for (;;) {
        if (dws_grow_glyphs(s, (int)maxg) != 0) return -1;
        hr = s->analyzer->lpVtbl->GetGlyphs(s->analyzer, text + pos, len, e->face, FALSE, FALSE, sa, locale, NULL,
                                            features, ranges, nranges, maxg, s->cmap, s->tprops, s->gids,
                                            s->gprops, &ng);
        if (hr != DWS_INSUFFICIENT_BUFFER) break;
        maxg *= 2;
    }
    if (FAILED(hr)) return -1;
    hr = s->analyzer->lpVtbl->GetGlyphPlacements(s->analyzer, text + pos, s->cmap, s->tprops, len, s->gids,
                                                 s->gprops, ng, e->face, size, FALSE, FALSE, sa, locale,
                                                 features, ranges, nranges, s->gadv, s->goff);
    if (FAILED(hr)) return -1;
    /* Each glyph's cluster: the first character whose cluster-map entry
       is the cluster's first glyph. */
    int base = *count;
    for (UINT32 i = 0; i < len; i++) {
        if (i > 0 && s->cmap[i] == s->cmap[i - 1]) continue;
        UINT32 g0 = s->cmap[i];
        UINT32 j = i + 1;
        while (j < len && s->cmap[j] == s->cmap[i]) j++;
        UINT32 g1 = j < len ? s->cmap[j] : ng;
        for (UINT32 g = g0; g < g1 && g < ng; g++) {
            int at = base + (int)g;
            if (at < cap) clusters[at] = byte_of[pos + i];
        }
    }
    for (UINT32 g = 0; g < ng; g++) {
        int at = base + (int)g;
        if (at >= cap) continue;
        faces[at] = face;
        glyphs[at] = s->gids[g];
        advances[at] = s->gadv[g];
        x_off[at] = s->goff[g].advanceOffset;
        y_off[at] = -s->goff[g].ascenderOffset;
    }
    *count = base + (int)ng;
    return 0;
}

int dw_shape(DwShim *s, int face, float size, const unsigned char *text, int len, const unsigned char *lang,
             int lang_len, int weight, int stretch, int style, int flags, int *faces, unsigned int *glyphs,
             float *advances, float *x_off, float *y_off, int *clusters, int cap) {
    if (dws_face(s, face) == NULL || len < 0) return -1;
    if (len == 0) return 0;
    int n16 = 0;
    int *byte_of = NULL;
    WCHAR *w = dws_widen(text, len, &n16, &byte_of);
    if (w == NULL) return -1;
    WCHAR *locale = NULL;
    int nl = 0;
    if (lang_len > 0) locale = dws_widen(lang, lang_len, &nl, NULL);
    const WCHAR *loc = locale != NULL ? locale : L"en-us";

    DwsSource src = {&dws_source_vtbl, w, (UINT32)n16, loc};
    DwsSink sink;
    int result = -1;
    int count = 0;
    if (dws_scripts(s, &src, &sink) != 0) goto done;

    UINT32 pos = 0;
    int r = 0; /* the script run holding pos */
    while (pos < (UINT32)n16) {
        /* The face for the characters at pos, and how many it takes. */
        int f = face;
        UINT32 mapped = (UINT32)n16 - pos;
        /* A web face has no family in the system collection to fall back
           from: text/webfonts.dado gives it only characters it has. */
        if (s->fallback != NULL && !(flags & DW_NO_FALLBACK) && s->faces[face].font != NULL) {
            DwsFont *mf = NULL;
            FLOAT scale = 1.0f;
            UINT32 ml = 0;
            DwsFaceEntry *b = &s->faces[face];
            HRESULT hr = s->fallback->lpVtbl->MapCharacters(s->fallback, &src, pos, (UINT32)n16 - pos,
                                                           s->collection, b->family, dws_clamp(weight, 1, 999),
                                                           dws_clamp(style, 0, 2), dws_clamp(stretch, 1, 9), &ml,
                                                           &mf, &scale);
            if (SUCCEEDED(hr) && ml > 0) {
                mapped = ml;
                if (mf != NULL) {
                    int g = dws_register(s, mf); /* takes mf */
                    if (g >= 0) f = g;
                }
            } else {
                DWS_RELEASE(mf);
            }
        }
        /* The piece [pos, end) in one face, cut at script-run boundaries. */
        UINT32 end = pos + mapped;
        while (pos < end) {
            while (r < sink.count && sink.runs[r].pos + sink.runs[r].len <= pos) r++;
            DwsScriptAnalysis sa;
            UINT32 stop = end;
            if (r < sink.count) {
                sa = sink.runs[r].sa;
                UINT32 run_end = sink.runs[r].pos + sink.runs[r].len;
                if (run_end < stop) stop = run_end;
            } else {
                sa.script = 0; /* Common */
                sa.shapes = 0;
            }
            if (dws_shape_piece(s, f, size, w, pos, stop - pos, &sa, loc, flags, byte_of, faces, glyphs, advances,
                                x_off, y_off, clusters, cap, &count) != 0)
                goto done;
            pos = stop;
        }
    }
    result = count;
done:
    free(sink.runs);
    free(w);
    free(byte_of);
    free(locale);
    return result;
}

/* ── Web fonts: font files in memory ─────────────────────────────────────── */

static HRESULT DWS_CALL mem_stream_qi(DwsMemStream *self, const GUID *riid, void **out) {
    if (dws_guid_eq(riid, &DWS_IID_IUnknown) || dws_guid_eq(riid, &DWS_IID_IDWriteFontFileStream)) {
        self->lpVtbl->AddRef(self);
        *out = self;
        return S_OK;
    }
    *out = NULL;
    return E_NOINTERFACE;
}
static ULONG DWS_CALL mem_stream_addref(DwsMemStream *self) { return (ULONG)InterlockedIncrement(&self->refs); }
static ULONG DWS_CALL mem_stream_release(DwsMemStream *self) {
    LONG n = InterlockedDecrement(&self->refs);
    if (n == 0) free(self);
    return (ULONG)n;
}
static HRESULT DWS_CALL mem_stream_read(DwsMemStream *self, const void **start, UINT64 offset, UINT64 size,
                                        void **context) {
    *context = NULL;
    if (offset > self->size || size > self->size - offset) {
        *start = NULL;
        return E_FAIL;
    }
    *start = self->data + offset;
    return S_OK;
}
static void DWS_CALL mem_stream_release_fragment(DwsMemStream *self, void *context) { (void)self; (void)context; }
static HRESULT DWS_CALL mem_stream_size(DwsMemStream *self, UINT64 *size) {
    *size = self->size;
    return S_OK;
}
static HRESULT DWS_CALL mem_stream_time(DwsMemStream *self, UINT64 *time) {
    (void)self;
    *time = 0;
    return E_NOTIMPL;
}
static const DwsMemStreamVtbl dws_mem_stream_vtbl = {
    mem_stream_qi, mem_stream_addref, mem_stream_release, mem_stream_read, mem_stream_release_fragment,
    mem_stream_size, mem_stream_time,
};

static HRESULT DWS_CALL mem_loader_qi(DwsMemLoader *self, const GUID *riid, void **out) {
    if (dws_guid_eq(riid, &DWS_IID_IUnknown) || dws_guid_eq(riid, &DWS_IID_IDWriteFontFileLoader)) {
        *out = self;
        return S_OK;
    }
    *out = NULL;
    return E_NOINTERFACE;
}
/* The loader lives inside the shim, which outlives every use of it. */
static ULONG DWS_CALL mem_loader_addref(DwsMemLoader *self) { (void)self; return 1; }
static ULONG DWS_CALL mem_loader_release(DwsMemLoader *self) { (void)self; return 1; }
static HRESULT DWS_CALL mem_loader_stream(DwsMemLoader *self, const void *key, UINT32 keySize, DwsMemStream **stream) {
    *stream = NULL;
    int blob = -1;
    if (key == NULL || keySize != sizeof(int)) return E_INVALIDARG;
    memcpy(&blob, key, sizeof(int));
    DwShim *s = self->shim;
    if (blob < 0 || blob >= s->nblobs) return E_INVALIDARG;
    DwsMemStream *m = (DwsMemStream *)calloc(1, sizeof(DwsMemStream));
    if (m == NULL) return E_OUTOFMEMORY;
    m->lpVtbl = &dws_mem_stream_vtbl;
    m->refs = 1;
    m->data = s->blobs[blob].data;
    m->size = s->blobs[blob].size;
    *stream = m;
    return S_OK;
}
static const DwsMemLoaderVtbl dws_mem_loader_vtbl = {
    mem_loader_qi, mem_loader_addref, mem_loader_release, mem_loader_stream,
};

int dw_add_font_data(DwShim *s, const unsigned char *data, int len) {
    if (s == NULL || data == NULL || len < 12) return -1;
    if (!s->loader_registered) {
        s->loader.lpVtbl = &dws_mem_loader_vtbl;
        s->loader.shim = s;
        if (FAILED(s->factory->lpVtbl->RegisterFontFileLoader(s->factory, &s->loader))) return -1;
        s->loader_registered = 1;
    }
    if (s->nblobs == s->capblobs) {
        int ncap = s->capblobs ? s->capblobs * 2 : 8;
        struct DwsBlob *n = (struct DwsBlob *)realloc(s->blobs, (size_t)ncap * sizeof(struct DwsBlob));
        if (n == NULL) return -1;
        s->blobs = n;
        s->capblobs = ncap;
    }
    int b = s->nblobs;
    struct DwsBlob *e = &s->blobs[b];
    e->data = (unsigned char *)malloc((size_t)len);
    if (e->data == NULL) return -1;
    memcpy(e->data, data, (size_t)len);
    e->size = (UINT32)len;
    e->file = NULL;
    e->face_type = DWS_FONT_FACE_TYPE_UNKNOWN;
    s->nblobs++;
    BOOL supported = FALSE;
    int file_type = 0, face_type = DWS_FONT_FACE_TYPE_UNKNOWN;
    UINT32 nfaces = 0;
    if (FAILED(s->factory->lpVtbl->CreateCustomFontFileReference(s->factory, &b, sizeof(int), &s->loader, &e->file)) ||
        e->file == NULL ||
        FAILED(e->file->lpVtbl->Analyze(e->file, &supported, &file_type, &face_type, &nfaces)) || !supported ||
        nfaces == 0) {
        /* Keep the slot (keys are indices) but drop what it holds. */
        DWS_RELEASE(e->file);
        free(e->data);
        e->data = NULL;
        e->size = 0;
        return -1;
    }
    e->face_type = face_type;
    return b;
}

int dw_web_face(DwShim *s, int blob, int weight, int stretch, int style, int sims) {
    if (s == NULL || blob < 0 || blob >= s->nblobs || s->blobs[blob].file == NULL) return -1;
    for (int i = 0; i < s->nfaces; i++) {
        DwsFaceEntry *e = &s->faces[i];
        if (e->blob == blob && e->sims == sims && e->weight == weight && e->stretch == stretch && e->style == style)
            return i;
    }
    DwsFontFace *face = NULL;
    DwsFontFile *files[1] = {s->blobs[blob].file};
    if (FAILED(s->factory->lpVtbl->CreateFontFace(s->factory, s->blobs[blob].face_type, 1, files, 0, sims, &face)) ||
        face == NULL)
        return -1;
    if (s->nfaces == s->capfaces) {
        int ncap = s->capfaces ? s->capfaces * 2 : 16;
        DwsFaceEntry *n = (DwsFaceEntry *)realloc(s->faces, (size_t)ncap * sizeof(DwsFaceEntry));
        if (n == NULL) {
            DWS_RELEASE(face);
            return -1;
        }
        s->faces = n;
        s->capfaces = ncap;
    }
    DwsFaceEntry *e = &s->faces[s->nfaces];
    e->font = NULL;
    e->blob = blob;
    e->face = face;
    e->family = (WCHAR *)calloc(1, sizeof(WCHAR));
    e->family8 = NULL;
    e->family8_len = 0;
    e->weight = weight;
    e->stretch = stretch;
    e->style = style;
    e->sims = sims;
    return s->nfaces++;
}

/* ── Rasterising ─────────────────────────────────────────────────────────── */

int dw_rasterize(DwShim *s, int face, unsigned int glyph, float em_px, float subpixel_x, int *box,
                 unsigned char *pixels, int cap) {
    DwsFaceEntry *e = dws_face(s, face);
    box[0] = box[1] = box[2] = box[3] = 0;
    if (e == NULL || em_px <= 0) return -1;
    UINT16 gid = (UINT16)glyph;
    FLOAT adv = 0;
    DwsGlyphOffset off = {0, 0};
    DwsGlyphRun run;
    memset(&run, 0, sizeof run);
    run.fontFace = e->face;
    run.fontEmSize = em_px;
    run.glyphCount = 1;
    run.glyphIndices = &gid;
    run.glyphAdvances = &adv;
    run.glyphOffsets = &off;
    DwsGlyphRunAnalysis *an = NULL;
    HRESULT hr;
    if (s->factory2 != NULL) {
        /* Grayscale antialiasing: the 1x1 texture is 8-bit coverage. */
        hr = s->factory2->lpVtbl->CreateGlyphRunAnalysis2(s->factory2, &run, NULL, DWS_RENDERING_MODE_NATURAL_SYMMETRIC,
                                                          DWS_MEASURING_MODE_NATURAL, DWS_GRID_FIT_MODE_DEFAULT,
                                                          DWS_TEXT_ANTIALIAS_MODE_GRAYSCALE, subpixel_x, 0.0f, &an);
    } else {
        hr = s->factory->lpVtbl->CreateGlyphRunAnalysis(s->factory, &run, 1.0f, NULL,
                                                        DWS_RENDERING_MODE_NATURAL_SYMMETRIC,
                                                        DWS_MEASURING_MODE_NATURAL, subpixel_x, 0.0f, &an);
    }
    if (FAILED(hr) || an == NULL) return -1;
    RECT r;
    int type = DWS_TEXTURE_ALIASED_1x1;
    memset(&r, 0, sizeof r);
    hr = an->lpVtbl->GetAlphaTextureBounds(an, type, &r);
    if (FAILED(hr) || r.right <= r.left || r.bottom <= r.top) {
        /* Nothing in 1x1: a ClearType-only analysis (no IDWriteFactory2, or
           a mode that renders 3x1 only). Average the three subpixels. */
        type = DWS_TEXTURE_CLEARTYPE_3x1;
        memset(&r, 0, sizeof r);
        hr = an->lpVtbl->GetAlphaTextureBounds(an, type, &r);
    }
    if (FAILED(hr)) {
        DWS_RELEASE(an);
        return -1;
    }
    int w = r.right - r.left, h = r.bottom - r.top;
    if (w <= 0 || h <= 0) {
        DWS_RELEASE(an);
        return 0;
    }
    box[0] = r.left;
    box[1] = -r.top;
    box[2] = w;
    box[3] = h;
    int need = w * h;
    if (need > cap) {
        DWS_RELEASE(an);
        return need;
    }
    int result = need;
    if (type == DWS_TEXTURE_ALIASED_1x1) {
        if (FAILED(an->lpVtbl->CreateAlphaTexture(an, type, &r, pixels, (UINT32)need))) result = -1;
    } else {
        int tn = need * 3;
        if (tn > s->captex) {
            BYTE *t = (BYTE *)realloc(s->tex, (size_t)tn);
            if (t == NULL) {
                DWS_RELEASE(an);
                return -1;
            }
            s->tex = t;
            s->captex = tn;
        }
        if (FAILED(an->lpVtbl->CreateAlphaTexture(an, type, &r, s->tex, (UINT32)tn))) {
            result = -1;
        } else {
            for (int i = 0; i < need; i++)
                pixels[i] = (unsigned char)(((int)s->tex[i * 3] + s->tex[i * 3 + 1] + s->tex[i * 3 + 2] + 1) / 3);
        }
    }
    DWS_RELEASE(an);
    return result;
}

#else /* not Windows: stubs, so the package builds (and does nothing) everywhere */

int dw_add_font_data(DwShim *s, const unsigned char *data, int len) { (void)s; (void)data; (void)len; return -1; }
int dw_web_face(DwShim *s, int blob, int weight, int stretch, int style, int sims) {
    (void)s; (void)blob; (void)weight; (void)stretch; (void)style; (void)sims;
    return -1;
}

DwShim *dw_create(void) { return 0; }
void dw_destroy(DwShim *s) { (void)s; }
int dw_capabilities(DwShim *s) { (void)s; return 0; }
int dw_match(DwShim *s, const unsigned char *family, int len, int weight, int stretch, int style) {
    (void)s; (void)family; (void)len; (void)weight; (void)stretch; (void)style;
    return -1;
}
int dw_any_face(DwShim *s) { (void)s; return -1; }
int dw_face_family(DwShim *s, int face, unsigned char *buf, int cap) {
    (void)s; (void)face; (void)buf; (void)cap;
    return 0;
}
int dw_face_info(DwShim *s, int face, int *out) { (void)s; (void)face; (void)out; return -1; }
int dw_face_metrics(DwShim *s, int face, int *out) { (void)s; (void)face; (void)out; return -1; }
int dw_advance(DwShim *s, int face, unsigned int cp) { (void)s; (void)face; (void)cp; return -1; }
int dw_has_feature(DwShim *s, int face, unsigned int tag) { (void)s; (void)face; (void)tag; return -1; }
int dw_shape(DwShim *s, int face, float size, const unsigned char *text, int len, const unsigned char *lang,
             int lang_len, int weight, int stretch, int style, int flags, int *faces, unsigned int *glyphs,
             float *advances, float *x_off, float *y_off, int *clusters, int cap) {
    (void)s; (void)face; (void)size; (void)text; (void)len; (void)lang; (void)lang_len; (void)weight;
    (void)stretch; (void)style; (void)flags; (void)faces; (void)glyphs; (void)advances; (void)x_off;
    (void)y_off; (void)clusters; (void)cap;
    return -1;
}
int dw_rasterize(DwShim *s, int face, unsigned int glyph, float em_px, float subpixel_x, int *box,
                 unsigned char *pixels, int cap) {
    (void)s; (void)face; (void)glyph; (void)em_px; (void)subpixel_x; (void)pixels; (void)cap;
    box[0] = box[1] = box[2] = box[3] = 0;
    return -1;
}

#endif
