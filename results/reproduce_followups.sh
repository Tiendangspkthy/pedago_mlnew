#!/usr/bin/env bash
# Reproduce the follow-up experiments of phase 4 (needs results of
# reproduce_step5.sh in STEP5, for the tuned parameters reused by Q1):
#   step7  cold-start stopping rule + theta-RMSE-vs-questions curves (190 runs)
#   step6  ZPD / Flow weight w in {0,.2,.4,.6,.8,1}, split 50/20/30, no re-tuning
#   split  split sensitivity: 70/20/10 with the same equal-budget tuning
# Run from the repo root, data in data/AEGlobal/ (see results/README.md).
#
#   bash results/reproduce_followups.sh [OUT_ROOT] [STEP5_DIR]
#
# Took ~2.5 h on the lab server (44 cores; NCF on one RTX 2080 Ti):
# step7 15 min, step6 40 min, split 90 min.
set -uo pipefail
umask 002
OUT=${1:-outputs/${USER}}
STEP5=${2:-$OUT/step5}
PY=${PYTHON:-uv run python}
SEEDS="12 13 14 15 16"
DATA_SED=(-e 's#"data/full_data.csv"#"data/AEGlobal/full_data.csv"#'
          -e 's#"data/item_specification.csv"#"data/AEGlobal/item_specification.csv"#')

# ------------------------------------------------------------ step7 stopping
# Posterior variance after n Rasch items is roughly 1/(1+0.2n) (0.33 at n=10),
# so the shipped threshold 0.25 never fires within 10 questions.
#  (a) curves: max 20, threshold 0.01 (never stops early) for all 5 policies;
#      theta per step is rebuilt offline from step_trace.csv (checked exact)
#  (b) stopping trade-off: threshold x max questions for cat / filter / weighted
Q3=$OUT/step7_stopping
mkdir -p "$Q3/configs"
mkcfg() {  # thr max lam
  sed "${DATA_SED[@]}" \
      -e "s/variance_threshold: 0.25/variance_threshold: $1/" \
      -e "s/max_questions: 10/max_questions: $2/" \
      -e "s/lambda_penalty: 0.3/lambda_penalty: $3/" \
      pedago_ml_configs/cold_start.yaml > "$Q3/configs/thr$1_max$2_lam$3.yaml"
}
CS="$PY -W ignore -m pedago_ml.pipelines.cold_start"
{
  for thr in 0.01 0.25 0.30 0.35 0.40 0.50; do
    for mx in 10 20; do
      mkcfg "$thr" "$mx" 0.3; mkcfg "$thr" "$mx" 0.0
      for s in $SEEDS; do
        base="$Q3/thr${thr}_max${mx}/seed_$s"
        c3="$Q3/configs/thr${thr}_max${mx}_lam0.3.yaml"
        c0="$Q3/configs/thr${thr}_max${mx}_lam0.0.yaml"
        echo "$CS --config $c3 --seed $s --output-dir $base/filter"
        echo "$CS --config $c3 --seed $s --zpd-mode weighted --output-dir $base/weighted"
        echo "$CS --config $c0 --seed $s --zpd-mode off --output-dir $base/cat"
        if [ "$thr" = 0.01 ] && [ "$mx" = 20 ]; then
          echo "$CS --config $c3 --seed $s --strategy random --output-dir $base/random"
          echo "$CS --config $c3 --seed $s --strategy fixed --output-dir $base/fixed"
        fi
      done
    done
  done
} > "$Q3/commands.txt"
xargs -P 12 -I{} bash -c '{} > /dev/null 2>&1 || echo "FAIL {}"' < "$Q3/commands.txt"
$PY results/make_step7.py "$Q3" "$OUT/step7_results"

# ------------------------------------------------------- step6 weight sweep
Q1=$OUT/step6_tradeoff
WEIGHTS=${WEIGHTS:-"0.0 0.2 0.4 0.6 0.8 1.0"}
mkdir -p "$Q1/configs"
for w in $WEIGHTS; do
  $PY - "$STEP5/configs/history_based_test30.yaml" "$Q1/configs/w$w.yaml" "$w" <<'PYEOF'
import sys
import yaml
src, dst, w = sys.argv[1], sys.argv[2], float(sys.argv[3])
cfg = yaml.safe_load(open(src, encoding="utf-8"))
cfg["zpd_config"]["model_params"].update(base_score_weight=1 - w, zpd_score_weight=w)
cfg["flow_config"]["model_params"].update(base_score_weight=1 - w, flow_score_weight=w)
cfg["xgb_config"]["model_params"]["n_jobs"] = 8
yaml.safe_dump(cfg, open(dst, "w", encoding="utf-8"), sort_keys=False)
PYEOF
done
q1_run() {  # cal w model seed
  local cal=$1 w=$2 m=$3 s=$4 dir="$Q1/$1/w$2/seed_$4"
  mkdir -p "$dir/$m"
  cp "$STEP5/none/seed_$s/$m/tuning_result.json" "$dir/$m/"
  $PY -W ignore -m pedago_ml.pipelines.history_based --model "$m" --seed "$s" \
    --config "$Q1/configs/w$w.yaml" --params-source tuned --calibration "$cal" \
    --output-dir "$dir" > "$dir/$m.log" 2>&1 || echo "FAIL step6 $cal w$w $m $s"
}
for cal in none platt; do
  for w in $WEIGHTS; do
    for m in rasch knowledge_tracing xgb; do
      for s in $SEEDS; do q1_run "$cal" "$w" "$m" "$s" & done
      wait
    done
    for s in $SEEDS; do q1_run "$cal" "$w" ncf "$s"; done   # GPU, one at a time
  done
done
$PY results/make_step6.py "$Q1" "$OUT/step6_results"

# ------------------------------------------------------ split 70/20/10
Q2=$OUT/step5_split70
mkdir -p "$Q2/configs"
sed "${DATA_SED[@]}" -e 's/n_jobs: -1/n_jobs: 8/' \
    pedago_ml_configs/history_based.yaml > "$Q2/configs/history_based.yaml"
q2_run() {  # model seed
  local m=$1 s=$2
  $PY -W ignore -m pedago_ml.pipelines.history_based --model "$m" --seed "$s" \
    --config "$Q2/configs/history_based.yaml" --params-source tune --n-trials 40 \
    --calibration none --output-dir "$Q2/none/seed_$s" \
    > "$Q2/log_none_${m}_$s.txt" 2>&1 || { echo "FAIL split none $m $s"; return; }
  mkdir -p "$Q2/platt/seed_$s/$m"
  cp "$Q2/none/seed_$s/$m/tuning_result.json" "$Q2/platt/seed_$s/$m/"
  $PY -W ignore -m pedago_ml.pipelines.history_based --model "$m" --seed "$s" \
    --config "$Q2/configs/history_based.yaml" --params-source tuned \
    --calibration platt --output-dir "$Q2/platt/seed_$s" \
    > "$Q2/log_platt_${m}_$s.txt" 2>&1 || echo "FAIL split platt $m $s"
}
for m in rasch knowledge_tracing xgb; do
  for s in $SEEDS; do q2_run "$m" "$s" & done
  wait
done
for s in $SEEDS; do q2_run ncf "$s"; done
$PY results/make_split.py "$STEP5" "$Q2" "$OUT/split_results"
