#!/usr/bin/env python3
"""Step 6: Review Packets, Technical Triage, and Eligible Pair Pool Manifest Seal.

Delegates to b3_step6_packet_tool.py to maintain strict operational separation
between automated technical triage and independent dual human review.
Addresses audit finding F01.
"""

import argparse
from pathlib import Path
import sys

from b3_step6_packet_tool import DEFAULT_RELEASE_DIR, run_step6

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Step 6: Review packets, technical triage, and pool seal")
    parser.add_argument("--release-dir", type=Path, default=DEFAULT_RELEASE_DIR, help="Output release directory")
    args = parser.parse_args()
    run_step6(args.release_dir)
