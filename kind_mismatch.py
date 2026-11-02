"""kind_mismatch.py — Stage 2: compare netlib.classify() against the MCP's own kind table.

Reports disagreements (the MCP is the second source; oracle.json remains the referee for
connectivity facts). Does not change classify() to agree — disagreements are printed.
"""
from __future__ import annotations

import os
import sys

HERE = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, HERE)
import netlib  # our parser

sys.path.insert(0, os.path.abspath(os.path.join(netlib._ROOT, "boardview-mcp", "src")))
from boardview_mcp.context import BoardContext  # BoardContext takes a PATH, not a Board

MCP2MINE = {}
B = netlib.Board(netlib.CAD_PATH)
MCTX = BoardContext(netlib.CAD_PATH)
groups = {}
for ref, comp in B.comps.items():
    mine = netlib.classify(ref, B)
    mcp = MCTX.classified.get(ref, {}).get("kind", "?")
    groups.setdefault((mine, mcp), []).append(ref)

print("refs compared:", len(B.comps))
agree = 0
for (mine, mcp), refs in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0][0], kv[0][1])):
    if mine == mcp:
        agree += len(refs)
print(f"agree (label identical): {agree}")
print("\nlabel pairs (mine -> MCP kind), refs sample:")
for (mine, mcp), refs in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0][0], kv[0][1])):
    flag = "same" if mine == mcp else "DIFF"
    print(f"  {mine:11s} {mcp:22s} {len(refs):5d} {flag}  {sorted(refs)[:10]}")
