"""R19 point 5, second part: every input that differs between the original run and v0.3.5.

The original's inputs are described by tag v0.1-article (Angela, 3 Dec: option (a); the pinned run's own settings are
not recorded, and the tag's rerun matches it over 1998-2019 within 0.08 $/MWh: original_run.md). Compared, from git:
  1. settings files read by v0.3.5 that v0.1-article does not have (simulationSettings/*.csv), each with its setting,
     what it holds and its source from INPUTS.md section 2;
  2. every key of VIC.yaml and VICfuture.yaml (VICfuture.yaml applies from the base year 2019) whose value differs, was
     added or was removed, with both values;
  3. database tables: those v0.3.5 reads that v0.1-article does not.
Rules (offer rules, imports, outages, losses, tariffs) changed with the code; they are listed in ASSUMPTIONS.md and
INPUTS.md and are not repeated here.

Usage: python experiments/validation/r19_inputs.py   (from the repository root)
Writes experiments/validation/r19_comparison_2026-12-03/r19_inputs.md and r19_inputs_yaml.csv.
"""
import os
import re
import subprocess

import pandas as pd
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir))
OUT = os.path.join(HERE, "r19_comparison_2026-12-03")
TAG = "v0.1-article"


def git(*a):
    return subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, check=True).stdout


def flat(d, p=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(flat(v, f"{p}.{k}" if p else str(k)))
    else:
        out[p] = d
    return out


def inputs_rows():
    rows, sec = {}, None
    for line in open(os.path.join(REPO, "INPUTS.md"), encoding="utf-8"):
        if line.startswith("## "):
            sec = line
        if sec and sec.startswith("## 2.") and line.startswith("| `"):
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            rows[c[0].strip("`")] = c
    return rows


def main():
    L = ["# R19 point 5: inputs that differ between the original run and v0.3.5 (written by `r19_inputs.py`)", "",
         f"The original's inputs as at tag `{TAG}` (its own settings are not recorded; see `original_run.md`). v0.3.5 = "
         "this branch's `simulationSettings/`. Rules changed in the code (offers, imports, outages, losses, tariff "
         "build-up) are in `ASSUMPTIONS.md` and `INPUTS.md`.", ""]

    # 1. settings files
    added = [l.split("\t")[1] for l in git("diff", "--name-status", TAG, "HEAD", "--", "simulationSettings").splitlines()
             if l.startswith("A\t") and l.endswith(".csv") and "/legacy/" not in l]
    vic = open(os.path.join(REPO, "simulationSettings", "VIC.yaml"), encoding="utf-8").read()
    reg = inputs_rows()
    L += ["## 1. Settings files read by v0.3.5 and absent from the original", "",
          "Read = the file is named by an active (uncommented) key of `VIC.yaml`. In the original each was absent: the "
          "model used a database table, a YAML value or a code rule instead (column 'What', from `INPUTS.md`).", "",
          "| File | Read in the v0.3.5 base case (yes/no) | Setting | What (INPUTS.md) | Source in v0.3.5 (INPUTS.md) |",
          "|---|---|---|---|---|"]
    for f in added:
        name = os.path.basename(f)
        read = bool(re.search(r"^\s*[A-Za-z]+:\s*" + re.escape(name) + r"\s*(#.*)?$", vic, re.M))
        r = reg.get(name)
        L.append(f"| `{name}` | {'yes' if read else 'no'} | {r[1] if r else '-'} | {r[2] if r else 'not in INPUTS.md'} | "
                 f"{r[3] if r else '-'} |")

    # 2. YAML keys
    yrows = []
    for fn in ("VIC.yaml", "VICfuture.yaml"):
        old = flat(yaml.safe_load(git("show", f"{TAG}:simulationSettings/{fn}")))
        new = flat(yaml.safe_load(open(os.path.join(REPO, "simulationSettings", fn), encoding="utf-8")))
        for k in sorted(set(old) | set(new)):
            o, n = old.get(k, "(absent)"), new.get(k, "(absent)")
            if str(o) != str(n):
                yrows.append({"file": fn, "key": k, "original (v0.1-article)": o, "v0.3.5": n,
                              "change": "added" if k not in old else "removed" if k not in new else "changed"})
    Y = pd.DataFrame(yrows)
    Y.to_csv(os.path.join(OUT, "r19_inputs_yaml.csv"), index=False)
    L += ["", "## 2. YAML keys that differ", "",
          f"{len(Y)} keys: " + ", ".join(f"{(Y.change == c).sum()} {c}" for c in ("changed", "added", "removed")) +
          " (`r19_inputs_yaml.csv` lists all). Changed values:", "",
          "| File | Key | Original (v0.1-article) | v0.3.5 |", "|---|---|---|---|"]
    for _, r in Y[Y.change == "changed"].iterrows():
        L.append(f"| {r.file} | `{r.key}` | {r['original (v0.1-article)']} | {r['v0.3.5']} |")
    L += ["", "Added keys (absent from the original), VIC.yaml:", "",
          ", ".join(f"`{k}`" for k in Y[(Y.change == "added") & (Y.file == "VIC.yaml")].key), "",
          "Removed keys (in the original only), VIC.yaml:", "",
          ", ".join(f"`{k}`" for k in Y[(Y.change == "removed") & (Y.file == "VIC.yaml")].key) or "none", ""]

    # 3. database tables
    def tables(rev):
        src = git("show", f"{rev}:src/core/LoadData.java")
        return set(re.findall(r"FROM\s+([a-z_]+)", src))
    t_old, t_new = tables(TAG), tables("HEAD")
    L += ["## 3. Database tables", "",
          f"Tables named in `LoadData.java` FROM clauses: original {len(t_old)}, v0.3.5 {len(t_new)}. Read by v0.3.5 only: "
          + (", ".join(f"`{t}`" for t in sorted(t_new - t_old)) or "none") + ". Read by the original only: "
          + (", ".join(f"`{t}`" for t in sorted(t_old - t_new)) or "none") + ". v0.3.5 also reads the table named by "
          "`historicConsumptionTable` (`consumption_aes_vic`, 1990-1998, mapping mode). Both read the snapshot "
          "DB-2021-8-21 (v0.3.5 adds that one table, DB-2026-12-02).", ""]
    open(os.path.join(OUT, "r19_inputs.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
