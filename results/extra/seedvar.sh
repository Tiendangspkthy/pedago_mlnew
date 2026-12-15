#!/usr/bin/env bash
# Model-seed robustness: split seed 12 fixed, tuned params of step 5, Platt;
# only the model random_state varies (12-16). XGBoost and NCF are the only
# stochastic models (Rasch MAP and Mastery-LR are deterministic).
set -euo pipefail
umask 002
cd "$(git rev-parse --show-toplevel)"  # repo root (data/, .venv/)
OUT=${OUT:-outputs/$USER}
CFG=$OUT/step5/configs/history_based_test30.yaml
for r in 12 13 14 15 16; do
  for m in xgb ncf; do
    d=$OUT/seedvar/rs_$r/$m; mkdir -p $d
    .venv/bin/python - <<PY
import json
src="$OUT/step5/none/seed_12/$m/tuning_result.json"
j=json.load(open(src)); j["best_params"]["random_state"]=$r
json.dump(j, open("$d/tuning_result.json","w"), indent=2)
PY
    PYTHONPATH=. .venv/bin/python -W ignore -m pedago_ml.pipelines.history_based       --model $m --seed 12 --config $CFG --params-source tuned --calibration platt       --output-dir $OUT/seedvar/rs_$r > $OUT/seedvar/log_${m}_$r.txt 2>&1
    echo "done $m rs $r"
  done
done
