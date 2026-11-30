"""Run the Step 6 canonical-B2 rerun into a separate output root.

Usage: python _step6_canonical.py <out_root>

Loads STEP6_supervised_anchors/src/rerun_step6_canonical_b2.py unchanged and only redirects
its OUT_ROOT, so the tracked outputs under STEP6_supervised_anchors/runs are not overwritten.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "STEP6_supervised_anchors" / "src" / "rerun_step6_canonical_b2.py"


def main() -> None:
    out_root = Path(sys.argv[1]).resolve()
    spec = importlib.util.spec_from_file_location("rerun_step6", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.OUT_ROOT = out_root
    sys.argv = [str(SCRIPT), "--mode", "canonical"]
    mod.main()


if __name__ == "__main__":
    main()
