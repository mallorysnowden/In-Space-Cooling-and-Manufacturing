# Spun-thermosiphon radiators for orbital data centers: TEA results

## Conventions

- Real 2026 US dollars (pre-tax). Canadian figures converted at the fx rate below.
- Unit costs are entered at NOAK (Nth of a kind). The cost of getting there is shown separately with Wright's-law learning curves.
- **Boundary:** Heat-rejection subsystem from the IT-coolant loop to space: radiator hardware, its launch mass, and the customer-side costs each architecture causes (solar for pumps; spin control, propellant and despun optics for a spinning vehicle). Excludes compute, bus and the IT loop itself.
- **Functional units:** $ per kW of heat rejection per year (installed in orbit incl. launch, annualized over the satellite life at the customer rate).
- Company discount rate 10%, customer discount rate 8%, horizon 15 years.

## Headline

| Metric | Value |
|---|---|
| NPV | -$53.9M |
| IRR | -3% |
| Probability NPV > 0 (Monte Carlo) | 27% |
| Peak cash need | $184.6M |
| Cash breakeven year | not within horizon |
| Revenue in final year | $327.9M |
| NOAK reached in year | 13 |
| Extra cost paid while learning (FOAK to NOAK) | $79.8M |
| NPV if costs started at NOAK (no learning period) | -$27.8M |

## Customer cost vs BAU

**MW class (Stampede-like)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $1,080 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,271 | 1.18x |
| Loop heat pipes | $1,947 | 1.80x |
| Spun thermosiphon if priced at NOAK cost | $1,217 | 1.13x |

Installed cost incl. launch at $500/kg, annualized over 5 years. At this launch price the value-based price is below our NOAK cost, so this class is NOT served.

**500 kW class (next-generation satellite)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $1,116 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,313 | 1.18x |
| Loop heat pipes | $1,900 | 1.70x |
| Spun thermosiphon if priced at NOAK cost | $1,302 | 1.17x |

Installed cost incl. launch at $500/kg, annualized over 5 years. At this launch price the value-based price is below our NOAK cost, so this class is NOT served.

## FOAK to NOAK

Cost multiplier vs the incumbent's cost for each component (1.00 = incumbent).

| Component | FOAK | NOAK |
|---|---|---|
| hardware | 2.82 | 0.64 |
| qa | 2.82 | 0.64 |
| integration | 1.89 | 0.64 |

## Cash flow

| Year | Phase | Revenue | Gross profit | Operating cost | EBIT | Cumulative | Cost vs incumbent |
|---|---|---|---|---|---|---|---|
| 1 | R&D | $0 | $0 | $12.0M | -$12.0M | -$12.0M | 2.73 |
| 2 | R&D | $0 | $0 | $12.0M | -$12.0M | -$24.0M | 2.73 |
| 3 | R&D | $0 | $0 | $20.0M | -$20.0M | -$44.0M | 2.73 |
| 4 | commercial | $0 | $0 | $8.0M | -$8.0M | -$52.0M | 2.73 |
| 5 | commercial | $0 | $0 | $8.0M | -$8.0M | -$60.0M | 2.73 |
| 6 | commercial | $0 | $0 | $8.0M | -$8.0M | -$68.0M | 2.73 |
| 7 | commercial | $0 | $0 | $8.0M | -$8.0M | -$76.0M | 2.73 |
| 8 | commercial | $0 | $0 | $8.0M | -$8.0M | -$84.0M | 2.73 |
| 9 | commercial | $0 | $0 | $8.0M | -$8.0M | -$92.0M | 2.73 |
| 10 | commercial | $0 | $0 | $8.0M | -$8.0M | -$100.0M | 2.73 |
| 11 | commercial | $7.6M | -$21.4M | $8.0M | -$29.4M | -$129.4M | 2.73 |
| 12 | commercial | $65.2M | -$47.2M | $8.0M | -$55.2M | -$184.6M | 1.28 |
| 13 | commercial | $155.5M | $25.8M | $8.0M | $17.8M | -$166.7M | 0.65 |
| 14 | commercial | $236.8M | $57.4M | $8.0M | $49.4M | -$117.3M | 0.64 |
| 15 | commercial | $327.9M | $95.4M | $8.0M | $87.4M | -$29.9M | 0.64 |

Revenue in the final year by stream:

- MW class (Stampede-like): $166.7M (51%)
- 500 kW class (next-generation satellite): $117.0M (36%)
- Rack class (Suncatcher-like): $44.2M (13%)

## Break-evens

| Question | Answer | Base input |
|---|---|---|
| Price discount at which NPV = 0 | 0.0842 | 0.15 |
| Orbital compute deployed in 2030 (MW) for NPV = 0 | no crossing in range | 80 |
| Spin-compatible share of MW-class vehicles for NPV = 0 | no crossing in range | 0.6 |
| 2030 launch price ($/kg) at which NPV = 0 | 451 | 800 |
| Launch price ($/kg) above which the MW-class spun thermosiphon (at NOAK cost) stops beating the best alternative | 681 | 500 |

## Sensitivity (one input at a time)

![Tornado](tornado.png)

| Input | Low | NPV at low | High | NPV at high |
|---|---|---|---|---|
| `trade.pl_extra` | 120 | -$83.6M | 1,200 | $155.7M |
| `trade.pl_cost_mw` | 800 | -$72.9M | 1,600 | $51.1M |
| `company.price_discount` | 0.05 | $43.2M | 0.3 | -$76.8M |
| `trade.pl_cost_mid` | 885 | -$65.8M | 2,043 | $48.8M |
| `launch.usd_per_kg_2030` | 300 | $23.0M | 2,000 | -$76.8M |
| `trade.ours_extra_rack` | 900 | -$4.6M | 5,002 | -$91.8M |
| `launch.decline` | 0.05 | -$76.8M | 0.25 | $3.6M |
| `trade.lhp_cost` | 1,500 | -$99.9M | 8,000 | -$27.8M |
| `company.commercial_opex` | 4,000,000 | -$33.4M | 15,000,000 | -$89.7M |
| `spin.compat_rack` | 0.0 | -$91.8M | 0.3 | -$38.5M |
| `company.rd_opex` | 6,000,000 | -$39.0M | 25,000,000 | -$86.2M |
| `trade.ours_cost_rack` | 524 | -$42.5M | 944 | -$88.1M |
| `learning.noak_experience` | 50 | -$44.4M | 300 | -$89.0M |
| `trade.ours_kg_mw` | 7.09 | -$26.3M | 9.5 | -$70.8M |
| `trade.ours_cost_mw` | 520 | -$34.5M | 935 | -$73.7M |

## Monte Carlo

2,000 draws, triangular distribution on every input with a range.

| P10 | P50 | P90 | P(NPV > 0) |
|---|---|---|---|
| -$145.0M | -$69.8M | $168.7M | 27% |

![Monte Carlo](monte_carlo.png)

## Kill metrics

| Metric | Value | Threshold | Passes |
|---|---|---|---|
| MW class: our installed cost at NOAK / best non-spun alternative | 0.96 x (<=0.85 to pass) | 0.85 | no |
| MW class: NOAK product cost / pumped-loop cost | 0.64 x (<=0.70 to pass) | 0.70 | yes |
| Spin-compatible share of orbital compute (kW-weighted) | 0.29 fraction | 0.25 | yes |
| Revenue at full scale vs big-enough line | 0.33 x | 1.00 | no |
| Probability NPV > 0 | 27% | 50% | no |

## Scorecard

Economics is scored from P(NPV > 0); the rest are judgment scores set in the inputs file.

| Category | Weight | Score |
|---|---|---|
| impact | 20% | 3 |
| breakthrough | 20% | 4 |
| feasibility | 15% | 3 |
| economics | 15% | 2 |
| scalability | 10% | 4 |
| demand | 10% | 2 |
| white space | 5% | 3 |
| validation | 5% | 4 |
| **Weighted total** | | **3.10** |

## Notes

- Cash flow is EBIT: no taxes, working capital, capital equipment or terminal value (as the other moonshot TEAs).
- Price is value-based on the customer's installed thermal-subsystem cost (hardware + customer-side extras + launch), so falling launch prices change which vehicle classes we can serve.
- Per-kW costs and masses come from space_tea at the base IT boundary (70/60 degC coolant); see space_tea/RESULTS.md.
- Year 1 = 2027. Rack-class (Suncatcher-like) clusters rarely pay off: four despun optical terminals cost more than the radiator saves.

