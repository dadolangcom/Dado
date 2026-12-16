<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/unicode

Case mapping and the other CSS `text-transform` mappings (CSS Text 3 §2.1):
uppercase, lowercase (with Final_Sigma), capitalize, full-width, full-size-kana.
The mappings are Unicode's full, language-insensitive ones (SpecialCasing's
unconditional entries); language-specific tailorings (Turkish dotless i, …) are not done.

## Declarations

175 declarations, 115 public.

* `enum i32 CaseTransform: (None, Capitalize, Uppercase, Lowercase)` — The case part of CSS `text-transform`.
* `i32 simple_upper(i32 cp)` — Unicode's simple (one-to-one) uppercase mapping of `cp`.
* `i32 simple_lower(i32 cp)` — Unicode's simple (one-to-one) lowercase mapping of `cp`.
* `i32 simple_title(i32 cp)` — Unicode's simple (one-to-one) titlecase mapping of `cp`.
* `void append_upper(^ref []char8 out, i32 cp)` — Appends the full uppercase mapping of `cp` (one to three code points: "ß" is "SS").
* `void append_title(^ref []char8 out, i32 cp)` — Appends the full titlecase mapping of `cp` ("ß" is "Ss", "ǆ" is "ǅ").
* `void append_lower(^ref []char8 out, i32 cp)` — Appends the full lowercase mapping of `cp`, without context (U+03A3 is "σ"; see…
* `ref []char8 uppercase([]const char8 s)` — `s` in uppercase (full mappings: the result may be longer). The caller owns it.
* `ref []char8 lowercase([]const char8 s)` — `s` in lowercase (full mappings, with Final_Sigma: "ΌΣΟΣ" is "όσος"). The caller owns it.
* `ref []char8 capitalize([]const char8 s, bool continues_word = false)` — `s` with the first letter of each word titlecased and everything else unchanged (CSS…
* `i32 full_width(i32 cp)` — The fullwidth form of `cp` for `text-transform: full-width` (U+0020..U+007E and the…
* `i32 full_size_kana(i32 cp)` — The full-size kana for a small kana `cp` (`text-transform: full-size-kana`, CSS Text 3…
* `ref []char8 transform([]const char8 s, CaseTransform case_transform, bool to_full_width, bool to_full_size_kana, bool continues_word = false)` — Applies CSS `text-transform` to `s`: the case transform, then full-width and…
* `i32 next_grapheme_boundary([]const char8 s, i32 at)` — The byte offset of the first grapheme cluster boundary after `at`, which must itself be…
* `i32 grapheme_count([]const char8 s)` — How many extended grapheme clusters `s` holds.
* `ref []i32 grapheme_boundaries([]const char8 s)` — Every grapheme cluster boundary of `s`, in order: 0, ..., `#len(s)` (just 0 when s is…
* `enum u8 Break: (None, Allowed, Mandatory)` — A line break opportunity before a byte offset.
* `enum i32 WordBreak: (Normal, BreakAll, KeepAll, BreakWord)` — CSS `word-break`. BreakWord breaks like Normal here; its overflow-wrap part is layout's.
* `enum i32 LineBreakStrictness: (Auto, Loose, Normal, Strict, Anywhere)` — CSS `line-break`. Auto behaves as Normal.
* `type BreakOptions` — The CSS properties that tailor line breaking. The zero value is `normal` / `auto`.
* `ref []Break line_breaks([]const char8 s, BreakOptions opt)` — Break opportunities for `s`: a run of `#len(s) + 1` values, where element i says…
* `u32 props(i32 cp)` — Every property of `cp` this package uses, packed (see tables.dado's PROP_* layout).
* `i32 line_break_class(i32 cp)` — The Line_Break class of `cp` (an LB_* number) after LB1's resolution of AI, SG, XX…
* `i32 grapheme_break_class(i32 cp)` — The Grapheme_Cluster_Break value of `cp` (a GCB_* number).
* `bool is_extended_pictographic(i32 cp)` — Whether `cp` is Extended_Pictographic.
* `i32 indic_conjunct_break(i32 cp)` — The Indic_Conjunct_Break value of `cp` (an INCB_* number).
* `i32 category_group(i32 cp)` — The general category group of `cp`: GROUP_LETTER (L*), GROUP_MARK (M*),…
* `bool is_letter(i32 cp)` — Whether `cp` is a letter (general category L*).
* `bool is_number(i32 cp)` — Whether `cp` is a number (general category N*).
* `bool is_mark(i32 cp)` — Whether `cp` is a combining mark (general category M*).
* `bool is_cased(i32 cp)` — Whether `cp` is Cased (Unicode's derived property, used by Final_Sigma).
* `bool is_case_ignorable(i32 cp)` — Whether `cp` is Case_Ignorable (Unicode's derived property, used by Final_Sigma).
* `bool is_east_asian(i32 cp)` — Whether `cp` is East_Asian_Width F, W or H (UAX #14's $EastAsian). Approximation:
* `bool is_unassigned(i32 cp)` — Whether `cp` is unassigned (general category Cn) in Unicode 16.0.
* `bool is_initial_punctuation(i32 cp)` — Whether `cp` is an initial quotation mark (general category Pi).
* `bool is_final_punctuation(i32 cp)` — Whether `cp` is a final quotation mark (general category Pf).
* `const i32 LB_BK = 0` — Line_Break classes after LB1 (AI, SG, XX are AL; SA is AL or CM), as numbers.
* `const i32 LB_CR = 1` — Line_Break class CR.
* `const i32 LB_LF = 2` — Line_Break class LF.
* `const i32 LB_CM = 3` — Line_Break class CM.
* `const i32 LB_NL = 4` — Line_Break class NL.
* `const i32 LB_WJ = 5` — Line_Break class WJ.
* `const i32 LB_ZW = 6` — Line_Break class ZW.
* `const i32 LB_GL = 7` — Line_Break class GL.
* `const i32 LB_SP = 8` — Line_Break class SP.
* `const i32 LB_ZWJ = 9` — Line_Break class ZWJ.
* `const i32 LB_B2 = 10` — Line_Break class B2.
* `const i32 LB_BA = 11` — Line_Break class BA.
* `const i32 LB_BB = 12` — Line_Break class BB.
* `const i32 LB_HY = 13` — Line_Break class HY.
* `const i32 LB_CB = 14` — Line_Break class CB.
* `const i32 LB_CL = 15` — Line_Break class CL.
* `const i32 LB_CP = 16` — Line_Break class CP.
* `const i32 LB_EX = 17` — Line_Break class EX.
* `const i32 LB_IN = 18` — Line_Break class IN.
* `const i32 LB_NS = 19` — Line_Break class NS.
* `const i32 LB_OP = 20` — Line_Break class OP.
* `const i32 LB_QU = 21` — Line_Break class QU.
* `const i32 LB_IS = 22` — Line_Break class IS.
* `const i32 LB_NU = 23` — Line_Break class NU.
* `const i32 LB_PO = 24` — Line_Break class PO.
* `const i32 LB_PR = 25` — Line_Break class PR.
* `const i32 LB_SY = 26` — Line_Break class SY.
* `const i32 LB_AK = 27` — Line_Break class AK.
* `const i32 LB_AL = 28` — Line_Break class AL.
* `const i32 LB_AP = 29` — Line_Break class AP.
* `const i32 LB_AS = 30` — Line_Break class AS.
* `const i32 LB_CJ = 31` — Line_Break class CJ.
* `const i32 LB_EB = 32` — Line_Break class EB.
* `const i32 LB_EM = 33` — Line_Break class EM.
* `const i32 LB_H2 = 34` — Line_Break class H2.
* `const i32 LB_H3 = 35` — Line_Break class H3.
* `const i32 LB_HL = 36` — Line_Break class HL.
* `const i32 LB_ID = 37` — Line_Break class ID.
* `const i32 LB_JL = 38` — Line_Break class JL.
* `const i32 LB_JV = 39` — Line_Break class JV.
* `const i32 LB_JT = 40` — Line_Break class JT.
* `const i32 LB_RI = 41` — Line_Break class RI.
* `const i32 LB_VF = 42` — Line_Break class VF.
* `const i32 LB_VI = 43` — Line_Break class VI.
* `const i32 LB_COUNT = 44` — How many Line_Break classes there are.
* `const i32 GCB_OTHER = 0` — Grapheme_Cluster_Break values, as numbers.
* `const i32 GCB_CR = 1` — Grapheme_Cluster_Break value CR.
* `const i32 GCB_LF = 2` — Grapheme_Cluster_Break value LF.
* `const i32 GCB_CONTROL = 3` — Grapheme_Cluster_Break value Control.
* `const i32 GCB_EXTEND = 4` — Grapheme_Cluster_Break value Extend.
* `const i32 GCB_ZWJ = 5` — Grapheme_Cluster_Break value ZWJ.
* `const i32 GCB_RI = 6` — Grapheme_Cluster_Break value Regional_Indicator.
* `const i32 GCB_PREPEND = 7` — Grapheme_Cluster_Break value Prepend.
* `const i32 GCB_SPACING_MARK = 8` — Grapheme_Cluster_Break value SpacingMark.
* `const i32 GCB_L = 9` — Grapheme_Cluster_Break value L.
* `const i32 GCB_V = 10` — Grapheme_Cluster_Break value V.
* `const i32 GCB_T = 11` — Grapheme_Cluster_Break value T.
* `const i32 GCB_LV = 12` — Grapheme_Cluster_Break value LV.
* `const i32 GCB_LVT = 13` — Grapheme_Cluster_Break value LVT.
* `const i32 INCB_NONE = 0` — Indic_Conjunct_Break values, as numbers.
* `const i32 INCB_CONSONANT = 1` — Indic_Conjunct_Break Consonant.
* `const i32 INCB_EXTEND = 2` — Indic_Conjunct_Break Extend.
* `const i32 INCB_LINKER = 3` — Indic_Conjunct_Break Linker.
* `const i32 GROUP_OTHER = 0` — General category groups, as numbers.
* `const i32 GROUP_LETTER = 1` — General category group: letter.
* `const i32 GROUP_MARK = 2` — General category group: mark.
* `const i32 GROUP_NUMBER = 3` — General category group: number.
* `const i32 REPLACEMENT = 0xFFFD` — U+FFFD REPLACEMENT CHARACTER, what a malformed sequence decodes to.
* `type Decoded` — One decoded code point and how many bytes it took.
* `Decoded decode([]const char8 s, i32 at)` — Decodes the code point at byte `at` of `s`. Answers (cp, len); len is 0 only when `at`
* `Decoded decode_last([]const char8 s, i32 end)` — Decodes the code point that ends just before byte `end` (a backwards walk). Answers…
* `i32 next_cp([]const char8 s, i32 at)` — The byte offset of the code point after the one at `at` (at most `#len(s)`).
* `i32 prev_cp([]const char8 s, i32 at)` — The byte offset where the code point ending at `at` starts (at least 0).
* `i32 encoded_len(i32 cp)` — How many bytes `cp` takes in UTF-8: 1 to 4, or 3 for a value that is not a character…
* `void append_cp(^ref []char8 out, i32 cp)` — Appends `cp` to `out` as UTF-8. A value that is not a character (a surrogate, or past…
* `void append_text(^ref []char8 out, []const char8 s)` — Appends the bytes of `s` to `out`.
* `i32 cp_count([]const char8 s)` — How many code points `s` holds (a malformed byte counts as one).
* `ref []i32 decode_all([]const char8 s)` — Decodes all of `s` into code points (malformed bytes become U+FFFD).
* `bool is_css_whitespace(i32 cp)` — Whether `cp` is CSS document white space (CSS Text 3 §4: space, tab, line feed). CR…
