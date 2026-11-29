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
| NPV | $33.5M |
| IRR | 15% |
| Probability NPV > 0 (Monte Carlo) | 57% |
| Peak cash need | $98.2M |
| Cash breakeven year | 13 |
| Revenue in final year | $355.2M |
| NOAK reached in year | 11 |
| Extra cost paid while learning (FOAK to NOAK) | $30.9M |
| NPV if costs started at NOAK (no learning period) | $49.1M |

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
| Spun thermosiphon if priced at NOAK cost | $909 | 0.92x |

Installed cost incl. launch at $500/kg, annualized over 5 years. 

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
| 1 | R&D | $0 | $0 | $12.0M | -$12.0M | -$12.0M | 2.78 |
| 2 | R&D | $0 | $0 | $12.0M | -$12.0M | -$24.0M | 2.78 |
| 3 | R&D | $0 | $0 | $20.0M | -$20.0M | -$44.0M | 2.78 |
| 4 | commercial | $295,779 | -$751,499 | $8.0M | -$8.8M | -$52.8M | 2.78 |
| 5 | commercial | $1.4M | -$2.5M | $8.0M | -$10.5M | -$63.3M | 2.46 |
| 6 | commercial | $5.0M | -$5.6M | $8.0M | -$13.6M | -$76.8M | 1.89 |
| 7 | commercial | $10.3M | -$3.6M | $8.0M | -$11.6M | -$88.4M | 1.33 |
| 8 | commercial | $15.6M | $563,082 | $8.0M | -$7.4M | -$95.9M | 1.03 |
| 9 | commercial | $23.2M | $5.7M | $8.0M | -$2.3M | -$98.2M | 0.85 |
| 10 | commercial | $34.1M | $13.1M | $8.0M | $5.1M | -$93.1M | 0.73 |
| 11 | commercial | $81.4M | $25.2M | $8.0M | $17.2M | -$75.9M | 0.64 |
| 12 | commercial | $122.1M | $43.6M | $8.0M | $35.6M | -$40.3M | 0.64 |
| 13 | commercial | $180.5M | $70.7M | $8.0M | $62.7M | $22.5M | 0.64 |
| 14 | commercial | $264.2M | $110.5M | $8.0M | $102.5M | $125.0M | 0.64 |
| 15 | commercial | $355.2M | $155.9M | $8.0M | $147.9M | $272.9M | 0.64 |

Revenue in the final year by stream:

- MW class (Stampede-like): $159.8M (45%)
- 500 kW class (next-generation satellite): $146.0M (41%)
- Rack class (Suncatcher-like): $49.4M (14%)

## Break-evens

| Question | Answer | Base input |
|---|---|---|
| Price discount at which NPV = 0 | 0.184 | 0.15 |
| Orbital compute deployed in 2030 (MW) for NPV = 0 | 57.2 | 80 |
| Spin-compatible share of MW-class vehicles for NPV = 0 | no crossing in range | 0.6 |
| 2030 launch price ($/kg) at which NPV = 0 | 1,143 | 800 |
| Launch price ($/kg) above which the MW-class spun thermosiphon (at NOAK cost) stops beating the best alternative | 642 | 500 |

## Sensitivity (one input at a time)

![Tornado](tornado.png)

| Input | Low | NPV at low | High | NPV at high |
|---|---|---|---|---|
| `trade.pl_extra` | 122 | -$23.3M | 1,217 | $261.8M |
| `company.price_discount` | 0.05 | $142.6M | 0.3 | -$97.8M |
| `trade.pl_cost_mid` | 826 | -$26.2M | 1,908 | $141.7M |
| `odc.growth` | 0.2 | -$57.2M | 0.6 | $106.8M |
| `odc.mw_first_year` | 30 | -$42.2M | 200 | $113.7M |
| `launch.usd_per_kg_2030` | 300 | $84.5M | 2,000 | -$48.1M |
| `launch.decline` | 0.05 | -$43.6M | 0.25 | $76.7M |
| `trade.pl_cost_mw` | 730 | $7.6M | 1,460 | $124.8M |
| `spin.compat_mid` | 0.1 | -$8.9M | 0.5 | $101.9M |
| `trade.ours_extra_mid` | 198 | $67.8M | 991 | -$37.8M |
| `trade.lhp_cost` | 1,435 | -$28.3M | 7,651 | $62.7M |
| `spin.compat_rack` | 0.0 | $7.3M | 0.3 | $84.2M |
| `trade.ours_extra_rack` | 883 | $78.4M | 4,904 | $7.3M |
| `company.rd_years` | 2 | $67.8M | 4 | -$2.9M |
| `trade.ours_cost_mid` | 420 | $53.1M | 756 | -$6.1M |

## Monte Carlo

2,000 draws, triangular distribution on every input with a range.

| P10 | P50 | P90 | P(NPV > 0) |
|---|---|---|---|
| -$92.9M | $27.2M | $367.6M | 57% |

![Monte Carlo](monte_carlo.png)

## Kill metrics

| Metric | Value | Threshold | Passes |
|---|---|---|---|
| MW class: our installed cost at NOAK / best non-spun alternative | 0.96 x (<=0.85 to pass) | 0.85 | no |
| MW class: NOAK product cost / pumped-loop cost | 0.64 x (<=0.70 to pass) | 0.70 | yes |
| Spin-compatible share of orbital compute (kW-weighted) | 0.29 fraction | 0.25 | yes |
| Revenue at full scale vs big-enough line | 0.36 x | 1.00 | no |
| Probability NPV > 0 | 57% | 50% | yes |

## Scorecard

Economics is scored from P(NPV > 0); the rest are judgment scores set in the inputs file.

| Category | Weight | Score |
|---|---|---|
| impact | 20% | 3 |
| breakthrough | 20% | 4 |
| feasibility | 15% | 3 |
| economics | 15% | 3 |
| scalability | 10% | 4 |
| demand | 10% | 2 |
| white space | 5% | 3 |
| validation | 5% | 4 |
| **Weighted total** | | **3.25** |

## Notes

- Cash flow is EBIT: no taxes, working capital, capital equipment or terminal value (as the other moonshot TEAs).
- Price is value-based on the customer's installed thermal-subsystem cost (hardware + customer-side extras + launch), so falling launch prices change which vehicle classes we can serve.
- Per-kW costs and masses come from space_tea at the base IT boundary (70/60 degC coolant); see space_tea/RESULTS.md.
- Year 1 = 2027. Rack-class (Suncatcher-like) clusters rarely pay off: four despun optical terminals cost more than the radiator saves.

