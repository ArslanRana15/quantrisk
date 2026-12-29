from mcp.server.fastmcp import FastMCP

from risk import analyse, load, stress

server = FastMCP("QuantRisk")


@server.tool()
def scenario(weight_pct: float, shock_pct: float) -> dict:
    """Change in CAD on a 100,000 portfolio if asset A alone moves.
    Use percentage points: 40 means 40%, -10 means a 10% fall."""
    change = stress(weight_pct / 100, shock_pct / 100)
    return {"weight_pct": weight_pct, "shock_pct": shock_pct,
            "change_cad": round(change, 2)}


@server.tool()
def summary(weight_pct: float) -> dict:
    """Risk metrics for the simulated portfolio, as decimals.
    weight_pct is the weight of asset A in percentage points."""
    return analyse(load(), weight_pct / 100)


if __name__ == "__main__":
    server.run(transport="stdio")
