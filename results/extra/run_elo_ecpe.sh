#!/usr/bin/env bash
# Elo baseline (AEGlobal) + full ECPE replication (~2 h; NCF on the GPU if free).
# Needs step4/ and step5/ outputs under OUT (reproduce_step4.sh, reproduce_step5.sh),
# OUT/ecpe/data from ecpe_prepare.py and the configs from elo_ecpe_configs.py.
#   OUT=outputs/$USER bash results/extra/run_elo_ecpe.sh
# Then: python results/extra/elo_ecpe_stats.py $OUT results/stats
set -uo pipefail
umask 002
cd "$(git rev-parse --show-toplevel)"
export PYTHONPATH=.
PY=".venv/bin/python -W ignore"
O=${OUT:-outputs/$USER}
SEEDS="12 13 14 15 16"

hist() {  # cfg out model seed source cal
  local cfg=$1 out=$2 m=$3 s=$4 src=$5 cal=$6
  mkdir -p "$out/seed_$s"
  $PY -m pedago_ml.pipelines.history_based --model "$m" --seed "$s" --config "$cfg" \
    --params-source "$src" --n-trials 40 --calibration "$cal" \
    --output-dir "$out/seed_$s" > "$out/seed_$s/$m.log" 2>&1 || echo "FAIL $out $m $s"
}
chain() {  # root cfgdir model seed [extra none_w1]
  local root=$1 cfg=$2 m=$3 s=$4 w1none=${5:-no}
  hist "$cfg/history_based_test30.yaml" "$root/none" "$m" "$s" tune none
  for v in platt platt_w1 $( [ "$w1none" = yes ] && echo none_w1 ); do
    mkdir -p "$root/$v/seed_$s/$m"
    cp "$root/none/seed_$s/$m/tuning_result.json" "$root/$v/seed_$s/$m/"
    local c="$cfg/history_based_test30.yaml"; [[ $v == *_w1 ]] && c="$cfg/history_based_test30_w1.yaml"
    hist "$c" "$root/$v" "$m" "$s" tuned "${v%_w1}"
  done
  echo "done $root $m $s"
}
cs() {  # cfgdir root name seed args...
  local cfg=$1 root=$2 name=$3 s=$4; shift 4
  mkdir -p "$root/seed_$s"
  CUDA_VISIBLE_DEVICES="" $PY -m pedago_ml.pipelines.cold_start --config "$cfg" --seed "$s" \
    --output-dir "$root/seed_$s/$name" "$@" > "$root/seed_$s/$name.log" 2>&1 || echo "FAIL cs $root $name $s"
}

# 1. AEGlobal: Elo predictor (tuned, none / Platt / w=1) + Elo cold-start policy
export CUDA_VISIBLE_DEVICES=""
for s in $SEEDS; do chain $O/elo_aeg/history $O/elo_aeg/configs elo $s yes & done; wait
for s in $SEEDS; do cs $O/step4/configs/cold_start.yaml $O/elo_aeg/cold_start elo $s --strategy elo & done; wait
echo "== AEGlobal Elo done"

# 2. ECPE cold start (6 policies)
E=$O/ecpe
for s in $SEEDS; do
  cs $E/configs/cold_start.yaml $E/cold_start random $s --strategy random &
  cs $E/configs/cold_start.yaml $E/cold_start fixed $s --strategy fixed &
  cs $E/configs/cold_start_cat.yaml $E/cold_start cat $s --zpd-mode off &
  cs $E/configs/cold_start.yaml $E/cold_start weighted $s --zpd-mode weighted &
  cs $E/configs/cold_start.yaml $E/cold_start filter $s &
  cs $E/configs/cold_start.yaml $E/cold_start elo $s --strategy elo &
  wait
done
echo "== ECPE cold start done"

# 3. ECPE history-based: CPU models in parallel over seeds, NCF one at a time
for m in rasch knowledge_tracing xgb elo; do
  w1n=no; [ $m = elo ] && w1n=yes
  for s in $SEEDS; do chain $E/history $E/configs $m $s $w1n & done; wait
done
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
if [ "${used:-99999}" -lt 1500 ]; then unset CUDA_VISIBLE_DEVICES; echo "NCF on GPU"; else echo "GPU busy ($used MiB): NCF on CPU"; fi
for s in $SEEDS; do chain $E/history $E/configs ncf $s; done
echo "== ALL DONE"
