<!-- dadoc 1.0.0-rc.12 -->
<!-- self-hosted (tools/dadoc) -->
# language:scriptir/testdata/count

Read by ../../count_test.dado: what the counting pass is asked to count, and to refuse.

## Declarations

7 declarations, 6 public.

* `distinct type R: u32`
* `R same(^heap.Heap h, R a)`
* `!R grown(^heap.Heap h, R s, R x)`
* `void byhand(^heap.Heap h, R a)`
* `R noheap(R a)`
* `i32 main()`
