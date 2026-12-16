/* The C half of the binding: see glue.h. lexbor's headers are not
 * -Wextra clean, and a sidecar is compiled with the program's flags. */
#pragma GCC diagnostic ignored "-Wunused-parameter"
#include "glue.h"

#include <string.h>

lxb_dom_element_t *lxbglue_element(lxb_dom_node_t *node) { return lxb_dom_interface_element(node); }
lxb_dom_node_t *lxbglue_element_node(lxb_dom_element_t *element) { return lxb_dom_interface_node(element); }
lxb_dom_document_t *lxbglue_dom_document(lxb_html_document_t *document) { return lxb_dom_interface_document(document); }
lxb_dom_node_t *lxbglue_document_node(lxb_html_document_t *document) { return lxb_dom_interface_node(document); }
lxb_dom_node_t *lxbglue_head_node(lxb_html_head_element_t *head) { return lxb_dom_interface_node(head); }
lxb_dom_node_t *lxbglue_body_node(lxb_html_body_element_t *body) { return lxb_dom_interface_node(body); }
lxb_dom_node_t *lxbglue_text_node(lxb_dom_text_t *text) { return lxb_dom_interface_node(text); }
lxb_dom_character_data_t *lxbglue_character_data(lxb_dom_node_t *node) { return lxb_dom_interface_character_data(node); }

uint64_t lxbglue_node_key(const lxb_dom_node_t *node)
{
    return (uint64_t) (uintptr_t) node;
}

lxb_css_selector_list_t *lxbglue_pseudo_list(lxb_css_selector_t *selector)
{
    return (lxb_css_selector_list_t *) selector->u.pseudo.data;
}

lxb_css_selector_anb_of_t *lxbglue_pseudo_anb_of(lxb_css_selector_t *selector)
{
    return (lxb_css_selector_anb_of_t *) selector->u.pseudo.data;
}

typedef struct {
    lxb_char_t *data;
    size_t len;
    size_t cap;
} lxbglue_buffer_t;

static lxb_status_t lxbglue_append(const lxb_char_t *data, size_t len, void *ctx)
{
    lxbglue_buffer_t *b = (lxbglue_buffer_t *) ctx;
    if (len == 0) {
        return LXB_STATUS_OK;
    }
    if (len > b->cap - b->len) {
        size_t cap = b->cap == 0 ? 256 : b->cap;
        while (len > cap - b->len) {
            cap *= 2;
        }
        lxb_char_t *grown = lexbor_realloc(b->data, cap);
        if (grown == NULL) {
            return LXB_STATUS_ERROR_MEMORY_ALLOCATION;
        }
        b->data = grown;
        b->cap = cap;
    }
    memcpy(b->data + b->len, data, len);
    b->len += len;
    return LXB_STATUS_OK;
}

lxb_char_t *lxbglue_serialize(lxb_dom_node_t *node, bool deep, size_t *len)
{
    lxbglue_buffer_t b = { NULL, 0, 0 };
    lxb_status_t st = deep ? lxb_html_serialize_deep_cb(node, lxbglue_append, &b)
                           : lxb_html_serialize_tree_cb(node, lxbglue_append, &b);
    if (st != LXB_STATUS_OK || b.len == 0) {
        lexbor_free(b.data);
        *len = 0;
        return NULL;
    }
    *len = b.len;
    return b.data;
}

static lxb_status_t lxbglue_found(lxb_dom_node_t *node, lxb_css_selector_specificity_t spec, void *ctx)
{
    lxbglue_matches_t *m = (lxbglue_matches_t *) ctx;
    if (spec > m->best) {
        m->best = spec;
    }
    if (m->count == m->cap) {
        size_t cap = m->cap == 0 ? 16 : m->cap * 2;
        lxb_dom_node_t **grown = lexbor_realloc(m->nodes, cap * sizeof *grown);
        if (grown == NULL) {
            m->failed = true;
            return LXB_STATUS_ERROR_MEMORY_ALLOCATION;
        }
        m->nodes = grown;
        m->cap = cap;
    }
    m->nodes[m->count++] = node;
    return LXB_STATUS_OK;
}

lxb_status_t lxbglue_select(lxb_selectors_t *selectors, lxb_dom_node_t *node,
                            const lxb_css_selector_list_t *list, bool find,
                            lxbglue_matches_t *out)
{
    return find ? lxb_selectors_find(selectors, node, list, lxbglue_found, out)
                : lxb_selectors_match_node(selectors, node, list, lxbglue_found, out);
}

lxb_dom_node_t *lxbglue_matches_at(const lxbglue_matches_t *m, size_t i)
{
    return m->nodes[i];
}

void lxbglue_matches_free(lxbglue_matches_t *out)
{
    lexbor_free(out->nodes);
    memset(out, 0, sizeof *out);
}

void lxbglue_free(lxb_char_t *text)
{
    lexbor_free(text);
}
