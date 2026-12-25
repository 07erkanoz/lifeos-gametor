#!/bin/bash
# Bütün hızlı testler koşut: fizik+görev (iki harita), yol denetimi, dokunmatik oynanış (üç ekran biçimi)
cd "$(dirname "$0")/.."; npx gametor derle --dev >/dev/null 2>&1; D=$(mktemp -d); P=(); N=()
r() { local n=$1; shift; timeout 110 "$@" > $D/$n.log 2>&1 & P+=($!); N+=($n); }
r motor node --test motor/test/*.test.mjs
r sim_vadi node tests/sim.mjs vadi; r sim_gecit node tests/sim.mjs gecit; r yol_vadi node tests/roadcheck.mjs vadi; r yol_gecit node tests/roadcheck.mjs gecit
r dokunma_kare node tests/touch.mjs 900 1000; r dokunma_yatay node tests/touch.mjs 915 412; r dokunma_dikey node tests/touch.mjs 412 915
K=0; for i in "${!P[@]}"; do if wait ${P[$i]}; then echo "GEÇTİ ${N[$i]}"; else echo "KALDI ${N[$i]}"; grep -vE "geçti|tamam" $D/${N[$i]}.log | head -6; K=1; fi; done; rm -rf "$D"; exit $K
