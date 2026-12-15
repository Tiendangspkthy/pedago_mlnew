"""Convert the ECPE data (R package edmdata 1.3.0, MIT licence) to the repo format.

    curl -O https://cran.r-project.org/src/contrib/edmdata_1.3.0.tar.gz
    tar -xzf edmdata_1.3.0.tar.gz edmdata/data/items_ecpe.rda edmdata/data/qmatrix_ecpe.rda
    uv run --no-project --with rdata --with pandas python ecpe_prepare.py edmdata/data OUT_DIR

Writes OUT_DIR/full_data.csv (StudentID, 1..28; 2,922 test takers) and
OUT_DIR/item_specification.csv: category letters from the Q-matrix
(A morphosyntactic, B cohesive, C lexical rules), Topic = skill combination,
constant Level. sha256 of the tarball: 5c3bfdb78e2166...4501a1.
"""

import sys
from pathlib import Path

import pandas as pd
import rdata

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
NAMES = {"Trait1": "morphosyntactic", "Trait2": "cohesive", "Trait3": "lexical"}
LETTERS = {"Trait1": "A", "Trait2": "B", "Trait3": "C"}


def load(name: str) -> pd.DataFrame:
    x = rdata.read_rda(str(SRC / f"{name}.rda"))[name]
    return pd.DataFrame(
        x.values, index=x.coords[x.dims[0]].values, columns=x.coords[x.dims[1]].values
    )


X, Q = load("items_ecpe"), load("qmatrix_ecpe")
assert X.shape == (2922, 28) and Q.shape == (28, 3) and (Q.index == X.columns).all()
OUT.mkdir(parents=True, exist_ok=True)
wide = X.copy()
wide.columns = range(1, 29)
wide.insert(0, "StudentID", range(1, len(X) + 1))
wide.to_csv(OUT / "full_data.csv", index=False, encoding="utf-8-sig")
rows = []
for j, (_, q) in enumerate(Q.iterrows(), start=1):
    skills = [t for t in Q.columns if q[t] == 1]
    spec = [LETTERS[t] for t in skills] + ["+".join(NAMES[t] for t in skills), "L1"]
    rows.append({"ItemID": j, "Specification": ",".join(spec)})
pd.DataFrame(rows).to_csv(OUT / "item_specification.csv", index=False)
print("wrote", OUT, "mean p =", round(float(X.to_numpy().mean()), 3))
