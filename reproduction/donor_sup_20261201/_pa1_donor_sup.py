"""PA1 ledger with canonical-B2 Step 6 (as reproduction/_pa1_canonical.py) and donor-bank SUP-LR scores.

Usage: python _pa1_donor_sup.py <step6_canonical_dir> <anchor_dir> <out_dir>

Runs reproduction/_pa1_canonical.py unchanged, except that recompute.py's ANCHOR constant points to <anchor_dir>
(written by export_donor_sup_lr.py), so SUP-LR test scores and its threshold come from the donor-bank fit.
All other arms, thresholds, clusters, bootstrap settings and Holm families are unchanged.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    step6_dir, anchor, out = sys.argv[1:4]
    anchor_rel = Path(anchor).resolve().relative_to(ROOT).as_posix()
    original = importlib.util.spec_from_file_location

    def patched(name, location, *args, **kwargs):
        spec = original(name, location, *args, **kwargs)
        if name == "pa1_recompute":
            exec_module = spec.loader.exec_module

            def exec_and_patch(module):
                exec_module(module)
                module.ANCHOR = anchor_rel
            spec.loader.exec_module = exec_and_patch
        return spec

    importlib.util.spec_from_file_location = patched
    canon = original("pa1_canonical", ROOT / "reproduction" / "_pa1_canonical.py")
    mod = importlib.util.module_from_spec(canon)
    canon.loader.exec_module(mod)
    sys.argv = [sys.argv[0], step6_dir, out]
    mod.main()


if __name__ == "__main__":
    main()
