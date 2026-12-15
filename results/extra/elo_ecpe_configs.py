"""Configs for the Elo baseline (AEGlobal) and the ECPE replication.

    python results/extra/elo_ecpe_configs.py OUT/elo_aeg/configs OUT/ecpe/configs

Starts from the step-5 history config and the step-4 cold-start config (OUT =
outputs/$USER) and adds the Elo block (40 Optuna trials, like every predictor).
"""
import copy
import sys
from pathlib import Path

import yaml

AEG, ECPE = sys.argv[1], sys.argv[2]
OUT = str(Path(AEG).parents[1])
STEP5 = f"{OUT}/step5/configs/history_based_test30.yaml"
STEP4 = f"{OUT}/step4/configs/cold_start.yaml"

ELO = {
    "model_name": "elo",
    "threshold": 0.5,
    "model_params": {"alpha": 1.0, "beta": 0.05, "n_passes": 1, "random_state": 12},
    "tuning": {
        "enabled": True,
        "n_trials": 40,
        "study_name": "elo_hyperparameter_tuning",
        "direction": "minimize",
        "metric": "log_loss",
        "seed": 12,
        "search_space": {
            "alpha": {
                "type": "float",
                "distribution": "loguniform",
                "low": 0.05,
                "high": 5.0,
            },
            "beta": {
                "type": "float",
                "distribution": "loguniform",
                "low": 0.001,
                "high": 2.0,
            },
        },
    },
    "output": {
        "score_col": "pred_proba",
        "prediction_col": "prediction",
        "rank_col": "rank",
    },
}


def dump(cfg, path):
    with open(path, "w") as f:
        yaml.safe_dump(cfg, f, sort_keys=False)


def with_w(cfg, w):
    c = copy.deepcopy(cfg)
    c["zpd_config"]["model_params"].update(base_score_weight=1 - w, zpd_score_weight=w)
    c["flow_config"]["model_params"].update(
        base_score_weight=1 - w, flow_score_weight=w
    )
    return c


h = yaml.safe_load(open(STEP5))
h["elo_config"] = ELO
dump(h, f"{AEG}/history_based_test30.yaml")
dump(with_w(h, 1.0), f"{AEG}/history_based_test30_w1.yaml")

e = copy.deepcopy(h)
e["interaction_data_path"] = f"{OUT}/ecpe/data/full_data.csv"
e["item_data_path"] = f"{OUT}/ecpe/data/item_specification.csv"
e["knowledge_tracing_config"]["model_params"]["category_columns"] = [
    "a_category",
    "b_category",
    "c_category",
]
dump(e, f"{ECPE}/history_based_test30.yaml")
dump(with_w(e, 1.0), f"{ECPE}/history_based_test30_w1.yaml")

c = yaml.safe_load(open(STEP4))
c["interaction_data_path"] = e["interaction_data_path"]
c["item_data_path"] = e["item_data_path"]
dump(c, f"{ECPE}/cold_start.yaml")
c["selector_config"]["similarity"]["lambda_penalty"] = 0.0
dump(c, f"{ECPE}/cold_start_cat.yaml")
print("ok")
