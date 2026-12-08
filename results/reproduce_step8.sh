#!/usr/bin/env bash
# Step 8: ZPD band sensitivity (history-based + cold-start) and a finer weight
# grid around the w = 0.2 -> 0.4 transition of step 6. Needs step-5 results in
# STEP5 (tuned parameters are reused, never re-tuned) and step-4 cold-start runs
# in STEP4_COLD_START (default band). Took ~53 min on the lab server.
#
#   bash results/reproduce_step8.sh [OUT_ROOT] [STEP5_DIR]
#
# The band (lower, target, upper) is used both to rerank / select and to judge
# the result, i.e. "can the framework hit the band a teacher configures?".
set -uo pipefail
umask 002
OUT=${1:-outputs/${USER}}
STEP5=${2:-$OUT/step5}
PY=${PYTHON:-uv run python}
SEEDS="12 13 14 15 16"
B=$OUT/step8_band
mkdir -p "$B/configs"
# name lower target upper (default 0.55 0.65 0.75 is step 5 / step 4)
BANDS="narrow:0.60:0.65:0.70 wide:0.50:0.65:0.80 easy:0.65:0.75:0.85 hard:0.45:0.55:0.65"

# ------------------------------------------------------ history-based bands
for spec in $BANDS; do
  IFS=: read -r name lo tg up <<< "$spec"
  $PY - "$STEP5/configs/history_based_test30.yaml" "$B/configs/hb_$name.yaml" "$lo" "$tg" "$up" <<'PYEOF'
import sys
import yaml
src, dst = sys.argv[1], sys.argv[2]
lo, tg, up = (float(x) for x in sys.argv[3:6])
cfg = yaml.safe_load(open(src, encoding="utf-8"))
cfg["zpd_config"]["model_params"].update(
    lower_probability=lo, target_probability=tg, upper_probability=up
)
cfg["xgb_config"]["model_params"]["n_jobs"] = 8
yaml.safe_dump(cfg, open(dst, "w", encoding="utf-8"), sort_keys=False)
PYEOF
done
hb_run() {  # cfg outdir cal model seed
  local cfg=$1 dir=$2 cal=$3 m=$4 s=$5
  mkdir -p "$dir/$m"
  cp "$STEP5/none/seed_$s/$m/tuning_result.json" "$dir/$m/"
  $PY -W ignore -m pedago_ml.pipelines.history_based --model "$m" --seed "$s" \
    --config "$cfg" --params-source tuned --calibration "$cal" \
    --output-dir "$dir" > "$dir/$m.log" 2>&1 || echo "FAIL $dir $m"
}
hb_batch() {  # cfg outroot   (cal x model x seed, CPU models parallel over seeds)
  local cfg=$1 root=$2
  for cal in none platt; do
    for m in rasch knowledge_tracing xgb; do
      for s in $SEEDS; do hb_run "$cfg" "$root/$cal/seed_$s" "$cal" "$m" "$s" & done
      wait
    done
    for s in $SEEDS; do hb_run "$cfg" "$root/$cal/seed_$s" "$cal" ncf "$s"; done
  done
}
for spec in $BANDS; do
  name=${spec%%:*}
  hb_batch "$B/configs/hb_$name.yaml" "$B/history/$name"
  echo "$(date '+%F %T') band $name done"
done

# ----------------------------------------------------------- cold-start bands
{
  for spec in $BANDS; do
    IFS=: read -r name lo tg up <<< "$spec"
    for lam in 0.3 0.0; do
      sed -e 's#"data/full_data.csv"#"data/AEGlobal/full_data.csv"#' \
          -e 's#"data/item_specification.csv"#"data/AEGlobal/item_specification.csv"#' \
          -e "s/lower_probability: 0.55/lower_probability: $lo/" \
          -e "s/target_probability: 0.65/target_probability: $tg/" \
          -e "s/upper_probability: 0.75/upper_probability: $up/" \
          -e "s/lambda_penalty: 0.3/lambda_penalty: $lam/" \
          pedago_ml_configs/cold_start.yaml > "$B/configs/cs_${name}_lam$lam.yaml"
    done
    for s in $SEEDS; do
      d="$B/cold_start/$name/seed_$s"
      c3="$B/configs/cs_${name}_lam0.3.yaml"
      CS="$PY -W ignore -m pedago_ml.pipelines.cold_start --seed $s"
      echo "$CS --config $c3 --output-dir $d/filter"
      echo "$CS --config $c3 --zpd-mode weighted --output-dir $d/weighted"
      echo "$CS --config $B/configs/cs_${name}_lam0.0.yaml --zpd-mode off --output-dir $d/cat"
      echo "$CS --config $c3 --strategy random --output-dir $d/random"
    done
  done
} > "$B/cs_commands.txt"
xargs -P 12 -I{} bash -c '{} > /dev/null 2>&1 || echo "FAIL {}"' < "$B/cs_commands.txt"
echo "$(date '+%F %T') cold-start bands done"

# --------------------------------------------- finer weights (step 6 layout)
W6=$OUT/step6_tradeoff
for w in 0.25 0.30 0.35; do
  $PY - "$STEP5/configs/history_based_test30.yaml" "$W6/configs/w$w.yaml" "$w" <<'PYEOF'
import sys
import yaml
src, dst, w = sys.argv[1], sys.argv[2], float(sys.argv[3])
cfg = yaml.safe_load(open(src, encoding="utf-8"))
cfg["zpd_config"]["model_params"].update(base_score_weight=1 - w, zpd_score_weight=w)
cfg["flow_config"]["model_params"].update(base_score_weight=1 - w, flow_score_weight=w)
cfg["xgb_config"]["model_params"]["n_jobs"] = 8
yaml.safe_dump(cfg, open(dst, "w", encoding="utf-8"), sort_keys=False)
PYEOF
  for cal in none platt; do
    for m in rasch knowledge_tracing xgb; do
      for s in $SEEDS; do hb_run "$W6/configs/w$w.yaml" "$W6/$cal/w$w/seed_$s" "$cal" "$m" "$s" & done
      wait
    done
    for s in $SEEDS; do hb_run "$W6/configs/w$w.yaml" "$W6/$cal/w$w/seed_$s" "$cal" ncf "$s"; done
  done
  echo "$(date '+%F %T') weight $w done"
done
echo "$(date '+%F %T') step8 all done"

# Tables + figures (run from the repo root; the oracle is refitted)
$PY results/make_step8.py "$B" "$STEP5" "${STEP4_COLD_START:-$OUT/step4/cold_start}" "$OUT/step8_results"
$PY results/make_step6.py "$OUT/step6_tradeoff" "$OUT/step6_results"
