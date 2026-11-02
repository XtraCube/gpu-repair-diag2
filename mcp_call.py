"""CLI shim: invoke the boardview-mcp server's ten MCP tools.

`src/boardview_mcp/server.py` registers exactly these functions as the MCP tools,
so calling them through this shim exercises the same code path an MCP client
would take (the `mcp` SDK is not installed here, so the HTTP server cannot run).

Usage:
  python3 diag2/mcp_call.py <tool_name> '<json-args>' [--max N]
  python3 diag2/mcp_call.py --tools
"""
from __future__ import annotations

import json
import os
import sys

from boardview_mcp import load_board
from boardview_mcp.context import BoardContext
from boardview_mcp.tools import (
    board_summary,
    search_components,
    get_component,
    get_net,
    find_connected_components,
    trace_connectivity,
    trace_power_path,
    find_shared_rails,
    export_subgraph,
    evaluate_crossing,
)

BOARD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                                     "MS-V397 REV 10 BOARDVIEW (BDV)(.CAD) .cad"))

TOOLS = {
    "board_summary": board_summary,
    "search_components": search_components,
    "get_component": get_component,
    "get_net": get_net,
    "find_connected_components": find_connected_components,
    "trace_connectivity": trace_connectivity,
    "trace_power_path": trace_power_path,
    "find_shared_rails": find_shared_rails,
    "export_subgraph": export_subgraph,
    "evaluate_crossing": evaluate_crossing,
}


def _trim(obj, limit: int) -> object:
    """Trim long lists so big nets never flood the transcript."""
    if isinstance(obj, dict):
        return {k: _trim(v, limit) for k, v in obj.items()}
    if isinstance(obj, list):
        if len(obj) > limit:
            return {"_truncated_of": len(obj), "head": obj[:limit]}
        return [_trim(v, limit) for v in obj]
    return obj


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] == "--tools":
        print("\n".join(TOOLS))
        return 0
    name = sys.argv[1]
    if name not in TOOLS:
        print("unknown tool: " + name)
        return 2
    args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    ctx = BoardContext(BOARD)
    out = TOOLS[name](ctx, **args)
    print(json.dumps(_trim(out, limit), indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
