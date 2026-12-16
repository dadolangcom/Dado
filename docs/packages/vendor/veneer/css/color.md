<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/css/color

package color: CSS Color Module Level 4 `<color>` values. It parses every
Color 4 syntax from a `syntax.Stylesheet`'s tokens (hex, named colours,
`transparent`, `currentcolor`, system colours, `rgb()`/`rgba()`,
`hsl()`/`hsla()`, `hwb()`, `lab()`, `lch()`, `oklab()`, `oklch()` and
`color()` with every predefined space), keeps the authored space and
components, and converts to sRGB for rendering with Color 4's sample
conversion code and its CSS gamut-mapping algorithm (§13.2).

Reports: CSS0110 (not a `<color>`), CSS0302 (a Color 5 function or
relative colour, detected before any grammar error), IMP0001 (a math
function in a channel when the caller supplied no `MathParser`).

Math functions (`calc()` and the rest) live in css/values, which imports
this package; it plugs them in through the `MathParser` trait in `Options`.

## Declarations

109 declarations, 74 public.

* `type V3` — Three f64 components: a colour in some space.
* `type M3` — A 3×3 matrix, row-major.
* `const M3 LIN_SRGB_TO_XYZ = M3([506752.0 / 1228815.0, 87881.0 / 245763.0, 12673.0 / 70218.0, 87098.0 / 409605.0, 175762.0 / 245763.0, 12673.0 / 175545.0, 7918.0 / 409605.0, 87881.0 / 737289.0, 1001167.0 / 1053270.0])`
* `const M3 XYZ_TO_LIN_SRGB = M3([12831.0 / 3959.0, -329.0 / 214.0, -1974.0 / 3959.0, -851781.0 / 878810.0, 1648619.0 / 878810.0, 36519.0 / 878810.0, 705.0 / 12673.0, -2585.0 / 12673.0, 705.0 / 667.0])`
* `const M3 LIN_P3_TO_XYZ = M3([608311.0 / 1250200.0, 189793.0 / 714400.0, 198249.0 / 1000160.0, 35783.0 / 156275.0, 247089.0 / 357200.0, 198249.0 / 2500400.0, 0.0, 32229.0 / 714400.0, 5220557.0 / 5000800.0])`
* `const M3 LIN_PROPHOTO_TO_XYZ_D50 = M3([0.7977666449006423, 0.13518129740053308, 0.0313477341283922, 0.2880748288194013, 0.711835234241873, 0.00008993693872564, 0.0, 0.0, 0.8251046025104602])`
* `const M3 LIN_A98_TO_XYZ = M3([573536.0 / 994567.0, 263643.0 / 1420810.0, 187206.0 / 994567.0, 591459.0 / 1989134.0, 6239551.0 / 9945670.0, 374412.0 / 4972835.0, 53769.0 / 1989134.0, 351524.0 / 4972835.0, 4929758.0 / 4972835.0])`
* `const M3 LIN_2020_TO_XYZ = M3([63426534.0 / 99577255.0, 20160776.0 / 139408157.0, 47086771.0 / 278816314.0, 26158966.0 / 99577255.0, 472592308.0 / 697040785.0, 8267143.0 / 139408157.0, 0.0, 19567812.0 / 697040785.0, 295819943.0 / 278816314.0])`
* `const M3 D50_TO_D65 = M3([0.955473421488075, -0.02309845494876471, 0.06325924320057072, -0.0283697093338637, 1.0099953980813041, 0.021041441191917323, 0.012314014864481998, -0.020507649298898964, 1.330365926242124])` — Bradford chromatic adaptation.
* `const M3 D65_TO_D50 = M3([1.0479297925449969, 0.022946870601609652, -0.05019226628920524, 0.02962780877005599, 0.9904344267538799, -0.017073799063418826, -0.009243040646204504, 0.015055191490298152, 0.7518742814281371])`
* `const M3 XYZ_TO_LMS = M3([0.819022437996703, 0.3619062600528904, -0.1288737815209879, 0.0329836539323885, 0.9292868615863434, 0.0361446663506424, 0.0481771893596242, 0.2642395317527308, 0.6335478284694309])` — OKLab (the 2023 revision of the matrices).
* `const M3 LMS_TO_OKLAB = M3([0.210454268309314, 0.7936177747023054, -0.0040720430116193, 1.9779985324311684, -2.42859224204858, 0.450593709617411, 0.0259040424655478, 0.7827717124575296, -0.8086757660092787])`
* `const M3 OKLAB_TO_LMS = M3([1.0, 0.3963377773761749, 0.2158037573099136, 1.0, -0.1055613458156586, -0.0638541728258133, 1.0, -0.0894841775298119, -1.2914855480194092])`
* `const M3 LMS_TO_XYZ = M3([1.2268798758459243, -0.5578149944602171, 0.2813910456659647, -0.0405757452148008, 1.112286803280317, -0.0717110580655164, -0.0763729366746601, -0.4214933324022432, 1.5869240198367816])`
* `const f64 D50_X = 0.3457 / 0.3585` — The D50 white point, as XYZ.
* `const f64 D50_Z = (1.0 - 0.3457 - 0.3585) / 0.3585`
* `f64 srgb_to_linear(f64 v)` — sRGB (and display-p3) gamma-encoded → linear.
* `f64 srgb_from_linear(f64 v)` — sRGB (and display-p3) linear → gamma-encoded.
* `f64 normalize_hue(f64 h)` — Hue normalised to [0, 360): `none`/non-finite hues give 0.
* `V3 hsl_to_srgb(f64 hue, f64 sat, f64 light)` — `hsl()` (hue in degrees, saturation and lightness 0..100) → gamma-encoded sRGB 0..1.
* `V3 hwb_to_srgb(f64 hue, f64 white, f64 black)` — `hwb()` (hue in degrees, whiteness and blackness 0..100) → gamma-encoded sRGB 0..1.
* `V3 lab_to_xyz_d50(f64 l, f64 a, f64 b)` — CIE Lab (D50) → XYZ (D50).
* `V3 polar_to_rect(f64 l, f64 c, f64 h)` — Polar (L, C, h in degrees) → rectangular (L, a, b), for LCh and OKLCh.
* `V3 rect_to_polar(V3 lab)` — Rectangular (L, a, b) → polar (L, C, h in degrees [0, 360)).
* `V3 oklab_to_xyz(V3 lab)` — OKLab → XYZ (D65).
* `V3 xyz_to_oklab(V3 xyz)` — XYZ (D65) → OKLab.
* `V3 xyz_to_srgb(V3 xyz)` — XYZ (D65) → gamma-encoded sRGB, unbounded.
* `V3 srgb_to_xyz(V3 rgb)` — Gamma-encoded sRGB → XYZ (D65).
* `V3 srgb_to_oklab(V3 rgb)` — Gamma-encoded sRGB → OKLab.
* `V3 oklab_to_srgb(V3 lab)` — OKLab → gamma-encoded sRGB, unbounded.
* `V3 to_srgb_unbounded(Space space, f64 c0, f64 c1, f64 c2)` — A resolved colour's components (`none` read as 0) as gamma-encoded sRGB,…
* `const f64 GAMUT_JND = 0.02` — The just-noticeable difference and the binary search's precision.
* `const f64 GAMUT_EPSILON = 0.0001`
* `const f64 GAMUT_TOLERANCE = 0.000001` — How far outside 0..1 a channel may be and still count as in gamut…
* `bool in_srgb_gamut(V3 rgb)` — Whether every channel of `rgb` is in 0..1 (within `GAMUT_TOLERANCE`).
* `V3 clip_srgb(V3 rgb)` — Each channel clamped to 0..1 (NaN → 0).
* `f64 delta_eok(V3 a, V3 b)` — deltaEOK: the Euclidean distance in OKLab.
* `V3 gamut_map_oklch(V3 lch)` — Maps an OKLCh colour into the sRGB gamut with CSS gamut mapping (binary…
* `V3 gamut_map_srgb(V3 rgb)` — Gamma-encoded sRGB (possibly out of gamut) brought into the gamut: as it…
* `base.Color to_color(Space space, f64 c0, f64 c1, f64 c2, f64 alpha)` — The sRGB colour a resolved value renders with: converted from its space…
* `enum i32 Kind` — What `parse_color` found.
* `enum i32 Space` — The colour space (and syntax family) a resolved colour was written in.
* `enum i32 SystemColor` — The system colour keywords of Color 4 §6.2. The deprecated ones (§6.2.1)
* `const i32 SYSTEM_COLOR_COUNT = 19` — The number of `SystemColor` members.
* `const u8 NONE_C0 = 1` — Bits of `Value.none`: which components were written `none`.
* `const u8 NONE_C1 = 2`
* `const u8 NONE_C2 = 4`
* `const u8 NONE_ALPHA = 8`
* `type Value` — A parsed `<color>`.
* `void Value.free(^self)` — Frees `message`. Not needed under a document arena.
* `type MathRequest` — What a math function in a colour channel may resolve to. css/values's…
* `enum i32 MathUnit` — The type of a resolved math function.
* `type MathValue` — A resolved math function.
* `trait MathParser` — The hook css/values implements to resolve math functions (`calc()`,…
* `type Options` — How `parse_color` behaves.
* `type SystemTable` — The host's values for the system colours, indexed by `SystemColor`.
* `const [148][]const char8 NAMED = [ "aliceblue", "antiquewhite", "aqua", "aquamarine", "azure", "beige", "bisque", "black", "blanchedalmond", "blue", "blueviolet", "brown", "burlywood", "cadetblue", "chartreuse", "chocolate", "coral", "cornflowerblue", "cornsilk", "crimson", "cyan", "darkblue", "darkcyan", "darkgoldenrod", "darkgray", "darkgreen", "darkgrey", "darkkhaki", "darkmagenta", "darkolivegreen", "darkorange", "darkorchid", "darkred", "darksalmon", "darkseagreen", "darkslateblue", "darkslategray", "darkslategrey", "darkturquoise", "darkviolet", "deeppink", "deepskyblue", "dimgray", "dimgrey", "dodgerblue", "firebrick", "floralwhite", "forestgreen", "fuchsia", "gainsboro", "ghostwhite", "gold", "goldenrod", "gray", "green", "greenyellow", "grey", "honeydew", "hotpink", "indianred", "indigo", "ivory", "khaki", "lavender", "lavenderblush", "lawngreen", "lemonchiffon", "lightblue", "lightcoral", "lightcyan", "lightgoldenrodyellow", "lightgray", "lightgreen", "lightgrey", "lightpink", "lightsalmon", "lightseagreen", "lightskyblue", "lightslategray", "lightslategrey", "lightsteelblue", "lightyellow", "lime", "limegreen", "linen", "magenta", "maroon", "mediumaquamarine", "mediumblue", "mediumorchid", "mediumpurple", "mediumseagreen", "mediumslateblue", "mediumspringgreen", "mediumturquoise", "mediumvioletred", "midnightblue", "mintcream", "mistyrose", "moccasin", "navajowhite", "navy", "oldlace", "olive", "olivedrab", "orange", "orangered", "orchid", "palegoldenrod", "palegreen", "paleturquoise", "palevioletred", "papayawhip", "peachpuff", "peru", "pink", "plum", "powderblue", "purple", "rebeccapurple", "red", "rosybrown", "royalblue", "saddlebrown", "salmon", "sandybrown", "seagreen", "seashell", "sienna", "silver", "skyblue", "slateblue", "slategray", "slategrey", "snow", "springgreen", "steelblue", "tan", "teal", "thistle", "tomato", "turquoise", "violet", "wheat", "white", "whitesmoke", "yellow", "yellowgreen", ]` — The 148 named colours of Color 4 §6.1, in alphabetical order; `NAMED_RGB`
* `const [148]u32 NAMED_RGB = [ 0xf0f8ff, 0xfaebd7, 0x00ffff, 0x7fffd4, 0xf0ffff, 0xf5f5dc, 0xffe4c4, 0x000000, 0xffebcd, 0x0000ff, 0x8a2be2, 0xa52a2a, 0xdeb887, 0x5f9ea0, 0x7fff00, 0xd2691e, 0xff7f50, 0x6495ed, 0xfff8dc, 0xdc143c, 0x00ffff, 0x00008b, 0x008b8b, 0xb8860b, 0xa9a9a9, 0x006400, 0xa9a9a9, 0xbdb76b, 0x8b008b, 0x556b2f, 0xff8c00, 0x9932cc, 0x8b0000, 0xe9967a, 0x8fbc8f, 0x483d8b, 0x2f4f4f, 0x2f4f4f, 0x00ced1, 0x9400d3, 0xff1493, 0x00bfff, 0x696969, 0x696969, 0x1e90ff, 0xb22222, 0xfffaf0, 0x228b22, 0xff00ff, 0xdcdcdc, 0xf8f8ff, 0xffd700, 0xdaa520, 0x808080, 0x008000, 0xadff2f, 0x808080, 0xf0fff0, 0xff69b4, 0xcd5c5c, 0x4b0082, 0xfffff0, 0xf0e68c, 0xe6e6fa, 0xfff0f5, 0x7cfc00, 0xfffacd, 0xadd8e6, 0xf08080, 0xe0ffff, 0xfafad2, 0xd3d3d3, 0x90ee90, 0xd3d3d3, 0xffb6c1, 0xffa07a, 0x20b2aa, 0x87cefa, 0x778899, 0x778899, 0xb0c4de, 0xffffe0, 0x00ff00, 0x32cd32, 0xfaf0e6, 0xff00ff, 0x800000, 0x66cdaa, 0x0000cd, 0xba55d3, 0x9370db, 0x3cb371, 0x7b68ee, 0x00fa9a, 0x48d1cc, 0xc71585, 0x191970, 0xf5fffa, 0xffe4e1, 0xffe4b5, 0xffdead, 0x000080, 0xfdf5e6, 0x808000, 0x6b8e23, 0xffa500, 0xff4500, 0xda70d6, 0xeee8aa, 0x98fb98, 0xafeeee, 0xdb7093, 0xffefd5, 0xffdab9, 0xcd853f, 0xffc0cb, 0xdda0dd, 0xb0e0e6, 0x800080, 0x663399, 0xff0000, 0xbc8f8f, 0x4169e1, 0x8b4513, 0xfa8072, 0xf4a460, 0x2e8b57, 0xfff5ee, 0xa0522d, 0xc0c0c0, 0x87ceeb, 0x6a5acd, 0x708090, 0x708090, 0xfffafa, 0x00ff7f, 0x4682b4, 0xd2b48c, 0x008080, 0xd8bfd8, 0xff6347, 0x40e0d0, 0xee82ee, 0xf5deb3, 0xffffff, 0xf5f5f5, 0xffff00, 0x9acd32, ]` — The sRGB value (0xRRGGBB) of each `NAMED` colour.
* `const [10][]const char8 COLOR_FUNCTIONS = ["rgb", "rgba", "hsl", "hsla", "hwb", "lab", "lch", "oklab", "oklch", "color"]` — The Color 4 colour functions.
* `const [9][]const char8 COLOR_SPACES = ["srgb", "srgb-linear", "display-p3", "a98-rgb", "prophoto-rgb", "rec2020", "xyz", "xyz-d50", "xyz-d65"]` — The predefined colour spaces of `color()` (Color 4 §10).
* `const [21][]const char8 MATH_FUNCTIONS = ["calc", "min", "max", "clamp", "round", "mod", "rem", "sin", "cos", "tan", "asin", "acos", "atan", "atan2", "pow", "sqrt", "hypot", "log", "exp", "abs", "sign"]` — The math functions of Values 4 (§10), which css/values resolves.
* `type Color5Function` — A colour function of Color 5 (or later), out of the subset, with its…
* `const [5]Color5Function COLOR5_FUNCTIONS = [ Color5Function("color-mix", "color-mix"), Color5Function("light-dark", "light-dark"), Color5Function("contrast-color", "contrast-color"), Color5Function("color-contrast", "contrast-color"), Color5Function("device-cmyk", "-"), ]` — The Color 5 functions Veneer recognises and reports as CSS0302.
* `bool is_math_function([]const char8 name)` — Whether `name` is a Values 4 math function (`calc`, `min`, …), ASCII…
* `bool could_be_color(^syntax.Stylesheet s, i32 i)` — Whether the component value at token `i` could start a `<color>`: a hash,…
* `Value parse_color(^syntax.Stylesheet s, i32 at, i32 end, ^Options o, ^diag.List l)` — Parses the `<color>` that starts at the first non-whitespace token at or…
* `Value parse_color_range(^syntax.Stylesheet s, syntax.Range r, ^Options o, ^diag.List l)` — Parses a whole token range as one `<color>`: like `parse_color`, and…
* `type SystemKeyword` — One system colour keyword (Color 4 §6.2) and the colour it means; a…
* `const [42]SystemKeyword SYSTEM_KEYWORDS = [ SystemKeyword("AccentColor", SystemColor.AccentColor, false), SystemKeyword("AccentColorText", SystemColor.AccentColorText, false), SystemKeyword("ActiveText", SystemColor.ActiveText, false), SystemKeyword("ButtonBorder", SystemColor.ButtonBorder, false), SystemKeyword("ButtonFace", SystemColor.ButtonFace, false), SystemKeyword("ButtonText", SystemColor.ButtonText, false), SystemKeyword("Canvas", SystemColor.Canvas, false), SystemKeyword("CanvasText", SystemColor.CanvasText, false), SystemKeyword("Field", SystemColor.Field, false), SystemKeyword("FieldText", SystemColor.FieldText, false), SystemKeyword("GrayText", SystemColor.GrayText, false), SystemKeyword("Highlight", SystemColor.Highlight, false), SystemKeyword("HighlightText", SystemColor.HighlightText, false), SystemKeyword("LinkText", SystemColor.LinkText, false), SystemKeyword("Mark", SystemColor.Mark, false), SystemKeyword("MarkText", SystemColor.MarkText, false), SystemKeyword("SelectedItem", SystemColor.SelectedItem, false), SystemKeyword("SelectedItemText", SystemColor.SelectedItemText, false), SystemKeyword("VisitedText", SystemColor.VisitedText, false), SystemKeyword("ActiveBorder", SystemColor.ButtonBorder, true), SystemKeyword("ActiveCaption", SystemColor.Canvas, true), SystemKeyword("AppWorkspace", SystemColor.Canvas, true), SystemKeyword("Background", SystemColor.Canvas, true), SystemKeyword("ButtonHighlight", SystemColor.ButtonFace, true), SystemKeyword("ButtonShadow", SystemColor.ButtonFace, true), SystemKeyword("CaptionText", SystemColor.CanvasText, true), SystemKeyword("InactiveBorder", SystemColor.ButtonBorder, true), SystemKeyword("InactiveCaption", SystemColor.Canvas, true), SystemKeyword("InactiveCaptionText", SystemColor.GrayText, true), SystemKeyword("InfoBackground", SystemColor.Canvas, true), SystemKeyword("InfoText", SystemColor.CanvasText, true), SystemKeyword("Menu", SystemColor.Canvas, true), SystemKeyword("MenuText", SystemColor.CanvasText, true), SystemKeyword("Scrollbar", SystemColor.Canvas, true), SystemKeyword("ThreeDDarkShadow", SystemColor.ButtonBorder, true), SystemKeyword("ThreeDFace", SystemColor.ButtonFace, true), SystemKeyword("ThreeDHighlight", SystemColor.ButtonBorder, true), SystemKeyword("ThreeDLightShadow", SystemColor.ButtonBorder, true), SystemKeyword("ThreeDShadow", SystemColor.ButtonBorder, true), SystemKeyword("Window", SystemColor.Canvas, true), SystemKeyword("WindowFrame", SystemColor.ButtonBorder, true), SystemKeyword("WindowText", SystemColor.CanvasText, true), ]` — Every system colour keyword: the 19 current ones, then the 23 deprecated…
* `i32 find_system_keyword([]const char8 name)` — The index in `SYSTEM_KEYWORDS` of the keyword `name` (ASCII…
* `[]const char8 system_name(SystemColor c)` — The keyword's canonical spelling: "CanvasText".
* `SystemTable default_system_table()` — Veneer's default values for the system colours: a light colour scheme,…
* `base.Color resolve_system(SystemColor c, ^SystemTable table)` — The value of system colour `c` in `table`.
* `base.Color resolve(^Value v, base.Color current, ^SystemTable table)` — The colour a parsed value paints with: `rgb` for a resolved colour, the…
