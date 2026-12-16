#!/usr/bin/env python3
"""Generates css/computed/access.dado: copy_property, inherit_from, reset_to_initial.

Run from the project root:  python3 -I css/computed/gen/gen.py

It reads css/props/table.dado (PropId order, inherited flags, logical -> physical
mapping) and css/computed/style.dado (the ComputedStyle groups and their fields),
and checks that
  - every in-subset physical longhand has a field here, or is listed in OMITTED;
  - every field path below exists in style.dado, and every field of every
    group is used by exactly one property.
inherit_from / reset_to_initial take each property's inherited flag from css/props.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TABLE = os.path.join(ROOT, "css", "props", "table.dado")
STYLE = os.path.join(ROOT, "css", "computed", "style.dado")
OUT = os.path.join(ROOT, "css", "computed", "access.dado")

# Physical longhand -> field paths in ComputedStyle (several for a composite field).
FIELDS = {
    "display": ["box.display"],
    "margin-top": ["box.margin_top"],
    "margin-right": ["box.margin_right"],
    "margin-bottom": ["box.margin_bottom"],
    "margin-left": ["box.margin_left"],
    "padding-top": ["box.padding_top"],
    "padding-right": ["box.padding_right"],
    "padding-bottom": ["box.padding_bottom"],
    "padding-left": ["box.padding_left"],
    "width": ["box.width"],
    "height": ["box.height"],
    "min-width": ["box.min_width"],
    "min-height": ["box.min_height"],
    "max-width": ["box.max_width"],
    "max-height": ["box.max_height"],
    "box-sizing": ["box.box_sizing"],
    "border-top-width": ["border.top.width"],
    "border-top-style": ["border.top.style"],
    "border-top-color": ["border.top.color"],
    "border-right-width": ["border.right.width"],
    "border-right-style": ["border.right.style"],
    "border-right-color": ["border.right.color"],
    "border-bottom-width": ["border.bottom.width"],
    "border-bottom-style": ["border.bottom.style"],
    "border-bottom-color": ["border.bottom.color"],
    "border-left-width": ["border.left.width"],
    "border-left-style": ["border.left.style"],
    "border-left-color": ["border.left.color"],
    "background-color": ["paint.background_color"],
    "background-clip": ["paint.background_clip", "paint.bg_clips"],
    "background-image": ["paint.bg_images"],
    "background-position-x": ["paint.bg_pos_x"],
    "background-position-y": ["paint.bg_pos_y"],
    "background-size": ["paint.bg_sizes"],
    "background-repeat": ["paint.bg_repeats"],
    "background-origin": ["paint.bg_origins"],
    "aspect-ratio": ["box.aspect_ratio"],
    "object-fit": ["box.object_fit"],
    "object-position": ["box.object_position_x", "box.object_position_y"],
    "outline-width": ["border.outline_width"],
    "outline-style": ["border.outline_style"],
    "outline-color": ["border.outline_color"],
    "outline-offset": ["border.outline_offset"],
    "border-top-left-radius": ["border.top_left_radius"],
    "border-top-right-radius": ["border.top_right_radius"],
    "border-bottom-right-radius": ["border.bottom_right_radius"],
    "border-bottom-left-radius": ["border.bottom_left_radius"],
    "box-shadow": ["paint.box_shadow"],
    "color": ["text.color"],
    "opacity": ["paint.opacity"],
    "visibility": ["text.visibility"],
    "font-family": ["font.family"],
    "font-size": ["font.size"],
    "font-weight": ["font.weight"],
    "font-style": ["font.style"],
    "font-stretch": ["font.stretch"],
    "font-variant-caps": ["font.variant_caps"],
    "line-height": ["font.line_height"],
    "vertical-align": ["box.vertical_align"],
    "text-align-all": ["text.align_all"],
    "text-align-last": ["text.align_last"],
    "text-justify": ["text.justify"],
    "text-indent": ["text.indent"],
    "text-transform": ["text.transform"],
    "white-space": ["text.white_space"],
    "tab-size": ["text.tab_size"],
    "word-break": ["text.word_break"],
    "line-break": ["text.line_break"],
    "overflow-wrap": ["text.overflow_wrap"],
    "hyphens": ["text.hyphens"],
    "letter-spacing": ["text.letter_spacing"],
    "word-spacing": ["text.word_spacing"],
    "hanging-punctuation": ["text.hanging_punctuation"],
    "text-overflow": ["box.text_overflow"],
    "text-decoration-line": ["paint.decoration_line"],
    "text-decoration-style": ["paint.decoration_style"],
    "text-decoration-color": ["paint.decoration_color"],
    "text-decoration-thickness": ["paint.decoration_thickness"],
    "text-underline-position": ["text.underline_position"],
    "text-underline-offset": ["text.underline_offset"],
    "flex-grow": ["flex.grow"],
    "flex-shrink": ["flex.shrink"],
    "flex-basis": ["flex.basis"],
    "flex-direction": ["flex.direction"],
    "flex-wrap": ["flex.wrap"],
    "order": ["flex.order"],
    "justify-content": ["flex.justify_content"],
    "align-content": ["flex.align_content"],
    "align-items": ["flex.align_items"],
    "align-self": ["flex.align_self"],
    "justify-items": ["flex.justify_items"],
    "justify-self": ["flex.justify_self"],
    "row-gap": ["flex.row_gap"],
    "column-gap": ["flex.column_gap"],
    "position": ["box.position"],
    "top": ["box.top"],
    "right": ["box.right"],
    "bottom": ["box.bottom"],
    "left": ["box.left"],
    "z-index": ["box.z_index"],
    "overflow-x": ["box.overflow_x"],
    "overflow-y": ["box.overflow_y"],
    "overflow-clip-margin": ["box.overflow_clip_margin"],
    "scrollbar-gutter": ["box.scrollbar_gutter"],
    "list-style-type": ["lists.list_style_type"],
    "list-style-position": ["lists.list_style_position"],
    "counter-reset": ["lists.counter_reset"],
    "counter-increment": ["lists.counter_increment"],
    "counter-set": ["lists.counter_set"],
    "content": ["lists.content"],
    "quotes": ["lists.quotes"],
    "cursor": ["ui.cursor"],
    "pointer-events": ["ui.pointer_events"],
    "user-select": ["ui.user_select"],
    "touch-action": ["ui.touch_action"],
    "caret-color": ["ui.caret_color"],
    "resize": ["ui.resize"],
    "scroll-behavior": ["ui.scroll_behavior"],
    "accent-color": ["ui.accent_color"],
    "appearance": ["ui.appearance"],
    "transform": ["fx.transform"],
    "transform-origin": ["fx.origin"],
    "transform-box": ["fx.box"],
    "translate": ["fx.translate"],
    "rotate": ["fx.rotate"],
    "scale": ["fx.scale"],
    "transition-property": ["fx.transition_property"],
    "transition-duration": ["fx.transition_duration"],
    "transition-timing-function": ["fx.transition_timing"],
    "transition-delay": ["fx.transition_delay"],
    "transition-behavior": ["fx.transition_behavior"],
    "animation-name": ["fx.animation_name"],
    "animation-duration": ["fx.animation_duration"],
    "animation-timing-function": ["fx.animation_timing"],
    "animation-delay": ["fx.animation_delay"],
    "animation-iteration-count": ["fx.animation_iteration"],
    "animation-direction": ["fx.animation_direction"],
    "animation-fill-mode": ["fx.animation_fill"],
    "animation-play-state": ["fx.animation_play"],
    "border-collapse": ["table.border_collapse"],
    "border-spacing": ["table.spacing_h", "table.spacing_v"],
    "caption-side": ["table.caption_side"],
    "empty-cells": ["table.empty_cells"],
    "table-layout": ["table.table_layout"],
    "grid-template-columns": ["grid.template_columns"],
    "grid-template-rows": ["grid.template_rows"],
    "grid-template-areas": ["grid.areas"],
    "grid-auto-columns": ["grid.auto_columns"],
    "grid-auto-rows": ["grid.auto_rows"],
    "grid-auto-flow": ["grid.auto_flow"],
    "grid-row-start": ["grid.row_start"],
    "grid-row-end": ["grid.row_end"],
    "grid-column-start": ["grid.column_start"],
    "grid-column-end": ["grid.column_end"],
}

# Fields that no property maps (yet), and why. They are not inherited: reset_to_initial
# resets them.
NOT_PROPERTIES = {
    "ui.author_frame": "not a property: set by the cascade (FORMS.md)",
    "fx.anim": "not a property: set by the animation engine",
    "table.col_span": "not a property: colspan/span, set by the cascade",
    "table.row_span": "not a property: rowspan, set by the cascade",
}

# In-subset physical longhands with no field, and why (see PaintProps' comment).
OMITTED = {
    "background-attachment": "fixed and local are drawn as scroll (documented)",
    "list-style-image": "always none: <image> is out (rule 2)",
}


def camel(name):
    return "".join(p.capitalize() for p in name.split("-"))


def read_table():
    text = open(TABLE, encoding="utf-8").read()
    names = re.search(r"const \[\d+\]string8 PROP_NAMES = \((.*?)\n\)", text, re.S).group(1)
    names = re.findall(r'"([^"]*)"', names)
    block = re.search(r"const \[\d+\]LonghandInfo LONGHANDS = \((.*?)\n\)", text, re.S).group(1)
    longhands = []
    for line in block.strip().splitlines():
        m = re.match(r'\s*\("((?:[^"\\]|\\.)*)", (true|false), Percent\.\w+, AppliesTo\.\w+, PropId\.(\w+)\),\s*// (\S+)', line)
        if not m:
            sys.exit("cannot parse LONGHANDS line: " + line)
        longhands.append((m.group(4), m.group(2) == "true", m.group(3)))
    count = int(re.search(r"const i32 LONGHAND_COUNT = (\d+)", text).group(1))
    assert len(longhands) == count, (len(longhands), count)
    ids = re.search(r"enum i32 PropId: \((.*?)\n\)", text, re.S).group(1)
    ids = re.findall(r"(\w+) = (\d+)", ids)
    assert [int(v) for _, v in ids] == list(range(len(ids)))
    return names, longhands, [k for k, _ in ids]


def read_style():
    """{type name: [(field type, field name)]} for the group types and ComputedStyle."""
    text = open(STYLE, encoding="utf-8").read()
    types = {}
    for m in re.finditer(r"^type (\w+):\n((?:    .*\n|\n)*)", text, re.M):
        fields = []
        for line in m.group(2).splitlines():
            line = line.strip()
            if not line or line.startswith("//"):
                continue
            t, n = line.split()
            fields.append((t, n))
        types[m.group(1)] = fields
    return types


SUBFIELDS = {"BorderSide": ["width", "style", "color"]}


def main():
    names, longhands, id_names = read_table()
    types = read_style()
    groups = dict((n, t) for t, n in types["ComputedStyle"])
    # every leaf path a property may name
    valid = set()
    for g, t in groups.items():
        for ft, fn in types[t]:
            if ft in SUBFIELDS:
                for s in SUBFIELDS[ft]:
                    valid.add("%s.%s.%s" % (g, fn, s))
            else:
                valid.add("%s.%s" % (g, fn))
    errors = []
    used = {}
    physical = {}
    inherited = {}
    for i, (name, inh, phys) in enumerate(longhands):
        assert names[i] == name
        inherited[name] = inh
        pname = names[id_names.index(phys)]
        physical[name] = pname
        if pname != name:
            continue
        if name in OMITTED:
            if name in FIELDS:
                errors.append("%s is both omitted and mapped" % name)
            continue
        if name not in FIELDS:
            errors.append("physical longhand %s has no field and is not in OMITTED" % name)
            continue
        for path in FIELDS[name]:
            if path not in valid:
                errors.append("%s: field %s does not exist in style.dado" % (name, path))
            if path in used:
                errors.append("%s: field %s already used by %s" % (name, path, used[path]))
            used[path] = name
    for name in FIELDS:
        if name not in physical or physical[name] != name:
            errors.append("%s in FIELDS is not an in-subset physical longhand" % name)
    for path in sorted(valid - set(used) - set(NOT_PROPERTIES)):
        errors.append("field %s is used by no property" % path)
    for path in NOT_PROPERTIES:
        if path not in valid:
            errors.append("NOT_PROPERTIES: field %s does not exist in style.dado" % path)
        if path in used:
            errors.append("NOT_PROPERTIES: field %s is used by %s" % (path, used[path]))
    for name in OMITTED:
        if name not in physical:
            errors.append("%s in OMITTED is not an in-subset longhand" % name)
    if errors:
        sys.exit("gen.py: " + "\n gen.py: ".join(errors))

    out = []
    w = out.append
    w("// GENERATED by css/computed/gen/gen.py from css/props/table.dado and")
    w("// css/computed/style.dado. Do not edit: change gen.py or style.dado and rerun")
    w("// `python3 -I css/computed/gen/gen.py`.")
    w("package computed")
    w("")
    w('import "../props"')
    w("")
    # group property ids by physical property
    by_phys = {}
    for i, (name, inh, phys) in enumerate(longhands):
        by_phys.setdefault(physical[name], []).append(id_names[i])

    def emit_copy(head, src):
        w(head)
        w("    switch p:")
        nofield = []
        for i, (name, inh, phys) in enumerate(longhands):
            if physical[name] != name:
                continue
            if name in OMITTED:
                nofield.extend(by_phys[name])
                continue
            w("        case %s:" % ", ".join("props.PropId." + n for n in by_phys[name]))
            for path in FIELDS[name]:
                w("            dst^.%s = %s.%s" % (path, src, path))
        rest = nofield + id_names[len(longhands):]
        # A case list cannot span lines, so the no-field ids go in arms of a few each.
        for k in range(0, len(rest), 5):
            w("        case %s:" % ", ".join("props.PropId." + n for n in rest[k:k + 5]))
            w("            return false")
        w("        else:")
        w("            return false")
        w("    return true")
        w("")

    omitted = ", ".join(sorted(OMITTED))
    w("// Copies longhand `p`'s computed value from `src` to `dst`: what the cascade")
    w("// does for `inherit` (src = the parent's style), and so for `unset` on an")
    w("// inherited property. A logical longhand copies its physical field")
    w("// (horizontal-tb / ltr). Answers false, copying nothing, for a shorthand, an")
    w("// invalid id, or a longhand with no field (" + omitted + ").")
    emit_copy("bool copy_property(props.PropId p, ^ComputedStyle dst, ^const ComputedStyle src):", "src^")
    w("// Sets longhand `p` of `dst` to its initial value (INITIAL_VALUES): what the")
    w("// cascade does for `initial`, and for `unset` on a non-inherited property.")
    w("// Logical longhands and the answer as for `copy_property`.")
    emit_copy("bool copy_initial(props.PropId p, ^ComputedStyle dst):", "INITIAL_VALUES")

    def fields_where(want_inherited):
        paths = []
        for name, inh, phys in longhands:
            if physical[name] != name or name in OMITTED or inh != want_inherited:
                continue
            for path in FIELDS[name]:
                paths.append((path, name))
        return paths

    w("// Copies every inherited longhand (css/props is_inherited) from `parent` into")
    w("// `child`, and nothing else.")
    w("void inherit_from(^ComputedStyle child, ^const ComputedStyle parent):")
    for path, name in fields_where(True):
        w("    child^.%s = parent^.%s  // %s" % (path, path, name))
    w("")
    w("// Resets every non-inherited longhand of `s` to its initial value")
    w("// (INITIAL_VALUES), and nothing else.")
    w("void reset_to_initial(^ComputedStyle s):")
    for path, name in fields_where(False):
        w("    s^.%s = INITIAL_VALUES.%s  // %s" % (path, path, name))
    for path in sorted(NOT_PROPERTIES):
        w("    s^.%s = INITIAL_VALUES.%s  // (no property)" % (path, path))
    w("")
    w("// Whether longhand `p` (physical or logical) has a field in ComputedStyle.")
    w("bool has_field(props.PropId p):")
    w("    if !props.is_longhand(p):")
    w("        return false")
    w("    props.PropId q = props.physical_of(p)")
    w("    return " + " && ".join("q != props.PropId.%s" % camel(n) for n in sorted(OMITTED)))
    w("")
    open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", os.path.relpath(OUT, ROOT), "-", len(FIELDS), "properties,", len(OMITTED), "omitted")


main()
