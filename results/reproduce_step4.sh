#!/usr/bin/env bash
# Reproduce results/step4/*.csv (5 seeds x all history models and cold-start
# policies). Run from the repo root on the commit that holds this script, with
# the data downloaded to data/AEGlobal/ (see results/README.md).
#
#   bash results/reproduce_step4.sh [OUT_DIR]
#
# Takes ~15 min (NCF uses the GPU if one is free; check nvidia-smi first).
set -euo pipefail
umask 002

OUT=${1:-outputs/${USER}/step4}
PY=${PYTHON:-uv run python}
SEEDS="12 13 14 15 16"
mkdir -p "$OUT/configs"

# Configs = the repo YAML + these overrides only.
sed -e 's#"data/full_data.csv"#"data/AEGlobal/full_data.csv"#' \
    -e 's#"data/item_specification.csv"#"data/AEGlobal/item_specification.csv"#' \
    pedago_ml_configs/history_based.yaml > "$OUT/configs/history_based.yaml"
sed -e 's/train_ratio: 0.7/train_ratio: 0.5/' -e 's/test_ratio: 0.1/test_ratio: 0.3/' \
    "$OUT/configs/history_based.yaml" > "$OUT/configs/history_based_test30.yaml"
sed -e 's#"data/full_data.csv"#"data/AEGlobal/full_data.csv"#' \
    -e 's#"data/item_specification.csv"#"data/AEGlobal/item_specification.csv"#' \
    pedago_ml_configs/cold_start.yaml > "$OUT/configs/cold_start.yaml"
sed -e 's/lambda_penalty: 0.3/lambda_penalty: 0.0/' \
    "$OUT/configs/cold_start.yaml" > "$OUT/configs/cold_start_cat.yaml"

# History-based: 4 models x 2 splits x 5 seeds (default --params-source auto).
for cfg in history_based history_based_test30; do
  for model in rasch xgb knowledge_tracing ncf; do
    for s in $SEEDS; do
      $PY -W ignore -m pedago_ml.pipelines.history_based --model "$model" \
        --seed "$s" --config "$OUT/configs/$cfg.yaml" \
        --output-dir "$OUT/$cfg/seed_$s" > "$OUT/log_${cfg}_${model}_$s.txt" 2>&1
    done
  done
done

# Cold-start: 5 policies x 5 seeds.
for s in $SEEDS; do
  run_cs() {
    local name=$1 cfg=$2; shift 2
    $PY -W ignore -m pedago_ml.pipelines.cold_start --config "$OUT/configs/$cfg" \
      --seed "$s" --output-dir "$OUT/cold_start/seed_$s/$name" "$@" \
      > "$OUT/log_cs_${name}_$s.txt" 2>&1
  }
  run_cs random cold_start.yaml --strategy random
  run_cs fixed cold_start.yaml --strategy fixed
  run_cs cat cold_start_cat.yaml --zpd-mode off
  run_cs weighted cold_start.yaml --zpd-mode weighted
  run_cs filter cold_start.yaml
done

# Aggregate as mean ± std (same layout as results/step4/*.csv).
$PY - "$OUT" "$SEEDS" <<'EOF'
import sys
import pandas as pd
from pedago_ml.aggregate import aggregate_runs

out, seeds = sys.argv[1], sys.argv[2].split()
groups = {
    "summary_history_based.csv": [
        (m, f"{out}/history_based/seed_{{s}}/{m}")
        for m in ["rasch", "xgb", "knowledge_tracing", "ncf"]
    ],
    "summary_history_based_test30.csv": [
        (m, f"{out}/history_based_test30/seed_{{s}}/{m}")
        for m in ["rasch", "xgb", "knowledge_tracing", "ncf"]
    ],
    "summary_cold_start.csv": [
        (p, f"{out}/cold_start/seed_{{s}}/{p}")
        for p in ["random", "fixed", "cat", "weighted", "filter"]
    ],
}
for filename, labels in groups.items():
    tables = [
        aggregate_runs([pattern.format(s=s) for s in seeds], label=label).set_index("metric")
        for label, pattern in labels
    ]
    pd.concat(tables).to_csv(f"{out}/{filename}")
    print("wrote", f"{out}/{filename}")
EOF
