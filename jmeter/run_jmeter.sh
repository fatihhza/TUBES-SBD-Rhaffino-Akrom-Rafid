#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
LABEL=${1:?label}; N=${2:?thread}; DUR=${3:-120}
share() { awk -v n="$N" -v p="$1" 'BEGIN{v=int(n*p+0.5); if(v<1)v=1; print v}'; }
rm -rf "hasil/$LABEL" && mkdir -p "hasil/$LABEL"
jmeter -n -t rencana.jmx -l "hasil/$LABEL/hasil.jtl" -e -o "hasil/$LABEL/laporan" \
  -Jhost="${APP_HOST:-127.0.0.1}" -Jport="${APP_PORT:-3000}" -Jdatadir=data -Jramp=10 -Jduration="$DUR" \
  -Jthreads_login="$(share 0.10)" -Jthreads_cari="$(share 0.55)" \
  -Jthreads_laporan="$(share 0.15)" -Jthreads_tulis="$(share 0.20)"
