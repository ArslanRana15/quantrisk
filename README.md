# QuantRisk AI

**Portfolio risk analysis that an AI assistant can use, but never calculates itself.**

QuantRisk AI measures the risk of a three-asset portfolio in Python and exposes the results to AI applications through the Model Context Protocol (MCP). A user asks a question in plain English. The AI selects a tool and its inputs, and Python functions produce the number.

> **Status:** working prototype. The risk calculator and MCP server run end to end and have been connected to Claude Desktop. All market data is simulated.

## Contents

- [Example](#example)
- [What it does](#what-it-does)
- [Architecture](#architecture)
- [Mathematical framework](#mathematical-framework)
- [Results](#results)
- [AI governance](#ai-governance)
- [Limitations](#limitations)
- [Verification](#verification)
- [Getting started](#getting-started)
- [Roadmap](#roadmap)
- [How this was built](#how-this-was-built)

## Example

> **User:** A is 40% of the portfolio and falls 10%. What is the impact?
>
> **Tool call:** `scenario(weight_pct=40, shock_pct=-10)`
>
> **Result:** a loss of CAD 4,000 on a CAD 100,000 portfolio.

## What it does

| Capability | Question it answers |
| --- | --- |
| Portfolio return and value path | How did the portfolio perform over time? |
| Volatility | How much do returns vary from day to day? |
| Value at Risk (95%, one day) | What loss was exceeded on only about 5% of days? |
| Maximum drawdown | What was the worst fall from a previous high? |
| Stress test | What would a specific shock to asset A cost? |
| MCP server | How can an AI assistant request these figures safely? |

**How it supports analysis.** The tool lets someone compare allocations, test a "what if" scenario, and get a consistent answer without writing code. It is meant to support human judgment, not replace it.

## Architecture

```mermaid
flowchart LR
    U["User question"] --> H["AI application"]
    H -->|"proposes tool and inputs"| P["User reviews the request"]
    P -->|"approved"| S["MCP server: server.py"]
    S --> R["Risk calculator: risk.py"]
    D["Simulated prices: prices.csv"] --> R
    R -->|"validated result"| H
```

The AI interprets language and explains results. Python validates inputs and performs every risk calculation.

| File | Purpose |
| --- | --- |
| `risk.py` | Risk calculations and input validation |
| `server.py` | MCP server with two tools, `scenario` and `summary` |
| `check_mcp.py` | Test client that starts the server and calls it |
| `generate.py` | Creates the simulated price data from a fixed seed |
| `prices.csv` | 253 daily prices for assets A, B and C |

## Mathematical framework

### Returns

The simple return of an asset with price $P_t$ is

$$
r_t = \frac{P_t}{P_{t-1}} - 1
$$

The 253 prices give a matrix $R$ of 252 daily returns for 3 assets.

### Portfolio construction

One parameter $a$, the weight of asset A, sets the allocation. The remainder is split 60/40 between B and C:

$$
w = \left(a,\; 0.6(1-a),\; 0.4(1-a)\right), \qquad 0 \le a \le 1
$$

The weights always sum to 1. The vector of daily portfolio returns is $Rw$.

### Compounded value

Starting from $V_0 = 1$, where $r_s$ is now the portfolio's return on day $s$:

$$
V_t = \prod_{s=1}^{t} (1 + r_s)
$$

### Volatility

Let $X$ be $R$ with each column's mean subtracted, and let $T$ be the number of return observations. The sample covariance matrix is

$$
\Sigma = \frac{X^\top X}{T-1}
$$

The centred portfolio returns are $Xw$, so the portfolio variance follows directly:

$$
\sigma_p^2 = \frac{(Xw)^\top (Xw)}{T-1} = w^\top \Sigma w
$$

This is a squared length divided by a positive number, so it can never be negative. The off-diagonal terms of $\Sigma$ capture how assets move together, which is why diversification can reduce risk.

Annual volatility uses 252 trading days and assumes daily returns are uncorrelated with constant variance:

$$
\sigma_{\text{annual}} = \sigma_p \sqrt{252}
$$

### Value at Risk

Historical VaR is the 95th percentile of the observed daily losses, with linear interpolation between observations. $Q$ denotes the quantile function:

$$
\text{VaR}_{95} = Q_{0.95}(-r)
$$

It makes no assumption that returns follow a normal distribution.

### Maximum drawdown

$$
\text{MDD} = \min_t \left( \frac{V_t}{\max_{s \le t} V_s} - 1 \right)
$$

### Stress test

For a portfolio of value $V$ and a shock $s$ to asset A alone:

$$
\Delta V = V \, a \, s
$$

This is a hypothetical event, so no probability is attached to it.

## Results

Simulated data, 252 daily returns:

| Weight in A | Total return | Annual volatility | Daily VaR (95%) | Maximum drawdown |
| --- | --- | --- | --- | --- |
| 40% | 11.89% | 9.40% | 0.94% | -7.68% |
| 50% | 11.85% | 10.18% | 0.99% | -9.06% |
| 80% | 11.59% | 13.20% | 1.21% | -13.14% |

Moving from 40% to 80% in one asset left the total return almost unchanged but raised every measure of risk. Looking at return alone would hide that.

## AI governance

The guiding principle is a clear division of responsibility: **the AI handles language, code handles numbers, and a person stays accountable for the decision.**

### Controls in place

| Risk | Control |
| --- | --- |
| The AI invents or miscalculates a figure | Risk metrics are computed in Python and returned as structured data |
| Invalid inputs | Weights outside 0% to 100% and shocks outside -100% to +100% are rejected with an error |
| The AI misreads the question | In Claude Desktop, the user can review the tool and its inputs before approving the call |
| Too much access | The server offers only two tools. Neither can place trades, change files or read other data |
| Exposure of confidential data | The project contains only simulated prices |
| Results that cannot be reproduced | The data comes from a fixed random seed, and the source is public |

### Needed before use with real data

The following are **not** implemented:

- User authentication and role-based access
- An audit log of questions, tool calls and results
- Approval of the AI provider, since questions and tool results are sent to it
- Data classification, retention and privacy rules
- Independent validation of the models
- Ongoing evaluation of how accurately the AI chooses tools and inputs

## Limitations

**Data and model**

- Prices are simulated and do not represent real securities.
- One year of data leaves only about 13 observations beyond the 95% VaR.
- VaR shows where the worst 5% of days begin, not how severe they are.
- Past volatility and correlation may not hold in the future, especially in a crisis.
- The portfolio is rebalanced daily with no trading costs, taxes or liquidity limits.
- The stress test moves asset A only and does not model knock-on effects on B or C.

**AI**

- A tool call can have valid inputs and still misrepresent the question. "Drops by ten" could mean 10% or $10.
- The AI may explain a correct number poorly, or with too much confidence.
- Input checks catch impossible values, not misunderstood ones.

This project is educational. It is not financial advice and is not suitable for investment decisions.

## Verification

- **Volatility** was calculated two ways, from the covariance matrix and directly from portfolio returns, and the results match.
- **Drawdown, compounding and the stress test** match examples worked out by hand.
- **The MCP connection** is checked by `check_mcp.py`, which confirms that a valid request returns -4,000 and that a 140% weight is rejected.

An automated unit test suite is the next milestone.

## Getting started

Requires Python 3.13. On macOS or Linux:

```bash
git clone https://github.com/ArslanRana15/quantrisk.git
cd quantrisk
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install numpy pandas "mcp==1.29.0"
python risk.py
python check_mcp.py
```

To use it from Claude Desktop, open **Settings > Developer > Edit Config** and add the server to any existing settings, using full paths:

```json
{
  "mcpServers": {
    "quantrisk": {
      "command": "/full/path/to/quantrisk/.venv/bin/python",
      "args": ["/full/path/to/quantrisk/server.py"]
    }
  }
}
```

Quit and reopen Claude Desktop, then ask a question in a new chat.

## Roadmap

- [ ] Automated unit tests
- [ ] Expected Shortfall, to measure the average loss beyond VaR
- [ ] Shocks to all three assets, with each one's contribution to the loss
- [ ] A structured evaluation of how the AI handles ambiguous questions

## How this was built

I am a second-year Applied Mathematics student at Queen's University, minoring in Statistics. I built this project while learning Python, following a reference guide and using Claude for much of the code and documentation. My focus is on understanding the mathematics, checking the results, and using AI where it helps without trusting it to do the calculations.
