#!/usr/bin/env python3
"""Generate css/props/table.dado: the CSS property registry.

Run from the project root (or anywhere):  python3 -I css/props/gen/gen.py

Inputs (all in third_party/data/):
  properties.json             mdn-data: every CSS property (syntax, initial, inherited, ...)
  known-css-properties.json   every property name known anywhere (incl. vendor prefixes)

The subset itself is *data in this file* (IN_LONGHANDS, IN_SHORTHANDS, ALIASES), copied
from SUBSET.md's "Properties" section (plus `display` from "Layout modes"). Every other
property name is classified as Out by OUT_RULES, each tagged "by design" or "for now",
with a SUBSET.md group and a workaround key that diag/ maps to help text.

The generator fails (exit 1) when a name mdn-data knows is left unclassified, when a
standard/experimental mdn property falls through to the catch-all rule, or when a
shorthand names a longhand that is not in the subset.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
DATA = os.path.join(ROOT, "third_party", "data")
OUT = os.path.normpath(os.path.join(HERE, "..", "table.dado"))

MDN = json.load(open(os.path.join(DATA, "properties.json")))
KNOWN = json.load(open(os.path.join(DATA, "known-css-properties.json")))["properties"]

# ---------------------------------------------------------------------------
# The subset: longhands.  SUBSET.md § "Properties" (sub-sections named in the
# comments), plus `display` (SUBSET.md § "Layout modes", rule 3: the property is
# in; its values are gated by layout mode in css/values).
# Order here is the PropId order (longhands are dense, 0..LONGHAND_COUNT-1).
# ---------------------------------------------------------------------------
SIDES = ["top", "right", "bottom", "left"]
IN_LONGHANDS = (
    # § Layout modes (rule 3)
    ["display"]
    # § Box model and sizing: Box Model 3, Sizing 3
    + ["margin-" + s for s in SIDES]
    + ["margin-block-start", "margin-block-end", "margin-inline-start", "margin-inline-end"]
    + ["padding-" + s for s in SIDES]
    + ["padding-block-start", "padding-block-end", "padding-inline-start", "padding-inline-end"]
    + ["width", "height", "min-width", "min-height", "max-width", "max-height",
       "block-size", "inline-size", "min-block-size", "max-block-size",
       "min-inline-size", "max-inline-size", "box-sizing"]
    # § Borders and backgrounds: Backgrounds and Borders 3
    + ["border-%s-%s" % (s, f) for s in SIDES for f in ("width", "style", "color")]
    + ["border-%s-%s-%s" % (a, e, f) for a in ("block", "inline") for e in ("start", "end")
       for f in ("width", "style", "color")]
    + ["background-color", "background-image", "background-position-x", "background-position-y",
       "background-size", "background-repeat", "background-attachment", "background-origin",
       "background-clip"]
    + ["outline-width", "outline-style", "outline-color", "outline-offset"]
    # § Colour and visibility
    + ["color", "opacity", "visibility"]
    # § Text and fonts: Fonts 4, Text 3, Text Decoration 3 (+2 from level 4)
    + ["font-family", "font-size", "font-weight", "font-style", "font-stretch", "font-variant-caps",
       "line-height", "vertical-align",
       "text-align-all", "text-align-last", "text-justify", "text-indent", "text-transform",
       "white-space", "tab-size", "word-break", "line-break", "overflow-wrap", "hyphens",
       "letter-spacing", "word-spacing", "hanging-punctuation", "text-overflow",
       "text-decoration-line", "text-decoration-style", "text-decoration-color",
       "text-decoration-thickness", "text-underline-position", "text-underline-offset"]
    # § Flex and alignment: Flexbox 1, Box Alignment 3
    + ["flex-grow", "flex-shrink", "flex-basis", "flex-direction", "flex-wrap", "order",
       "justify-content", "align-content", "align-items", "align-self", "justify-items",
       "justify-self", "row-gap", "column-gap"]
    # § Positioning: Position 3
    + ["position", "top", "right", "bottom", "left",
       "inset-block-start", "inset-block-end", "inset-inline-start", "inset-inline-end", "z-index"]
    # § Overflow: Overflow 3
    + ["overflow-x", "overflow-y", "overflow-block", "overflow-inline", "overflow-clip-margin",
       "scrollbar-gutter"]
    # § Lists, counters, generated content
    + ["list-style-type", "list-style-position", "list-style-image",
       "counter-reset", "counter-increment", "counter-set", "content", "quotes"]
    # § Interaction: UI 4 and friends (in, no visible effect). Appended after the
    # original longhands so existing PropId names keep their meaning (added later).
    # `caret` (shorthand) stays out: caret-shape and caret-animation are not in (rule 4).
    + ["cursor", "pointer-events", "user-select", "touch-action", "caret-color", "resize",
       "scroll-behavior", "accent-color"]
    # § Borders and backgrounds (added later, appended): border-radius longhands
    # (physical, then logical) and box-shadow.
    + ["border-top-left-radius", "border-top-right-radius", "border-bottom-right-radius",
       "border-bottom-left-radius", "border-start-start-radius", "border-start-end-radius",
       "border-end-start-radius", "border-end-end-radius", "box-shadow"]
    # § Interaction (added later, appended): `appearance` (UI 4 §7.2; FORMS.md).
    + ["appearance"]
    # § Images and replaced elements (added later, appended): Sizing 4's
    # `aspect-ratio`, Images 3's `object-fit` and `object-position`.
    + ["aspect-ratio", "object-fit", "object-position"]
    # § Transforms and § Animation (added later, appended).
    + ["transform", "transform-origin", "transform-box", "translate", "rotate", "scale",
       "transition-property", "transition-duration", "transition-timing-function",
       "transition-delay", "transition-behavior",
       "animation-name", "animation-duration", "animation-timing-function", "animation-delay",
       "animation-iteration-count", "animation-direction", "animation-fill-mode",
       "animation-play-state"]
    # § Tables (added later, appended): CSS 2.1 §17.
    + ["border-collapse", "border-spacing", "caption-side", "empty-cells", "table-layout"]
    # § Layout modes: Grid (added later, appended).
    + ["grid-template-columns", "grid-template-rows", "grid-template-areas",
       "grid-auto-columns", "grid-auto-rows", "grid-auto-flow",
       "grid-row-start", "grid-row-end", "grid-column-start", "grid-column-end"]
)


def sides(fmt):
    return [fmt % s for s in SIDES]


def bl(axis, f=None):
    # border-{block,inline}-{start,end}[-f]
    if f:
        return ["border-%s-start-%s" % (axis, f), "border-%s-end-%s" % (axis, f)]
    return ["border-%s-%s-%s" % (axis, e, g) for g in ("width", "style", "color") for e in ("start", "end")]


# Shorthands: name -> (set longhands in canonical order, reset-only longhands by name).
# Canonical order follows the spec grammar / CSSOM serialisation order (mdn's
# `initial` arrays are sometimes alphabetical, e.g. margin, so they are not used
# for order; they are cross-checked for membership below).
IN_SHORTHANDS = {
    # § Box model and sizing
    "margin": (sides("margin-%s"), []),
    "margin-block": (["margin-block-start", "margin-block-end"], []),
    "margin-inline": (["margin-inline-start", "margin-inline-end"], []),
    "padding": (sides("padding-%s"), []),
    "padding-block": (["padding-block-start", "padding-block-end"], []),
    "padding-inline": (["padding-inline-start", "padding-inline-end"], []),
    # § Borders and backgrounds. `border` also resets border-image-* (out; rule 4).
    "border": (sides("border-%s-width") + sides("border-%s-style") + sides("border-%s-color"),
               ["border-image-source", "border-image-slice", "border-image-width",
                "border-image-outset", "border-image-repeat"]),
    "border-top": (["border-top-width", "border-top-style", "border-top-color"], []),
    "border-right": (["border-right-width", "border-right-style", "border-right-color"], []),
    "border-bottom": (["border-bottom-width", "border-bottom-style", "border-bottom-color"], []),
    "border-left": (["border-left-width", "border-left-style", "border-left-color"], []),
    "border-width": (sides("border-%s-width"), []),
    "border-style": (sides("border-%s-style"), []),
    "border-color": (sides("border-%s-color"), []),
    "border-block": (bl("block"), []),
    "border-inline": (bl("inline"), []),
    "border-block-start": (["border-block-start-width", "border-block-start-style", "border-block-start-color"], []),
    "border-block-end": (["border-block-end-width", "border-block-end-style", "border-block-end-color"], []),
    "border-inline-start": (["border-inline-start-width", "border-inline-start-style", "border-inline-start-color"], []),
    "border-inline-end": (["border-inline-end-width", "border-inline-end-style", "border-inline-end-color"], []),
    "border-block-width": (bl("block", "width"), []),
    "border-block-style": (bl("block", "style"), []),
    "border-block-color": (bl("block", "color"), []),
    "border-inline-width": (bl("inline", "width"), []),
    "border-inline-style": (bl("inline", "style"), []),
    "border-inline-color": (bl("inline", "color"), []),
    "background": (["background-image", "background-position-x", "background-position-y",
                    "background-size", "background-repeat", "background-attachment",
                    "background-origin", "background-clip", "background-color"], []),
    "background-position": (["background-position-x", "background-position-y"], []),
    "outline": (["outline-width", "outline-style", "outline-color"], []),
    "border-radius": (["border-top-left-radius", "border-top-right-radius",
                       "border-bottom-right-radius", "border-bottom-left-radius"], []),
    # § Text and fonts. `font` sets 7 longhands (font-variant-css2 sets font-variant-caps,
    # font-width-css3 sets font-stretch) and resets the rest (Fonts 4 §font), all out.
    "font": (["font-style", "font-variant-caps", "font-weight", "font-stretch", "font-size",
              "line-height", "font-family"],
             ["font-variant-ligatures", "font-variant-numeric", "font-variant-east-asian",
              "font-variant-alternates", "font-variant-position", "font-variant-emoji",
              "font-size-adjust", "font-kerning", "font-feature-settings",
              "font-variation-settings", "font-optical-sizing", "font-language-override"]),
    # Text 4 model (SUBSET.md lists text-align-all, which exists only as text-align's longhand).
    "text-align": (["text-align-all", "text-align-last"], []),
    # Text Decoration 4 grammar includes thickness (SUBSET.md takes thickness from level 4).
    "text-decoration": (["text-decoration-line", "text-decoration-thickness",
                         "text-decoration-style", "text-decoration-color"], []),
    # § Flex and alignment
    "flex": (["flex-grow", "flex-shrink", "flex-basis"], []),
    "flex-flow": (["flex-direction", "flex-wrap"], []),
    "place-content": (["align-content", "justify-content"], []),
    "place-items": (["align-items", "justify-items"], []),
    "place-self": (["align-self", "justify-self"], []),
    "gap": (["row-gap", "column-gap"], []),
    # § Layout modes: Grid. `grid` does not reset the
    # gutters (Grid 2 §7.8, as Chrome; mdn-data still lists them).
    "grid-template": (["grid-template-rows", "grid-template-columns", "grid-template-areas"], []),
    "grid": (["grid-template-rows", "grid-template-columns", "grid-template-areas",
              "grid-auto-rows", "grid-auto-columns", "grid-auto-flow"], []),
    "grid-row": (["grid-row-start", "grid-row-end"], []),
    "grid-column": (["grid-column-start", "grid-column-end"], []),
    "grid-area": (["grid-row-start", "grid-column-start", "grid-row-end", "grid-column-end"], []),
    # § Positioning
    "inset": (sides("%s"), []),
    "inset-block": (["inset-block-start", "inset-block-end"], []),
    "inset-inline": (["inset-inline-start", "inset-inline-end"], []),
    # § Overflow
    "overflow": (["overflow-x", "overflow-y"], []),
    # § Lists
    "list-style": (["list-style-position", "list-style-image", "list-style-type"], []),
    # § Animation. `animation` also resets animation-timeline (out; rule 4).
    "transition": (["transition-property", "transition-duration", "transition-timing-function",
                    "transition-delay", "transition-behavior"], []),
    "animation": (["animation-duration", "animation-timing-function", "animation-delay",
                   "animation-iteration-count", "animation-direction", "animation-fill-mode",
                   "animation-play-state", "animation-name"], ["animation-timeline"]),
}
# `all` (§ Cascade and variables) is appended last; its longhands are every
# in-subset longhand (direction and unicode-bidi are excluded by Cascade 5, and
# are out anyway). Out longhands it resets are not listed.

# Legacy name aliases (spec-defined) of in-subset properties: alias -> target.
ALIASES = {
    "word-wrap": "overflow-wrap",          # Text 3 §overflow-wrap: legacy name alias
    "font-width": "font-stretch",          # Fonts 4 renames font-stretch to font-width; we key on font-stretch
    "grid-gap": "gap",                     # Box Alignment 3 §8.4 legacy gap aliases
    "grid-row-gap": "row-gap",
    "grid-column-gap": "column-gap",
}

# Physical mapping for horizontal-tb + ltr (SUBSET.md § Layout modes, "Writing mode").
def logical_to_physical(name):
    m = {"block-start": "top", "block-end": "bottom", "inline-start": "left", "inline-end": "right"}
    for pre in ("margin", "padding", "inset"):
        for k, v in m.items():
            if name == "%s-%s" % (pre, k):
                return v if pre == "inset" else "%s-%s" % (pre, v)
    mm = re.fullmatch(r"border-(block|inline)-(start|end)-(width|style|color)", name)
    if mm:
        return "border-%s-%s" % (m["%s-%s" % (mm.group(1), mm.group(2))], mm.group(3))
    corners = {"border-start-start-radius": "border-top-left-radius",
               "border-start-end-radius": "border-top-right-radius",
               "border-end-start-radius": "border-bottom-left-radius",
               "border-end-end-radius": "border-bottom-right-radius"}
    if name in corners:
        return corners[name]
    sizes = {"block-size": "height", "inline-size": "width", "min-block-size": "min-height",
             "max-block-size": "max-height", "min-inline-size": "min-width",
             "max-inline-size": "max-width", "overflow-block": "overflow-y",
             "overflow-inline": "overflow-x"}
    return sizes.get(name)


# Initial values where mdn-data's `initial` is not CSS text, or is wrong for the
# spec level SUBSET.md names.  name -> (css text, why).
INITIAL_OVERRIDES = {
    "font-family": ("serif", "mdn: dependsOnUserAgent. Fonts 4 leaves it to the UA; browsers' default is the serif generic"),
    "quotes": ("auto", "mdn: dependsOnUserAgent. Generated Content 3 initial is `auto` (language-appropriate quotes)"),
    "text-align-all": ("start", "missing from mdn-data; Text 4 initial"),
    "overflow-block": ("visible", "mdn says `auto`; Overflow 3 initial is `visible` (same as overflow-x/-y)"),
    "overflow-inline": ("visible", "mdn says `auto`; Overflow 3 initial is `visible`"),
    "min-block-size": ("auto", "mdn says `0`; Sizing 3 initial is `auto`, same as min-height"),
    "min-inline-size": ("auto", "mdn says `0`; Sizing 3 initial is `auto`, same as min-width"),
}

# Percentage bases: mdn `percentages` string -> Percent enum member.
PERCENT_MAP = {
    "no": "None",
    "referToWidthOfContainingBlock": "ContainingBlockWidth",
    "logicalWidthOfContainingBlock": "ContainingBlockWidth",
    "inlineSizeOfContainingBlock": "ContainingBlockWidth",
    "referToContainingBlockHeight": "ContainingBlockHeight",
    "regardingHeightOfGeneratedBoxContainingBlockPercentagesRelativeToContainingBlock": "ContainingBlockHeight",
    "regardingHeightOfGeneratedBoxContainingBlockPercentages0": "ContainingBlockHeight",
    "regardingHeightOfGeneratedBoxContainingBlockPercentagesNone": "ContainingBlockHeight",
    "logicalHeightOfContainingBlock": "ContainingBlockHeight",
    "blockSizeOfContainingBlock": "ContainingBlockHeight",
    "referToParentElementsFontSize": "ParentFontSize",
    "referToElementFontSize": "ElementFontSize",
    "referToFlexContainersInnerMainSize": "FlexContainerInnerMainSize",
    "referToDimensionOfContentArea": "ContentBox",
    "referToWidthOfBackgroundPositioningAreaMinusBackgroundImageWidth": "PositioningAreaMinusImage",
    "referToHeightOfBackgroundPositioningAreaMinusBackgroundImageHeight": "PositioningAreaMinusImage",
    "relativeToBackgroundPositioningArea": "PositioningArea",
    "mapToRange0To1": "MapToNumber",
    "referToDimensionOfBorderBox": "BorderBox",
    "referToSizeOfBoundingBox": "ReferenceBox",
}
PERCENT_DOCS = [
    ("None", "percentages are not allowed (or the property has no single basis: a shorthand)"),
    ("ContainingBlockWidth", "the containing block's width (inline size in horizontal-tb)"),
    ("ContainingBlockHeight", "the containing block's height; an indefinite height makes height `auto`, min-height `0`, max-height `none`, top/bottom `auto`"),
    ("ParentFontSize", "the parent element's font size"),
    ("ElementFontSize", "the element's own font size (1em)"),
    ("LineHeight", "the element's own line-height (vertical-align)"),
    ("FlexContainerInnerMainSize", "the flex container's inner main size"),
    ("ContentBox", "the element's content box in the gap's axis (row-gap: height, column-gap: width)"),
    ("PositioningArea", "the background positioning area"),
    ("PositioningAreaMinusImage", "the background positioning area minus the image size, in the same axis"),
    ("MapToNumber", "a percentage is the number p/100 (opacity)"),
    ("BorderBox", "the border box's dimension in the same axis (border-*-radius: width for the horizontal radius, height for the vertical)"),
    ("ReferenceBox", "the transform reference box's dimension in the same axis (transform-box; translate, transform-origin)"),
]
PERCENT_OVERRIDES = {
    "vertical-align": ("LineHeight", "mdn says `no`; CSS 2.1 §10.8.1: refers to the element's line-height"),
    "word-spacing": ("None", "mdn says referToWidthOfAffectedGlyph; Text 3 grammar is `normal | <length>`"),
    "text-align-all": ("None", "missing from mdn-data"),
    "object-position": ("PositioningAreaMinusImage", "Images 3 §5.5: as background-position, the content box minus the object's concrete size"),
}

# Applies-to overrides (mdn's `asLonghands` / `sameAs...`, or missing).
APPLIES_OVERRIDES = {
    "vertical-align": ("inlineLevelAndTableCellElements", "mdn says asLonghands (Inline 3 shorthand); CSS 2.1 §10.8"),
    "text-align-all": ("blockContainers", "missing from mdn-data; Text 4"),
}

# ---------------------------------------------------------------------------
# Out: every other property.  Rules are tried in order; first match wins.
# (regex, by_design, group, workaround key).  Groups follow SUBSET.md sections
# (and add sections for families SUBSET.md does not name).  Workaround keys are
# looked up by diag/'s catalogue; "" means no specific workaround.
# ---------------------------------------------------------------------------
GROUPS = [
    ("Layout", "§ Layout modes: grid, floats, table, multi-column, ruby, regions"),
    ("WritingMode", "§ Layout modes, Writing mode: bidi and vertical text"),
    ("BoxModel", "§ Box model and sizing"),
    ("BordersBackgrounds", "§ Borders and backgrounds"),
    ("Colour", "§ Colour and visibility"),
    ("TextFonts", "§ Text and fonts"),
    ("FlexAlign", "§ Flex and alignment"),
    ("Positioning", "§ Positioning (anchor positioning)"),
    ("Overflow", "§ Overflow"),
    ("Lists", "§ Lists, counters, generated content"),
    ("Effects", "filters, masks, clipping, blending (not named in SUBSET.md)"),
    ("Transforms", "transforms and motion paths (not named in SUBSET.md)"),
    ("Animation", "animations, transitions, timelines, view transitions: out by design"),
    ("Interaction", "cursor, pointer, selection, caret, scrolling behaviour: out by design"),
    ("Paged", "fragmentation and paged media: out by design"),
    ("Speech", "aural/speech properties: out by design"),
    ("Replaced", "replaced elements and form controls (§ HTML: out for now)"),
    ("Containment", "containment and container queries (@container is out)"),
    ("Svg", "SVG presentation properties (<svg> is out for now)"),
    ("Math", "MathML properties (<math> is out for now)"),
    ("Legacy", "nonstandard, obsolete or draft-only names"),
]
D, N = True, False
OUT_RULES = [
    # --- out by design --------------------------------------------------------
    # (In-subset names never reach these rules, so the Interaction patterns below
    # only catch what SUBSET.md's "Interaction" section leaves out: caret, caret-shape, ...)
    (r"animation-(composition|range(-.*)?|timeline|trigger.*)", D, "Animation", "animation"),
    (r"transition-.*", D, "Animation", "transition"),
    (r"(scroll|view)-timeline(-.*)?|timeline-.*|animation-trigger.*|trigger-scope", D, "Animation", "animation"),
    (r"view-transition-.*|interpolate-size|will-change|overlay", D, "Animation", ""),
    (r"cursor|pointer-events|user-select|resize|caret(-.*)?|touch-action|interactivity|interest-delay(-.*)?|ime-mode|window-drag|app-region", D, "Interaction", ""),
    (r"scroll-(behavior|snap.*|margin.*|padding.*|initial-target|marker-group|target-group|axis-lock|start-target)", D, "Interaction", ""),
    (r"overscroll-behavior(-.*)?|overflow-anchor|nav-.*|spatial-navigation-.*|behavior|accelerator|pen-action|input-format|input-security", D, "Interaction", ""),
    (r"reading-flow|reading-order", D, "Interaction", ""),
    (r"break-(before|after|inside)|page-break-.*|page|orphans|widows|margin-break|bookmark-.*|footnote-.*|string-set|running|print-color-adjust|color-adjust|epub-.*|page-orientation", D, "Paged", ""),
    (r"speak(-.*)?|voice-.*|cue(-.*)?|pause(-.*)?|rest(-.*)?|azimuth|elevation|pitch(-range)?|richness|stress|volume|speech-rate|play-during|audio-level", D, "Speech", ""),
    (r"link-parameters", D, "Replaced", ""),
    # --- out for now: layout modes ----------------------------------------------
    (r"grid(-.*)?|masonry-.*|align-tracks|justify-tracks|item-.*|layout-grid.*|line-grid|snap-height", N, "Layout", "grid"),
    (r"float(-.*)?|clear|shape-(outside|margin|image-threshold|inside)|wrap-(flow|through|before|after|inside)|initial-letter(-.*)?", N, "Layout", "float"),
    (r"columns|column-(count|fill|height|rule.*|span|width|wrap|progression)", N, "Layout", "multicol"),
    (r"ruby-.*", N, "Layout", "ruby"),
    (r"flow-(into|from)|region-fragment|continue|flow", N, "Layout", ""),
    (r"writing-mode|direction|unicode-bidi|text-orientation|text-combine-upright|glyph-orientation-.*|block-progression|layout-flow", N, "WritingMode", "bidi"),
    # --- out for now: by SUBSET.md section ------------------------------------------
    (r"margin-trim|box-decoration-break|zoom|box-snap|inline-sizing|min-intrinsic-sizing|block-step(-.*)?|contain-intrinsic-.*", N, "BoxModel", ""),
    (r"corner(-.*)?-shape|border-shape", N, "BordersBackgrounds", ""),
    (r"border-image(-.*)?", N, "BordersBackgrounds", "border-image"),
    (r"background-blend-mode", N, "BordersBackgrounds", "blend"),
    (r"background-repeat-[xy]|border-boundary", N, "BordersBackgrounds", ""),
    (r"color-scheme|forced-color-adjust|dynamic-range-limit", N, "Colour", ""),
    (r"text-shadow", N, "TextFonts", "text-shadow"),
    (r"text-emphasis(-.*)?", N, "TextFonts", "text-emphasis"),
    (r"font-variant(-.*)?", N, "TextFonts", "font-variant"),
    (r"font-(feature|variation)-settings", N, "TextFonts", "font-feature"),
    (r"font-.*", N, "TextFonts", ""),
    (r"line-clamp|max-lines|block-ellipsis", N, "TextFonts", "line-clamp"),
    (r"text-wrap(-.*)?|white-space-(collapse|trim)", N, "TextFonts", "white-space"),
    (r"text-(decoration|underline|overline|line-through)(-.*)?|text-(box|autospace|spacing|spacing-trim|fit|size-adjust|rendering|justify-trim|kashida.*|group-align)(-.*)?", N, "TextFonts", ""),
    (r"hyphenate-.*|line-height-step|alignment-baseline|baseline-(shift|source)|word-space-transform|line-padding|line-fit-edge|line-increment|line-snap", N, "TextFonts", ""),
    (r"flex-line-count|rule(-.*)?|row-rule(-.*)?", N, "FlexAlign", ""),
    (r"box-(align|direction|flex|flex-group|lines|ordinal-group|orient|pack)", N, "FlexAlign", "flexbox"),
    (r"anchor-(name|scope)|position-(anchor|area|try.*|visibility)|inset-area", N, "Positioning", ""),
    (r"scrollbar.*|overflow-clip-box|overflow-clip-margin-.*", N, "Overflow", ""),
    (r"marker-(side|offset|knockout-.*)", N, "Lists", ""),
    (r"filter|backdrop-filter", N, "Effects", "filter"),
    (r"mix-blend-mode|isolation", N, "Effects", "blend"),
    (r"clip|clip-path", N, "Effects", "clip-path"),
    (r"mask(-.*)?", N, "Effects", "mask"),
    (r"transform-style|perspective(-.*)?|backface-visibility|offset(-anchor|-distance|-path|-position|-rotate|-rotation)?|motion(-.*)?", N, "Transforms", "transform"),
    (r"object-view-box|image-(orientation|rendering|resolution)|field-sizing|frame-sizing", N, "Replaced", ""),
    (r"contain|container(-.*)?|content-visibility", N, "Containment", ""),
    (r"[xyr]|c[xy]|r[xy]|d|fill(-.*)?|stroke(-.*)?|marker(-.*)?|paint-order|vector-effect|shape-rendering|stop-.*|flood-.*|lighting-color|color-interpolation(-.*)?|color-rendering|color-profile|clip-rule|text-anchor|dominant-baseline|path-length|buffered-rendering|enable-background|solid-.*|viewport-fill.*|kerning", N, "Svg", ""),
    (r"math-.*", N, "Math", ""),
    (r"offset-(block|inline)-(start|end)|text-(decoration|underline|overline|line-through)", N, "Legacy", ""),
]
CATCH_ALL = ("Legacy", N, "")

# Names known-css-properties lists that are descriptors of at-rules, never
# properties; browsers treat them as unknown property names, so we do too.
DESCRIPTORS = set("""additive-symbols fallback negative pad prefix range suffix symbols system
src font-display unicode-range ascent-override descent-override line-gap-override size-adjust
base-palette override-colors inherits initial-value syntax max-zoom min-zoom user-zoom
orientation viewport-fit size marks navigation types chains property-name
supported-color-schemes""".split())

# -webkit-/-moz- legacy logical names whose unprefixed remainder is not itself a property.
VENDOR_REMAINDERS = {}
for old, new in (("before", "block-start"), ("after", "block-end"), ("start", "inline-start"), ("end", "inline-end")):
    for pre in ("margin", "padding", "border"):
        VENDOR_REMAINDERS["%s-%s" % (pre, old)] = "%s-%s" % (pre, new)
    for f in ("width", "style", "color"):
        VENDOR_REMAINDERS["border-%s-%s" % (old, f)] = "border-%s-%s" % (new, f)
VENDOR_REMAINDERS.update({
    "logical-width": "inline-size", "logical-height": "block-size",
    "min-logical-width": "min-inline-size", "min-logical-height": "min-block-size",
    "max-logical-width": "max-inline-size", "max-logical-height": "max-block-size",
    "box-sizing": "box-sizing",
})
del VENDOR_REMAINDERS["box-sizing"]


def fail(msg):
    print("gen.py: " + msg, file=sys.stderr)
    sys.exit(1)


def pascal(name):
    return "".join(w.capitalize() for w in name.split("-"))


def camel_to_pascal(s):
    return s[0].upper() + s[1:]


def dstr(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    report = []  # (name, note) for the human report
    shorthands = list(IN_SHORTHANDS.keys()) + ["all"]
    in_names = IN_LONGHANDS + shorthands
    if len(set(in_names)) != len(in_names):
        fail("duplicate in-subset name")
    lh_index = {n: i for i, n in enumerate(IN_LONGHANDS)}
    pid = {n: i for i, n in enumerate(in_names)}

    # Cross-check every shorthand against mdn and against the subset (rule 4).
    def mdn_expand(n):
        e = MDN.get(n)
        if e is None or not isinstance(e["initial"], list):
            return {n}
        out = set()
        for x in e["initial"]:
            out |= mdn_expand(x) if x != n else {x}
        return out

    for sh, (sets, resets) in IN_SHORTHANDS.items():
        for l in sets:
            if l not in lh_index:
                fail("shorthand %s sets %s, which is not an in-subset longhand (rule 4)" % (sh, l))
        for l in resets:
            if l in lh_index:
                fail("reset-only %s of %s is in the subset: list it as set" % (l, sh))
        if sh in MDN:
            mset = mdn_expand(sh)
            mine = set(sets)
            if mset != mine:
                report.append((sh, "longhands differ from mdn's initial expansion: mdn %s, ours %s"
                               % (sorted(mset - mine), sorted(mine - mset))))
        else:
            report.append((sh, "missing from mdn-data"))

    # Longhand records.
    pct_members = [m for m, _ in PERCENT_DOCS]
    applies_vals = []
    lrecs = []
    for n in IN_LONGHANDS:
        phys = logical_to_physical(n)
        src = MDN.get(n)
        if src is None:
            report.append((n, "missing from mdn-data; values written by hand"))
        if phys is not None and phys not in lh_index:
            fail("physical %s of %s not in subset" % (phys, n))
        base = MDN.get(phys) if phys else src
        # initial
        if n in INITIAL_OVERRIDES:
            init, why = INITIAL_OVERRIDES[n]
            report.append((n, "initial `%s`: %s" % (init, why)))
        else:
            init = src["initial"]
            if not isinstance(init, str) or re.fullmatch(r"[a-z]+[A-Z][A-Za-z]*", init):
                if n == "text-align-last":
                    pass
                fail("initial of %s is not CSS text: %r (add an override)" % (n, init))
        inh = src["inherited"] if src else True
        # percentages
        if n in PERCENT_OVERRIDES:
            pct, why = PERCENT_OVERRIDES[n]
            report.append((n, "percentages %s: %s" % (pct, why)))
        else:
            ps = (base or src)["percentages"]
            if ps not in PERCENT_MAP:
                fail("unmapped percentages %r for %s" % (ps, n))
            pct = PERCENT_MAP[ps]
        # applies to
        if n in APPLIES_OVERRIDES:
            ap, why = APPLIES_OVERRIDES[n]
            report.append((n, "applies-to %s: %s" % (ap, why)))
        else:
            ap = (base or src)["appliesto"]
        if ap not in applies_vals:
            applies_vals.append(ap)
        lrecs.append((n, init, inh, pct, ap, phys))

    # The whole name table: every mdn and known non-vendor name.
    names = {}  # name -> (kind, id, alias, by_design, group, key)
    for n in in_names:
        names[n] = ("Longhand" if n in lh_index else "Shorthand", pid[n], False, False, "", "")
    for a, t in ALIASES.items():
        names[a] = (names[t][0], pid[t], True, False, "", "")
    keys = [""]
    rule_hits = {}
    descriptors = []
    all_known = sorted(set(x for x in list(MDN) + KNOWN if not x.startswith("-")))
    for n in all_known:
        if n in names:
            continue
        if n in DESCRIPTORS and n not in MDN:
            descriptors.append(n)
            continue
        hit = None
        for i, (rx, des, grp, key) in enumerate(OUT_RULES):
            if re.fullmatch(rx, n):
                hit = (des, grp, key)
                rule_hits[i] = rule_hits.get(i, 0) + 1
                break
        if hit is None:
            st = MDN.get(n, {}).get("status", "unlisted")
            if st in ("standard", "experimental"):
                fail("mdn %s property %s is not classified: add an OUT_RULE" % (st, n))
            grp, des, key = CATCH_ALL
            hit = (des, grp, key)
            report.append((n, "out (catch-all Legacy): mdn status %s" % st))
        des, grp, key = hit
        if key not in keys:
            keys.append(key)
        names[n] = ("Out", -1, False, des, grp, key)
    for n in MDN:
        if not n.startswith("-") and n not in names:
            fail("mdn name %s unclassified" % n)

    sorted_names = sorted(names)
    for a, b in zip(sorted_names, sorted_names[1:]):
        assert a < b
    for n in sorted_names:
        if any(c.isupper() for c in n):
            fail("non-lowercase name " + n)
    name_idx = {n: i for i, n in enumerate(sorted_names)}
    group_idx = {g: i for i, (g, _) in enumerate(GROUPS)}
    kind_idx = {"Unknown": 0, "Longhand": 1, "Shorthand": 2, "Custom": 3, "Out": 4, "Vendor": 5}

    # Packed entry word:
    #   bits 0-2 kind, bit 3 alias, bit 4 by design, bits 5-9 group, bits 10-15 key, bits 16-27 id+1
    def pack(rec):
        kind, i, alias, des, grp, key = rec
        w = kind_idx[kind] | (8 if alias else 0) | (16 if des else 0)
        w |= (group_idx[grp] if grp else 0) << 5
        w |= keys.index(key) << 10
        w |= (i + 1) << 16
        return w

    # Vendor remainders.
    vrem = sorted(VENDOR_REMAINDERS.items())
    for r, t in vrem:
        if t not in name_idx:
            fail("vendor target %s unknown" % t)

    # Shorthand storage.
    sh_lh, sh_rs, sh_rec = [], [], []
    for sh in shorthands:
        if sh == "all":
            sets, resets = IN_LONGHANDS, []
        else:
            sets, resets = IN_SHORTHANDS[sh]
        sh_rec.append((len(sh_lh), len(sets), len(sh_rs), len(resets)))
        sh_lh += sets
        sh_rs += resets

    # ---------------- emit ----------------
    o = []
    w = o.append
    w("// GENERATED by css/props/gen/gen.py from third_party/data (mdn-data) and the")
    w("// subset lists in gen.py (copied from SUBSET.md). Do not edit: change gen.py and rerun")
    w("// `python3 -I css/props/gen/gen.py`.")
    w("package props")
    w("")
    w("// Every property in the subset. Longhands come first and are dense")
    w("// (0..LONGHAND_COUNT-1), so a `[LONGHAND_COUNT]T` array indexed by id holds one")
    w("// slot per longhand; shorthands follow, and `All` (the `all` shorthand) is last.")
    w("enum i32 PropId: (")
    for i, n in enumerate(in_names):
        w("    %s = %d," % (pascal(n), i))
    w(")")
    w("")
    w("// How many PropIds are longhands (ids 0..LONGHAND_COUNT-1).")
    w("const i32 LONGHAND_COUNT = %d" % len(IN_LONGHANDS))
    w("// How many PropIds there are, longhands and shorthands.")
    w("const i32 PROP_COUNT = %d" % len(in_names))
    w("// The first shorthand id.")
    w("const i32 FIRST_SHORTHAND = %d" % len(IN_LONGHANDS))
    w("")
    w("// What a percentage in a longhand's value is a percentage of.")
    w("enum u8 Percent: (")
    for i, (m, doc) in enumerate(PERCENT_DOCS):
        w("    // %s" % doc)
        w("    %s = %d," % (m, i))
    w(")")
    w("")
    w("// Which elements a longhand applies to (mdn-data's `appliesto`, logical")
    w("// longhands taking their physical property's). Layout decides what \"applies\" means.")
    w("enum u8 AppliesTo: (")
    for i, a in enumerate(applies_vals):
        w("    %s = %d," % (camel_to_pascal(a), i))
    w(")")
    w("")
    w("// The SUBSET.md section an out property belongs to.")
    w("enum u8 OutGroup: (")
    for i, (g, doc) in enumerate(GROUPS):
        w("    // %s" % doc)
        w("    %s = %d," % (g, i))
    w(")")
    w("")
    w("// One in-subset longhand's metadata.")
    w("type LonghandInfo: (string8 initial, bool inherited, Percent percent, AppliesTo applies, PropId physical)")
    w("")
    w("// One shorthand: its set longhands are SH_LONGHANDS[begin..<begin+count]; the")
    w("// longhands it only resets (all out of the subset) are SH_RESETS[reset_begin..<+reset_count].")
    w("type ShorthandInfo: (i32 begin, i32 count, i32 reset_begin, i32 reset_count)")
    w("")
    w("// Canonical name of each PropId.")
    w("const [%d]string8 PROP_NAMES = (" % len(in_names))
    for n in in_names:
        w("    %s," % dstr(n))
    w(")")
    w("")
    w("// Per longhand, by PropId. `physical` is the id itself for a physical longhand.")
    w("const [%d]LonghandInfo LONGHANDS = (" % len(lrecs))
    for (n, init, inh, pct, ap, phys) in lrecs:
        w("    (%s, %s, Percent.%s, AppliesTo.%s, PropId.%s),  // %s" % (
            dstr(init), "true" if inh else "false", pct, camel_to_pascal(ap), pascal(phys or n), n))
    w(")")
    w("")
    w("// Per shorthand, by PropId - FIRST_SHORTHAND.")
    w("const [%d]ShorthandInfo SHORTHANDS = (" % len(sh_rec))
    for sh, r in zip(shorthands, sh_rec):
        w("    (%d, %d, %d, %d),  // %s" % (r + (sh,)))
    w(")")
    w("")
    w("// Set longhands of every shorthand, in canonical order.")
    w("const [%d]PropId SH_LONGHANDS = (" % len(sh_lh))
    for i in range(0, len(sh_lh), 4):
        w("    " + " ".join("PropId.%s," % pascal(x) for x in sh_lh[i:i + 4]))
    w(")")
    w("")
    w("// Reset-only longhands of shorthands (out of the subset, so by name).")
    w("const [%d]string8 SH_RESETS = (" % max(1, len(sh_rs)))
    for x in sh_rs:
        w("    %s," % dstr(x))
    w(")")
    w("")
    w("// Workaround keys for out properties (diag/ maps them to help text); 0 is none.")
    w("const [%d]string8 WORKAROUND_KEYS = (%s)" % (len(keys), ", ".join(dstr(k) for k in keys)))
    w("")
    w("// Every non-vendor property name mdn-data or known-css-properties knows,")
    w("// lowercase, sorted bytewise for binary search. ENTRIES[i] describes NAMES[i].")
    w("const i32 NAME_COUNT = %d" % len(sorted_names))
    w("const [%d]string8 NAMES = (" % len(sorted_names))
    for n in sorted_names:
        w("    %s," % dstr(n))
    w(")")
    w("")
    w("// Packed: bits 0-2 Kind, bit 3 alias, bit 4 out by design, bits 5-9 OutGroup,")
    w("// bits 10-15 WORKAROUND_KEYS index, bits 16-27 PropId + 1 (0 = none).")
    w("const [%d]i32 ENTRIES = (" % len(sorted_names))
    words = [pack(names[n]) for n in sorted_names]
    for i in range(0, len(words), 8):
        w("    " + " ".join("%d," % x for x in words[i:i + 8]))
    w(")")
    w("")
    w("// Vendor-prefixed legacy names whose remainder is not a property name")
    w("// (-webkit-margin-before, -moz-border-start-color, ...): remainder -> NAMES index.")
    w("const [%d]string8 VENDOR_REST = (" % len(vrem))
    for r, _ in vrem:
        w("    %s," % dstr(r))
    w(")")
    w("const [%d]i32 VENDOR_TARGET = (%s)" % (len(vrem), ", ".join(str(name_idx[t]) for _, t in vrem)))
    w("")
    open(OUT, "w").write("\n".join(o))

    # ---------------- human report ----------------
    cnt = {}
    for n in sorted_names:
        k = names[n][0]
        cnt[k] = cnt.get(k, 0) + 1
    by_design = sum(1 for n in sorted_names if names[n][0] == "Out" and names[n][3])
    print("wrote %s" % OUT)
    print("longhands %d, shorthands %d (incl. all), aliases %d" % (len(IN_LONGHANDS), len(shorthands), len(ALIASES)))
    print("table names %d: %s; out by design %d, out for now %d" % (
        len(sorted_names), cnt, by_design, cnt.get("Out", 0) - by_design))
    print("descriptor names left Unknown: %d %s" % (len(descriptors), " ".join(descriptors)))
    mdn_vendor = [x for x in MDN if x.startswith("-") and x != "--*"]
    known_vendor = [x for x in KNOWN if x.startswith("-")]
    print("vendor names (classified Vendor by prefix): mdn %d, known %d" % (len(mdn_vendor), len(known_vendor)))
    nv_with_eq = 0
    for v in set(mdn_vendor + known_vendor):
        rest = v.split("-", 2)[2] if v.count("-") >= 2 else ""
        if rest in name_idx or rest in VENDOR_REMAINDERS:
            nv_with_eq += 1
    print("  of which with an unprefixed equivalent: %d" % nv_with_eq)
    if "-v" in sys.argv:
        for n, note in report:
            print("  %-28s %s" % (n, note))
        for g, _ in GROUPS:
            mem = [n for n in sorted_names if names[n][0] == "Out" and names[n][4] == g]
            print("[%s] %d: %s" % (g, len(mem), " ".join(mem)))


if __name__ == "__main__":
    main()
