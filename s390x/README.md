# perfetto-mcp-rs on Linux s390x (IBM Z, big-endian)

perfetto-mcp-rs itself builds and runs unchanged on s390x. Perfetto publishes no s390x `trace_processor_shell`, so the
automatic download cannot work there. Build `trace_processor_shell` from source with the patch in this directory and
point the server at it with `PERFETTO_TP_PATH`.

## Files

| File | Purpose |
|---|---|
| `perfetto-s390x.patch` | Big-endian fixes for Perfetto v59.2 (with protobuf v36.1) |
| `build-tp.sh` | Builds GN, `trace_processor_shell` and `protoc` from Perfetto v59.2 with the patch, then `perfetto-mcp-rs` |
| `build-ut.sh` | Builds and runs `perfetto_unittests` for trace_processor (finds big-endian bugs) |
| `Containerfile` | UBI 9.7 build of all of the above, checked against `tests/`, with a ubi-minimal runtime image |
| `tests/` | `gen_trace.py` synthetic trace, `queries.sql`, little-endian `reference.out`, and `check.sh` to diff them |

## Big-endian fixes in the patch

- `FlatHashMap` SWAR `Group` byte order. Without it, lookups miss on big-endian: the dataframe register cache hands out
  fresh registers, query plans differ from x86, and sparse-null queries segfault.
- `MurmurHashBytes` reads words as little-endian, so hashes match x86. Without it, the stdlib module include order
  changes and the prelude fails to import (`no such table: track`).
- Smaller byte-order fixes in the bit vector, SQL bundle, zip reader, ART method tokenizers and Wattson table function.
- Build: `buildtools/BUILD.gn` and `tools/install-build-deps` move to protobuf v36.1 (its upb source list).

Not supported on big-endian, and not on the query path: Arrow export, the tracing SDK shared ring buffer, and
`traced_probes` ftrace parsing.

## Build

With podman, on s390x, from the repository root:

```sh
podman build --format docker -f s390x/Containerfile -t perfetto-mcp-rs-s390x .
podman create --name pmr perfetto-mcp-rs-s390x && podman cp pmr:/usr/local/bin/. ./bin && podman rm pmr
```

The build fails if `tests/check.sh` finds any difference from the little-endian reference. Prebuilt binaries are
attached to this fork's releases.

Or by hand:

The scripts expect the patch and a `perfetto-mcp-rs.tgz` source tarball in `/work/stage7`, and write the binaries to
`/work/bin-perfetto`. They were run on RHEL 9 / CentOS Stream 9 with gcc-toolset 15 (gcc 13.3 hits internal compiler
errors on upb at `-O3`) and Rust 1.90.

```sh
bash s390x/build-tp.sh            # log: /work/perfetto/build.log
export PERFETTO_TP_PATH=/work/bin-perfetto/trace_processor_shell
/work/bin-perfetto/perfetto-mcp-rs
```

## Validation

A synthetic trace queried through `trace_processor_shell`, and through perfetto-mcp-rs from an MCP client, gives output
byte-identical to x86. The trace_processor unit-test subset (dataframe, bytecode, interpreter, SQLite, string pool,
sorter, proto decoder) passes.
