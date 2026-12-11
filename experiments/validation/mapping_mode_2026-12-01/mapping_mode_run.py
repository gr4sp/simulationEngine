"""One mapping-mode run (public regime) with the current build and settings (v0.3.6).

Copies simulationSettings/ into OUT_DIR/simulationSettings, sets startDate 1920-01-01 and endDate 2000-01-01 in the
copied VIC.yaml (nothing else changes: mapping mode runs to startDateSpotMarket, 1999-01-01) and runs one seed with
build/classes/java/main. The outputs (OUT_DIR/csv/VIC/) are what r15_final.py --run and r15_figures.py --article read.
Mapping mode does not draw random numbers for the mapped years, so the seed does not change 1920-1998.

Usage (from the repository root; build first: ./gradlew compileJava copyRuntimeLibs; database as setup.ps1 loads it):
  python experiments/validation/mapping_mode_2026-12-01/mapping_mode_run.py OUT_DIR [SEED=1]
"""
import glob
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir, os.pardir))
START, END = "1920-01-01", "2000-01-01"


def run(out, seed=1):
    out = os.path.abspath(out)
    if glob.glob(os.path.join(out, "csv", "VIC", f"VICSimDataYearSummary_seed_{seed}.csv")):
        print(f"{out}: already run")
        return out
    shutil.rmtree(out, ignore_errors=True)
    for sub in ("csv", "plots", "logs"):
        os.makedirs(os.path.join(out, sub))
    st = os.path.join(out, "simulationSettings")
    shutil.copytree(os.path.join(REPO, "simulationSettings"), st)
    y = open(os.path.join(st, "VIC.yaml"), encoding="utf8").read()
    y, n1 = re.subn(r"(?m)^(\s*startDate:)\s*\S+", rf"\g<1> {START}", y, count=1)
    y, n2 = re.subn(r"(?m)^(\s*endDate:)\s*\S+", rf"\g<1> {END}", y, count=1)
    assert n1 == n2 == 1, "startDate / endDate not found in VIC.yaml"
    open(os.path.join(st, "VIC.yaml"), "w", encoding="utf8").write(y)
    sep = ";" if os.name == "nt" else ":"
    b = os.path.join(REPO, "build")
    cp = sep.join([os.path.join(b, "classes", "java", "main"), os.path.join(b, "resources", "main"),
                   os.path.join(b, "runtime-libs", "*")])
    with open(os.path.join(out, "stdout.txt"), "w") as log:
        subprocess.run(["java", "-Xmx3g", "-cp", cp, "core.Gr4spSim", "-seed", str(seed)], cwd=out, stdout=log,
                       stderr=subprocess.STDOUT, check=True)
    for keep in ("plots", "logs"):
        shutil.rmtree(os.path.join(out, keep), ignore_errors=True)
    print(f"{out}: done")
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)
