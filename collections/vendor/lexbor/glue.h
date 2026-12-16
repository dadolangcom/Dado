/* What the Dado binding cannot write without an untyped pointer, written in C:
 * lexbor's interface casts (a struct pointer to the struct it begins with),
 * a node's address as an integer key, the pseudo-class argument behind a selector's `void *`, and the two
 * callback APIs, collected into buffers the binding reads and frees. */
#ifndef LXBGLUE_H
#define LXBGLUE_H

#include "lexbor/html/html.h"
#include "lexbor/css/css.h"
#include "lexbor/selectors/selectors.h"

/* Interface casts (`lxb_dom_interface_*`). */
lxb_dom_element_t *lxbglue_element(lxb_dom_node_t *node);
lxb_dom_node_t *lxbglue_element_node(lxb_dom_element_t *element);
lxb_dom_document_t *lxbglue_dom_document(lxb_html_document_t *document);
lxb_dom_node_t *lxbglue_document_node(lxb_html_document_t *document);
lxb_dom_node_t *lxbglue_head_node(lxb_html_head_element_t *head);
lxb_dom_node_t *lxbglue_body_node(lxb_html_body_element_t *body);
lxb_dom_node_t *lxbglue_text_node(lxb_dom_text_t *text);
lxb_dom_character_data_t *lxbglue_character_data(lxb_dom_node_t *node);

/* The node's address as an integer: an identity key, 0 for NULL. */
uint64_t lxbglue_node_key(const lxb_dom_node_t *node);

/* A pseudo-class function's argument: the selector list of :is() :where()
 * :not() :has() :current(), or the An+B of the :nth-*() family. The caller
 * has checked which the selector is. */
lxb_css_selector_list_t *lxbglue_pseudo_list(lxb_css_selector_t *selector);
lxb_css_selector_anb_of_t *lxbglue_pseudo_anb_of(lxb_css_selector_t *selector);

/* `node` serialized as HTML (`deep`: its children only), in a block from
 * lexbor_malloc that the caller frees with lexbor_free; NULL with *len 0
 * when the output is empty or allocation failed. */
lxb_char_t *lxbglue_serialize(lxb_dom_node_t *node, bool deep, size_t *len);

/* What one selector match or find reports: each node the callback was given,
 * in order, the largest specificity, and whether growing `nodes` failed. */
typedef struct {
    lxb_dom_node_t **nodes;
    size_t count;
    size_t cap;
    uint32_t best;
    bool failed;
} lxbglue_matches_t;

/* `lxb_selectors_match_node` (find false) or `lxb_selectors_find` (find
 * true), collected into `out`, which starts zeroed. */
lxb_status_t lxbglue_select(lxb_selectors_t *selectors, lxb_dom_node_t *node,
                            const lxb_css_selector_list_t *list, bool find,
                            lxbglue_matches_t *out);

/* The node at `i`, which is below `m->count`. */
lxb_dom_node_t *lxbglue_matches_at(const lxbglue_matches_t *m, size_t i);

/* Frees `out`'s nodes and zeroes it. */
void lxbglue_matches_free(lxbglue_matches_t *out);

/* Frees a block lexbor allocated for text (a serialization, a log). */
void lxbglue_free(lxb_char_t *text);

#endif
