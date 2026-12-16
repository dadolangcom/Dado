<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vm

DadoVM's image format "DVM0": the contract between the writer
(`language:lower/vm_image.dado`) and the reader (`image.dado`, `interp.dado`),
and the `Host` the VM reaches the world through. A prototype: no
compatibility promise, never written to disk, and none of it rules spec
L19, L22 or L23 (the format is a prototype's).

All integers are little-endian. Every cross-reference is an index, never an
address, so the image needs no relocation. NONE marks an absent index.
