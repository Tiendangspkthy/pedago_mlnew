#!/usr/bin/env bash
# Cold-start policies on simulated data (known theta), same configs as step 4
# except the response file; 5 policies x seeds 12-16 (split seed = data seed).
set -euo pipefail
umask 002
cd "$(git rev-parse --show-toplevel)"  # repo root (data/, .venv/)
OUT=${OUT:-outputs/$USER}
BASE=$OUT/step4/configs
mkdir -p $OUT/sim_cold_start/configs
for s in 12 13 14 15 16; do
  sed "s#data/AEGlobal/full_data.csv#$OUT/sim_cold_start/data/seed_$s/full_data.csv#" $BASE/cold_start.yaml > $OUT/sim_cold_start/configs/cold_start_$s.yaml
  sed "s#data/AEGlobal/full_data.csv#$OUT/sim_cold_start/data/seed_$s/full_data.csv#" $BASE/cold_start_cat.yaml > $OUT/sim_cold_start/configs/cold_start_cat_$s.yaml
  grep -q "$OUT/sim_cold_start/data/seed_$s" $OUT/sim_cold_start/configs/cold_start_$s.yaml
  run_cs() {
    local name=$1 cfg=$2; shift 2
    CUDA_VISIBLE_DEVICES="" PYTHONPATH=. .venv/bin/python -W ignore -m pedago_ml.pipelines.cold_start       --config $OUT/sim_cold_start/configs/$cfg --seed $s --output-dir $OUT/sim_cold_start/runs/seed_$s/$name "$@" > $OUT/sim_cold_start/log_${name}_$s.txt 2>&1
  }
  run_cs random cold_start_$s.yaml --strategy random &
  run_cs fixed cold_start_$s.yaml --strategy fixed &
  run_cs cat cold_start_cat_$s.yaml --zpd-mode off &
  run_cs weighted cold_start_$s.yaml --zpd-mode weighted &
  run_cs filter cold_start_$s.yaml &
  wait
  echo "done seed $s"
done
