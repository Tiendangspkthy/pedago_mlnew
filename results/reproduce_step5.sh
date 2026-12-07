#!/usr/bin/env bash
# Reproduce results/step5/* (phase 3: equal tuning budget + calibration).
# Run from the repo root on the commit that holds this script, data in
# data/AEGlobal/ (see results/README.md).
#
#   bash results/reproduce_step5.sh [OUT_DIR]
#
# Every model gets 40 Optuna trials minimizing validation log_loss
# (calibration none); the tuned parameters are then reused unchanged for the
# platt and isotonic runs, so the three calibrations share one base model.
# Split 50/20/30 (9 test items per student), seeds 12-16.
# Took ~92 min on the lab server (44 cores; NCF on one RTX 2080 Ti).
set -euo pipefail
umask 002
OUT=${1:-outputs/${USER}/step5}
PY=${PYTHON:-uv run python}
SEEDS="12 13 14 15 16"
N_TRIALS=${N_TRIALS:-40}
mkdir -p "$OUT/configs"
sed -e 's#"data/full_data.csv"#"data/AEGlobal/full_data.csv"#' \
    -e 's#"data/item_specification.csv"#"data/AEGlobal/item_specification.csv"#' \
    -e 's/train_ratio: 0.7/train_ratio: 0.5/' -e 's/test_ratio: 0.1/test_ratio: 0.3/' \
    pedago_ml_configs/history_based.yaml > "$OUT/configs/history_based_test30.yaml"
CFG="$OUT/configs/history_based_test30.yaml"

run_model() {  # model seed
  local m=$1 s=$2
  $PY -W ignore -m pedago_ml.pipelines.history_based --model "$m" --seed "$s" \
    --config "$CFG" --params-source tune --n-trials "$N_TRIALS" --calibration none \
    --output-dir "$OUT/none/seed_$s" > "$OUT/log_none_${m}_$s.txt" 2>&1
  for cal in platt isotonic; do
    mkdir -p "$OUT/$cal/seed_$s/$m"
    cp "$OUT/none/seed_$s/$m/tuning_result.json" "$OUT/$cal/seed_$s/$m/"
    $PY -W ignore -m pedago_ml.pipelines.history_based --model "$m" --seed "$s" \
      --config "$CFG" --params-source tuned --calibration "$cal" \
      --output-dir "$OUT/$cal/seed_$s" > "$OUT/log_${cal}_${m}_$s.txt" 2>&1
  done
  echo "done $m seed $s"
}

for m in rasch knowledge_tracing xgb; do
  for s in $SEEDS; do run_model "$m" "$s" & done
  wait
done
for s in $SEEDS; do run_model ncf "$s"; done   # GPU, one at a time

# Tables + reliability figure (T5a compares with the step-4 tuning protocol).
STEP4=${STEP4_CSV:-results/step4/summary_history_based_test30.csv}
$PY results/make_step5.py "$OUT" "$OUT/tables" "$STEP4"
