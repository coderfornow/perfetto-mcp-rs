#!/bin/bash
# Byte-for-byte check against little-endian output: builds a synthetic trace (processes, threads, nested slices,
# counters, typed debug args), runs each query in queries.sql and diffs with reference.out (macOS arm64, Perfetto v54).
# Usage: check.sh /path/to/trace_processor_shell
set -euo pipefail
tp=${1:?usage: check.sh /path/to/trace_processor_shell}
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python3 -I "$here/gen_trace.py" "$work/t.pftrace"
while IFS= read -r query; do
  [ -n "$query" ] && "$tp" -Q "$query" "$work/t.pftrace" 2>/dev/null
done < "$here/queries.sql" > "$work/out"
diff "$here/reference.out" "$work/out"
echo "check: output identical to reference"
