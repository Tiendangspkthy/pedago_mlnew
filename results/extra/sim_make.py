"""Simulated response data with known Rasch parameters (parametric bootstrap).

    python sim_make.py STEP5_CONFIG OUT_DIR       (cwd = paper_results worktree)

True parameters = the full-data Rasch oracle (joint MAP) fitted on the real
responses: theta_u for 3,850 students, beta_i for 30 items. For each seed
s in 12-16 a complete response matrix is drawn, y ~ Bernoulli(sigmoid(theta - beta)),
with numpy default_rng(1000 + s), and written in the same wide format as
the real data. truth.csv keeps theta_true / beta_true.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from pedago_ml.pipelines.history_based import HistoryBasedPipeline
from pedago_ml.utils.config import HistoryBasedPipelineConfig

cfg, out = Path(sys.argv[1]), Path(sys.argv[2])
config = HistoryBasedPipelineConfig.load_config(cfg)
pipe = HistoryBasedPipeline(config)
ev = pipe._pedagogical_evaluator()
ev.fit_oracle(pipe.data_loader.run())
theta = pd.Series(ev.oracle.ability_, name="theta_true")
beta = pd.Series(ev.oracle.difficulty_, name="beta_true")
out.mkdir(parents=True, exist_ok=True)
theta.rename_axis("StudentID").to_csv(out / "theta_true.csv")
beta.rename_axis("QuestionID").to_csv(out / "beta_true.csv")
items = sorted(beta.index, key=lambda q: int(q))
students = sorted(theta.index, key=lambda u: int(u))
p = 1 / (
    1
    + np.exp(
        -(theta.loc[students].to_numpy()[:, None] - beta.loc[items].to_numpy()[None, :])
    )
)
print(
    "theta mean/sd %.3f/%.3f, beta range %.2f..%.2f, mean p %.3f"
    % (theta.mean(), theta.std(), beta.min(), beta.max(), p.mean())
)
for s in range(12, 17):
    rng = np.random.default_rng(1000 + s)
    y = (rng.random(p.shape) < p).astype(int)
    df = pd.DataFrame(y, columns=[str(q) for q in items])
    df.insert(0, "StudentID", students)
    d = out / f"seed_{s}"
    d.mkdir(exist_ok=True)
    df.to_csv(d / "full_data.csv", index=False, encoding="utf-8-sig")
    print("seed", s, "mean correct %.3f" % y.mean())
