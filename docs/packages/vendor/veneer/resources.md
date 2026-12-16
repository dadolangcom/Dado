<!-- dadoc 1.0.0-rc.10.3 -->
<!-- self-hosted (tools/dadoc) -->
# vendor:veneer/resources

package resources — how a document gets the bytes of what it refers to
(images now; fonts and stylesheets later).

Veneer never opens a network connection or a file by itself: a host hands
the document a `Loader` (through `veneer.Options.loader`, a `^LoaderRef`)
and every resource is fetched through it. With no loader nothing loads, as
before. `FileLoader` is the loader for local pages: relative URLs and
`file://` URLs against the page's directory; it refuses `http(s):` (no
network) and `data:` (decoded in-process by `decode_data_url`, never sent to
a loader).

Fail codes are core:os's (`os.Error`, as i32): NOT_FOUND, PERMISSION,
UNSUPPORTED (a scheme the loader does not fetch), INVALID (a malformed URL),
TOO_LONG (bigger than the loader's limit), IO.

## Declarations

24 declarations, 17 public.

* `trait Loader` — Where the bytes of a URL come from. `url` is as written in the document…
* `type LoaderRef` — How a Loader is passed and kept: a pointer to this record (a trait as a…
* `type FileLoader using Loader` — Loads local files: relative URLs and `file://` URLs, against `base_dir`.
* `!ref []u8 FileLoader.load(^self, []const char8 url, []const char8 base_dir)`
* `FileLoader file_loader()` — A FileLoader with a 64 MiB limit per file.
* `[]const char8 scheme_of([]const char8 url)` — The URL's scheme, lowercased into nothing: the bytes before the first `:`
* `bool has_scheme([]const char8 url, []const char8 want)` — Whether `url` has scheme `want` (ASCII case-insensitive).
* `[]const char8 strip_query([]const char8 url)` — `url` without its `#fragment` and `?query`.
* `ref []u8 percent_decode([]const char8 s)` — `s` with every `%XX` replaced by its byte (a `%` not followed by two hex…
* `!ref []char8 file_path([]const char8 url, []const char8 base_dir)` — The file a relative or `file://` URL names, resolved against `base_dir`
* `ref []char8 dir_of([]const char8 file_path)` — The directory of file `file_path` (for `Options.base_dir`): "." when it has…
* `ref []char8 cache_key([]const char8 url, []const char8 base_dir)` — The key a document caches a URL's resource under: data: URLs as written,…
* `!ref []u8 base64_decode([]u8 data)` — Forgiving-base64 decode (WHATWG Infra): ASCII white space is ignored, one…
* `!ref []u8 decode_data_url([]const char8 url, ^ref []char8 mime)` — The bytes of a `data:` URL (Fetch's data: URL processor): the body is…
* `!ref []u8 fetch(^LoaderRef ref_, []const char8 url, []const char8 base_dir)` — Fetches `url` for a document: data: URLs are decoded here, anything else…
* `[]const char8 message(i32 code)` — A sentence for a fail code of `load`/`fetch`, for diagnostics.
* `^LoaderRef file_loader_ref()` — A reference to a process-wide FileLoader (64 MiB per file), for hosts…
