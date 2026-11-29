# Spun-thermosiphon radiators for orbital data centers: TEA results

## Conventions

- Real 2026 US dollars (pre-tax). Canadian figures converted at the fx rate below.
- Unit costs are entered at NOAK (Nth of a kind). The cost of getting there is shown separately with Wright's-law learning curves.
- **Boundary:** Heat-rejection subsystem from the chips' cold plates to space: radiator hardware, its launch mass, and the customer-side costs each architecture causes (solar for pumps; spin control, propellant, despun optics and a power bus to the rim racks for a spinning vehicle). Excludes compute, bus and the cold plates themselves.
- **Functional units:** $ per kW of heat rejection per year (installed in orbit incl. launch, annualized over the satellite life at the customer rate).
- Company discount rate 10%, customer discount rate 8%, horizon 15 years.

## Headline

| Metric | Value |
|---|---|
| NPV | -$38.0M |
| IRR | 3% |
| Probability NPV > 0 (Monte Carlo) | 36% |
| Peak cash need | $187.7M |
| Cash breakeven year | 15 |
| Revenue in final year | $325.3M |
| NOAK reached in year | 11 |
| Extra cost paid while learning (FOAK to NOAK) | $88.1M |
| NPV if costs started at NOAK (no learning period) | -$4.9M |

## Customer cost vs BAU

**MW class (Stampede-like)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $947 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,115 | 1.18x |
| Loop heat pipes | $1,723 | 1.82x |
| Spun thermosiphon if priced at NOAK cost | $1,070 | 1.13x |

Installed cost incl. launch at $500/kg, annualized over 5 years. At this launch price the value-based price is below our NOAK cost, so this class is NOT served.

**500 kW class (next-generation satellite)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $987 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,161 | 1.18x |
| Loop heat pipes | $1,675 | 1.70x |
| Spun thermosiphon if priced at NOAK cost | $1,082 | 1.10x |

Installed cost incl. launch at $500/kg, annualized over 5 years. At this launch price the value-based price is below our NOAK cost, so this class is NOT served.

## FOAK to NOAK

Cost multiplier vs the incumbent's cost for each component (1.00 = incumbent).

| Component | FOAK | NOAK |
|---|---|---|
| hardware | 2.81 | 0.64 |
| qa | 2.81 | 0.64 |
| integration | 1.88 | 0.64 |

## Cash flow

| Year | Phase | Revenue | Gross profit | Operating cost | EBIT | Cumulative | Cost vs incumbent |
|---|---|---|---|---|---|---|---|
| 1 | R&D | $0 | $0 | $12.0M | -$12.0M | -$12.0M | 2.76 |
| 2 | R&D | $0 | $0 | $12.0M | -$12.0M | -$24.0M | 2.76 |
| 3 | R&D | $0 | $0 | $20.0M | -$20.0M | -$44.0M | 2.76 |
| 4 | commercial | $0 | $0 | $8.0M | -$8.0M | -$52.0M | 2.76 |
| 5 | commercial | $0 | $0 | $8.0M | -$8.0M | -$60.0M | 2.76 |
| 6 | commercial | $0 | $0 | $8.0M | -$8.0M | -$68.0M | 2.76 |
| 7 | commercial | $0 | $0 | $8.0M | -$8.0M | -$76.0M | 2.76 |
| 8 | commercial | $0 | $0 | $8.0M | -$8.0M | -$84.0M | 2.76 |
| 9 | commercial | $0 | $0 | $8.0M | -$8.0M | -$92.0M | 2.76 |
| 10 | commercial | $20.6M | -$64.4M | $8.0M | -$72.4M | -$164.4M | 2.76 |
| 11 | commercial | $65.3M | -$15.2M | $8.0M | -$23.2M | -$187.7M | 0.89 |
| 12 | commercial | $102.9M | $21.9M | $8.0M | $13.9M | -$173.8M | 0.64 |
| 13 | commercial | $157.7M | $44.3M | $8.0M | $36.3M | -$137.5M | 0.64 |
| 14 | commercial | $237.1M | $78.2M | $8.0M | $70.2M | -$67.2M | 0.64 |
| 15 | commercial | $325.3M | $119.3M | $8.0M | $111.3M | $44.1M | 0.64 |

Revenue in the final year by stream:

- MW class (Stampede-like): $159.8M (49%)
- 500 kW class (next-generation satellite): $122.3M (38%)
- Rack class (Suncatcher-like): $43.1M (13%)

## Break-evens

| Question | Answer | Base input |
|---|---|---|
| Price discount at which NPV = 0 | 0.114 | 0.15 |
| Orbital compute deployed in 2030 (MW) for NPV = 0 | no crossing in range | 80 |
| Spin-compatible share of MW-class vehicles for NPV = 0 | no crossing in range | 0.6 |
| 2030 launch price ($/kg) at which NPV = 0 | 640 | 800 |
| Launch price ($/kg) above which the MW-class spun thermosiphon (at NOAK cost) stops beating the best alternative | 642 | 500 |

## Sensitivity (one input at a time)

![Tornado](tornado.png)

| Input | Low | NPV at low | High | NPV at high |
|---|---|---|---|---|
| `trade.pl_extra` | 122 | -$66.8M | 1,217 | $196.9M |
| `company.price_discount` | 0.05 | $74.0M | 0.3 | -$76.8M |
| `launch.usd_per_kg_2030` | 300 | $49.4M | 2,000 | -$92.8M |
| `trade.pl_cost_mid` | 826 | -$55.1M | 1,908 | $79.7M |
| `trade.pl_cost_mw` | 730 | -$60.5M | 1,460 | $66.5M |
| `launch.decline` | 0.05 | -$76.8M | 0.25 | $19.1M |
| `trade.lhp_cost` | 1,435 | -$77.0M | 7,651 | $4.1M |
| `trade.ours_extra_rack` | 883 | $19.9M | 4,906 | -$49.2M |
| `trade.ours_extra_mid` | 198 | $3.2M | 993 | -$55.1M |
| `company.commercial_opex` | 4,000,000 | -$17.5M | 15,000,000 | -$73.8M |
| `trade.ours_kg_mw` | 6.23 | -$5.3M | 8.35 | -$57.5M |
| `company.rd_opex` | 6,000,000 | -$23.1M | 25,000,000 | -$70.3M |
| `learning.noak_experience` | 50 | -$25.9M | 300 | -$72.2M |
| `odc.growth` | 0.2 | -$78.6M | 0.6 | -$33.6M |
| `trade.ours_cost_mid` | 451 | -$9.9M | 813 | -$50.8M |

## Monte Carlo

2,000 draws, triangular distribution on every input with a range.

| P10 | P50 | P90 | P(NPV > 0) |
|---|---|---|---|
| -$124.0M | -$48.6M | $235.0M | 36% |

![Monte Carlo](monte_carlo.png)

## Kill metrics

| Metric | Value | Threshold | Passes |
|---|---|---|---|
| MW class: our installed cost at NOAK / best non-spun alternative | 0.96 x (<=0.85 to pass) | 0.85 | no |
| MW class: NOAK product cost / pumped-loop cost | 0.64 x (<=0.70 to pass) | 0.70 | yes |
| Spin-compatible share of orbital compute (kW-weighted) | 0.29 fraction | 0.25 | yes |
| Revenue at full scale vs big-enough line | 0.33 x | 1.00 | no |
| Probability NPV > 0 | 36% | 50% | no |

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

