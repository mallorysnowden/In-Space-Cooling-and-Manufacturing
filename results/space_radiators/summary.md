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
| NPV | $41.6M |
| IRR | 15% |
| Probability NPV > 0 (Monte Carlo) | 57% |
| Peak cash need | $117.9M |
| Cash breakeven year | 13 |
| Revenue in final year | $392.2M |
| NOAK reached in year | 9 |
| Extra cost paid while learning (FOAK to NOAK) | $45.3M |
| NPV if costs started at NOAK (no learning period) | $64.4M |

## Customer cost vs BAU

**MW class (Stampede-like)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $1,080 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,271 | 1.18x |
| Loop heat pipes | $1,947 | 1.80x |
| Spun thermosiphon if priced at NOAK cost | $1,041 | 0.96x |

Installed cost incl. launch at $500/kg, annualized over 5 years. 

**500 kW class (next-generation satellite)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $1,116 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,313 | 1.18x |
| Loop heat pipes | $1,900 | 1.70x |
| Spun thermosiphon if priced at NOAK cost | $1,126 | 1.01x |

Installed cost incl. launch at $500/kg, annualized over 5 years. At this launch price the value-based price is below our NOAK cost, so this class is NOT served.

## FOAK to NOAK

Cost multiplier vs the incumbent's cost for each component (1.00 = incumbent).

| Component | FOAK | NOAK |
|---|---|---|
| hardware | 2.71 | 0.62 |
| qa | 2.71 | 0.62 |
| integration | 1.81 | 0.62 |

## Cash flow

| Year | Phase | Revenue | Gross profit | Operating cost | EBIT | Cumulative | Cost vs incumbent |
|---|---|---|---|---|---|---|---|
| 1 | R&D | $0 | $0 | $12.0M | -$12.0M | -$12.0M | 2.63 |
| 2 | R&D | $0 | $0 | $12.0M | -$12.0M | -$24.0M | 2.63 |
| 3 | R&D | $0 | $0 | $20.0M | -$20.0M | -$44.0M | 2.63 |
| 4 | commercial | $0 | $0 | $8.0M | -$8.0M | -$52.0M | 2.63 |
| 5 | commercial | $0 | $0 | $8.0M | -$8.0M | -$60.0M | 2.63 |
| 6 | commercial | $5.1M | -$14.0M | $8.0M | -$22.0M | -$82.0M | 2.63 |
| 7 | commercial | $10.5M | -$8.0M | $8.0M | -$16.0M | -$98.0M | 1.36 |
| 8 | commercial | $28.3M | -$9.0M | $8.0M | -$17.0M | -$115.0M | 1.00 |
| 9 | commercial | $43.3M | $5.1M | $8.0M | -$2.9M | -$117.9M | 0.73 |
| 10 | commercial | $64.9M | $20.1M | $8.0M | $12.1M | -$105.9M | 0.62 |
| 11 | commercial | $96.1M | $33.3M | $8.0M | $25.3M | -$80.6M | 0.62 |
| 12 | commercial | $140.8M | $52.8M | $8.0M | $44.8M | -$35.8M | 0.62 |
| 13 | commercial | $204.5M | $81.3M | $8.0M | $73.3M | $37.6M | 0.62 |
| 14 | commercial | $295.0M | $122.7M | $8.0M | $114.7M | $152.2M | 0.62 |
| 15 | commercial | $392.2M | $168.7M | $8.0M | $160.7M | $312.9M | 0.62 |

Revenue in the final year by stream:

- MW class (Stampede-like): $199.5M (51%)
- 500 kW class (next-generation satellite): $141.5M (36%)
- Rack class (Suncatcher-like): $51.2M (13%)

## Break-evens

| Question | Answer | Base input |
|---|---|---|
| Price discount at which NPV = 0 | 0.181 | 0.15 |
| Orbital compute deployed in 2030 (MW) for NPV = 0 | 53.7 | 80 |
| Spin-compatible share of MW-class vehicles for NPV = 0 | 0.249 | 0.6 |
| 2030 launch price ($/kg) at which NPV = 0 | 1,150 | 800 |
| Launch price ($/kg) above which the MW-class spun thermosiphon (at NOAK cost) stops beating the best alternative | no crossing in range | 500 |

## Sensitivity (one input at a time)

![Tornado](tornado.png)

| Input | Low | NPV at low | High | NPV at high |
|---|---|---|---|---|
| `company.price_discount` | 0.05 | $177.9M | 0.3 | -$147.5M |
| `trade.pl_extra` | 120 | -$30.2M | 1,200 | $284.6M |
| `odc.growth` | 0.2 | -$58.5M | 0.6 | $126.9M |
| `trade.pl_cost_mw` | 800 | -$10.5M | 1,600 | $161.5M |
| `launch.usd_per_kg_2030` | 300 | $93.7M | 2,000 | -$74.9M |
| `odc.mw_first_year` | 30 | -$39.7M | 200 | $126.2M |
| `launch.decline` | 0.05 | -$76.4M | 0.25 | $82.3M |
| `trade.pl_cost_mid` | 885 | -$396,949 | 2,043 | $157.1M |
| `trade.ours_cost_mw` | 500 | $73.9M | 900 | -$16.0M |
| `trade.ours_kg_mw` | 5.9 | $79.0M | 7.9 | -$4.8M |
| `odc.share_mw_class` | 0.1 | $9.4M | 0.5 | $93.0M |
| `trade.ours_extra_mw` | 90 | $61.2M | 400 | -$17.6M |
| `trade.ours_extra_mid` | 217 | $74.4M | 1,085 | -$396,949 |
| `company.rd_years` | 2 | $75.9M | 4 | $3.8M |
| `spin.compat_mw` | 0.3 | $6.2M | 0.9 | $76.2M |

## Monte Carlo

2,000 draws, triangular distribution on every input with a range.

| P10 | P50 | P90 | P(NPV > 0) |
|---|---|---|---|
| -$98.8M | $27.4M | $411.8M | 57% |

![Monte Carlo](monte_carlo.png)

## Kill metrics

| Metric | Value | Threshold | Passes |
|---|---|---|---|
| MW class: our installed cost at NOAK / best non-spun alternative | 0.82 x (<=0.85 to pass) | 0.85 | yes |
| MW class: NOAK product cost / pumped-loop cost | 0.62 x (<=0.70 to pass) | 0.70 | yes |
| Spin-compatible share of orbital compute (kW-weighted) | 0.29 fraction | 0.25 | yes |
| Revenue at full scale vs big-enough line | 0.39 x | 1.00 | no |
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

