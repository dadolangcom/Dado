/* Mock of the macOS SDK subset textsys/coretext binds: Apple's typedefs and
 * signatures as of macOS 14-26, for cross-compile checking only. */
#ifndef MOCK_CORETEXT_H
#define MOCK_CORETEXT_H
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#define nil ((void *)0)   /* MacTypes.h */
#define Nil ((void *)0)
typedef unsigned char Boolean; typedef unsigned char UInt8; typedef unsigned int UInt32;
typedef unsigned short UniChar; typedef unsigned short CGGlyph; typedef UInt32 FourCharCode;
typedef long CFIndex; typedef double CGFloat;
typedef struct { CFIndex location; CFIndex length; } CFRange;
typedef const void *CFTypeRef;
typedef const struct __CFAllocator *CFAllocatorRef;
typedef const struct __CFString *CFStringRef;
typedef const struct __CFArray *CFArrayRef;
typedef const struct __CFDictionary *CFDictionaryRef;
typedef const struct __CFNumber *CFNumberRef;
typedef const struct __CFData *CFDataRef;
typedef const struct __CFSet *CFSetRef;
typedef const struct __CFAttributedString *CFAttributedStringRef;
typedef struct __CFAttributedString *CFMutableAttributedStringRef;
typedef const struct __CTFont *CTFontRef;
typedef const struct __CTFontDescriptor *CTFontDescriptorRef;
typedef const struct __CTLine *CTLineRef;
typedef const struct __CTRun *CTRunRef;
typedef struct CGContext *CGContextRef;
typedef struct CGColorSpace *CGColorSpaceRef;
struct CGPoint { CGFloat x; CGFloat y; }; typedef struct CGPoint CGPoint;
struct CGSize { CGFloat width; CGFloat height; }; typedef struct CGSize CGSize;
struct CGRect { CGPoint origin; CGSize size; }; typedef struct CGRect CGRect;
struct CGAffineTransform { CGFloat a, b, c, d, tx, ty; }; typedef struct CGAffineTransform CGAffineTransform;
typedef CFIndex CFNumberType; enum { kCFNumberSInt32Type = 3, kCFNumberDoubleType = 13 };
typedef uint32_t CTFontOrientation; enum { kCTFontOrientationDefault = 0, kCTFontOrientationHorizontal = 1 };
typedef uint32_t CTFontUIFontType; enum { kCTFontUIFontSystem = 2 };
typedef uint32_t CTFontSymbolicTraits; enum { kCTFontTraitItalic = 1, kCTFontTraitBold = 2, kCTFontTraitMonoSpace = 1 << 10, kCTFontTraitColorGlyphs = 1 << 13 };
typedef uint32_t CTFontTableOptions; enum { kCTFontTableOptionNoOptions = 0 };
typedef FourCharCode CTFontTableTag;
typedef int32_t CGTextDrawingMode; enum { kCGTextFill = 0, kCGTextFillStroke = 2 };
typedef struct { CFIndex version; void *retain, *release, *copyDescription, *equal, *hash; } CFDictionaryKeyCallBacks;
typedef struct { CFIndex version; void *retain, *release, *copyDescription, *equal; } CFDictionaryValueCallBacks;
typedef struct { CFIndex version; void *retain, *release, *copyDescription, *equal; } CFArrayCallBacks;
extern const CFDictionaryKeyCallBacks kCFTypeDictionaryKeyCallBacks;
extern const CFDictionaryValueCallBacks kCFTypeDictionaryValueCallBacks;
extern const CFArrayCallBacks kCFTypeArrayCallBacks;

CFTypeRef CFRetain(CFTypeRef cf); void CFRelease(CFTypeRef cf);
CFDictionaryRef CFDictionaryCreate(CFAllocatorRef, const void **, const void **, CFIndex, const CFDictionaryKeyCallBacks *, const CFDictionaryValueCallBacks *);
CFArrayRef CFArrayCreate(CFAllocatorRef, const void **, CFIndex, const CFArrayCallBacks *);
CFStringRef CFStringCreateWithCharacters(CFAllocatorRef alloc, const UniChar *chars, CFIndex numChars);
CFIndex CFStringGetLength(CFStringRef theString);
void CFStringGetCharacters(CFStringRef theString, CFRange range, UniChar *buffer);
CFIndex CFArrayGetCount(CFArrayRef theArray);
const void *CFArrayGetValueAtIndex(CFArrayRef theArray, CFIndex idx);
const void *CFDictionaryGetValue(CFDictionaryRef theDict, const void *key);
CFNumberRef CFNumberCreate(CFAllocatorRef allocator, CFNumberType theType, const void *valuePtr);
Boolean CFNumberGetValue(CFNumberRef number, CFNumberType theType, void *valuePtr);
const UInt8 *CFDataGetBytePtr(CFDataRef theData);
CFIndex CFDataGetLength(CFDataRef theData);
CFMutableAttributedStringRef CFAttributedStringCreateMutable(CFAllocatorRef alloc, CFIndex maxLength);
void CFAttributedStringReplaceString(CFMutableAttributedStringRef aStr, CFRange range, CFStringRef replacement);
void CFAttributedStringSetAttribute(CFMutableAttributedStringRef aStr, CFRange range, CFStringRef attrName, CFTypeRef value);

CTFontRef CTFontCreateWithFontDescriptor(CTFontDescriptorRef descriptor, CGFloat size, const CGAffineTransform *matrix);
CTFontRef CTFontCreateUIFontForLanguage(CTFontUIFontType uiType, CGFloat size, CFStringRef language);
CTFontRef CTFontCreateCopyWithAttributes(CTFontRef font, CGFloat size, const CGAffineTransform *matrix, CTFontDescriptorRef attributes);
CTFontDescriptorRef CTFontCopyFontDescriptor(CTFontRef font);
CFStringRef CTFontCopyFamilyName(CTFontRef font);
CFStringRef CTFontCopyPostScriptName(CTFontRef font);
CFDictionaryRef CTFontCopyTraits(CTFontRef font);
CTFontSymbolicTraits CTFontGetSymbolicTraits(CTFontRef font);
CGAffineTransform CTFontGetMatrix(CTFontRef font);
CGFloat CTFontGetSize(CTFontRef font);
CGFloat CTFontGetAscent(CTFontRef font);
CGFloat CTFontGetDescent(CTFontRef font);
CGFloat CTFontGetLeading(CTFontRef font);
CGFloat CTFontGetUnderlinePosition(CTFontRef font);
CGFloat CTFontGetUnderlineThickness(CTFontRef font);
CGFloat CTFontGetCapHeight(CTFontRef font);
CGFloat CTFontGetXHeight(CTFontRef font);
unsigned CTFontGetUnitsPerEm(CTFontRef font);
bool CTFontGetGlyphsForCharacters(CTFontRef font, const UniChar characters[], CGGlyph glyphs[], CFIndex count);
double CTFontGetAdvancesForGlyphs(CTFontRef font, CTFontOrientation orientation, const CGGlyph glyphs[], CGSize *advances, CFIndex count);
CGRect CTFontGetBoundingRectsForGlyphs(CTFontRef font, CTFontOrientation orientation, const CGGlyph glyphs[], CGRect *boundingRects, CFIndex count);
void CTFontDrawGlyphs(CTFontRef font, const CGGlyph glyphs[], const CGPoint positions[], size_t count, CGContextRef context);
CFDataRef CTFontCopyTable(CTFontRef font, CTFontTableTag table, CTFontTableOptions options);
CFArrayRef CTFontCopyFeatures(CTFontRef font);
CTFontDescriptorRef CTFontDescriptorCreateWithAttributes(CFDictionaryRef attributes);
CTFontDescriptorRef CTFontDescriptorCreateWithNameAndSize(CFStringRef name, CGFloat size);
CTFontDescriptorRef CTFontDescriptorCreateCopyWithAttributes(CTFontDescriptorRef original, CFDictionaryRef attributes);
CFArrayRef CTFontDescriptorCreateMatchingFontDescriptors(CTFontDescriptorRef descriptor, CFSetRef mandatoryAttributes);
CFTypeRef CTFontDescriptorCopyAttribute(CTFontDescriptorRef descriptor, CFStringRef attribute);
CTLineRef CTLineCreateWithAttributedString(CFAttributedStringRef attrString);
CFArrayRef CTLineGetGlyphRuns(CTLineRef line);
double CTLineGetTypographicBounds(CTLineRef line, CGFloat *ascent, CGFloat *descent, CGFloat *leading);
CFIndex CTRunGetGlyphCount(CTRunRef run);
CFDictionaryRef CTRunGetAttributes(CTRunRef run);
void CTRunGetGlyphs(CTRunRef run, CFRange range, CGGlyph buffer[]);
void CTRunGetPositions(CTRunRef run, CFRange range, CGPoint buffer[]);
void CTRunGetAdvances(CTRunRef run, CFRange range, CGSize buffer[]);
void CTRunGetStringIndices(CTRunRef run, CFRange range, CFIndex buffer[]);
extern const CFStringRef kCTFontAttributeName, kCTLigatureAttributeName, kCTLanguageAttributeName,
  kCTFontFamilyNameAttribute, kCTFontNameAttribute, kCTFontTraitsAttribute, kCTFontSymbolicTrait,
  kCTFontWeightTrait, kCTFontWidthTrait, kCTFontSlantTrait, kCTFontFeatureSettingsAttribute,
  kCTFontOpenTypeFeatureTag, kCTFontOpenTypeFeatureValue, kCTFontFeatureTypeIdentifierKey,
  kCTFontFeatureTypeSelectorsKey, kCTFontFeatureSelectorIdentifierKey;

CGColorSpaceRef CGColorSpaceCreateDeviceRGB(void);
void CGColorSpaceRelease(CGColorSpaceRef space);
CGContextRef CGBitmapContextCreate(void *data, size_t width, size_t height, size_t bitsPerComponent, size_t bytesPerRow, CGColorSpaceRef space, uint32_t bitmapInfo);
void CGContextRelease(CGContextRef c);
void CGContextSetRGBFillColor(CGContextRef c, CGFloat red, CGFloat green, CGFloat blue, CGFloat alpha);
void CGContextSetRGBStrokeColor(CGContextRef c, CGFloat red, CGFloat green, CGFloat blue, CGFloat alpha);
void CGContextSetTextDrawingMode(CGContextRef c, CGTextDrawingMode mode);
void CGContextSetLineWidth(CGContextRef c, CGFloat width);
void CGContextTranslateCTM(CGContextRef c, CGFloat tx, CGFloat ty);
void CGContextScaleCTM(CGContextRef c, CGFloat sx, CGFloat sy);
void CGContextSetAllowsAntialiasing(CGContextRef c, bool allowsAntialiasing);
void CGContextSetShouldAntialias(CGContextRef c, bool shouldAntialias);
void CGContextSetAllowsFontSmoothing(CGContextRef c, bool allowsFontSmoothing);
void CGContextSetShouldSmoothFonts(CGContextRef c, bool shouldSmoothFonts);
void CGContextSetAllowsFontSubpixelPositioning(CGContextRef c, bool v);
void CGContextSetShouldSubpixelPositionFonts(CGContextRef c, bool v);
void CGContextSetAllowsFontSubpixelQuantization(CGContextRef c, bool v);
void CGContextSetShouldSubpixelQuantizeFonts(CGContextRef c, bool v);
#endif
