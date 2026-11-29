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
| NPV | $108.9M |
| IRR | 22% |
| Probability NPV > 0 (Monte Carlo) | 75% |
| Peak cash need | $90.7M |
| Cash breakeven year | 12 |
| Revenue in final year | $411.9M |
| NOAK reached in year | 9 |
| Extra cost paid while learning (FOAK to NOAK) | $36.4M |
| NPV if costs started at NOAK (no learning period) | $128.6M |

## Customer cost vs BAU

**MW class (Stampede-like)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $947 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,115 | 1.18x |
| Loop heat pipes | $1,723 | 1.82x |
| Spun thermosiphon if priced at NOAK cost | $893 | 0.94x |

Installed cost incl. launch at $500/kg, annualized over 5 years. 

**500 kW class (next-generation satellite)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $987 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,161 | 1.18x |
| Loop heat pipes | $1,675 | 1.70x |
| Spun thermosiphon if priced at NOAK cost | $913 | 0.93x |

Installed cost incl. launch at $500/kg, annualized over 5 years. 

## FOAK to NOAK

Cost multiplier vs the incumbent's cost for each component (1.00 = incumbent).

| Component | FOAK | NOAK |
|---|---|---|
| hardware | 2.74 | 0.62 |
| qa | 2.74 | 0.62 |
| integration | 1.83 | 0.62 |

## Cash flow

| Year | Phase | Revenue | Gross profit | Operating cost | EBIT | Cumulative | Cost vs incumbent |
|---|---|---|---|---|---|---|---|
| 1 | R&D | $0 | $0 | $12.0M | -$12.0M | -$12.0M | 2.69 |
| 2 | R&D | $0 | $0 | $12.0M | -$12.0M | -$24.0M | 2.69 |
| 3 | R&D | $0 | $0 | $20.0M | -$20.0M | -$44.0M | 2.69 |
| 4 | commercial | $453,771 | -$869,145 | $8.0M | -$8.9M | -$52.9M | 2.69 |
| 5 | commercial | $3.8M | -$6.5M | $8.0M | -$14.5M | -$67.4M | 2.33 |
| 6 | commercial | $11.7M | -$6.8M | $8.0M | -$14.8M | -$82.2M | 1.48 |
| 7 | commercial | $23.4M | -$550,917 | $8.0M | -$8.6M | -$90.7M | 1.03 |
| 8 | commercial | $34.7M | $8.9M | $8.0M | $861,744 | -$89.9M | 0.80 |
| 9 | commercial | $50.9M | $20.8M | $8.0M | $12.8M | -$77.1M | 0.66 |
| 10 | commercial | $74.0M | $34.4M | $8.0M | $26.4M | -$50.6M | 0.62 |
| 11 | commercial | $106.9M | $51.5M | $8.0M | $43.5M | -$7.1M | 0.62 |
| 12 | commercial | $153.6M | $76.0M | $8.0M | $68.0M | $60.8M | 0.62 |
| 13 | commercial | $219.6M | $111.0M | $8.0M | $103.0M | $163.9M | 0.62 |
| 14 | commercial | $313.0M | $160.9M | $8.0M | $152.9M | $316.8M | 0.62 |
| 15 | commercial | $411.9M | $214.7M | $8.0M | $206.7M | $523.5M | 0.62 |

Revenue in the final year by stream:

- MW class (Stampede-like): $193.4M (47%)
- 500 kW class (next-generation satellite): $145.4M (35%)
- Rack class (Suncatcher-like): $73.0M (18%)

## Break-evens

| Question | Answer | Base input |
|---|---|---|
| Price discount at which NPV = 0 | 0.243 | 0.15 |
| Orbital compute deployed in 2030 (MW) for NPV = 0 | 35.5 | 80 |
| Spin-compatible share of MW-class vehicles for NPV = 0 | no crossing in range | 0.6 |
| 2030 launch price ($/kg) at which NPV = 0 | 2,496 | 800 |
| Launch price ($/kg) above which the MW-class spun thermosiphon (at NOAK cost) stops beating the best alternative | no crossing in range | 500 |

## Sensitivity (one input at a time)

![Tornado](tornado.png)

| Input | Low | NPV at low | High | NPV at high |
|---|---|---|---|---|
| `trade.pl_extra` | 122 | $29.4M | 1,217 | $383.4M |
| `company.price_discount` | 0.05 | $235.8M | 0.3 | -$56.5M |
| `odc.growth` | 0.2 | -$35.0M | 0.6 | $243.8M |
| `odc.mw_first_year` | 30 | -$13.8M | 200 | $261.4M |
| `trade.pl_cost_mid` | 826 | $52.3M | 1,908 | $217.1M |
| `spin.compat_rack` | 0.0 | $54.1M | 0.3 | $218.6M |
| `trade.pl_cost_mw` | 730 | $67.5M | 1,460 | $216.4M |
| `trade.pl_cost_rack` | 1,954 | $54.1M | 5,862 | $200.5M |
| `company.rd_years` | 2 | $168.7M | 4 | $51.0M |
| `launch.usd_per_kg_2030` | 300 | $142.2M | 2,000 | $26.2M |
| `finance.company_discount_rate` | 0.08 | $151.9M | 0.15 | $41.7M |
| `launch.decline` | 0.05 | $25.9M | 0.25 | $135.2M |
| `spin.compat_mid` | 0.1 | $68.4M | 0.5 | $176.8M |
| `trade.ours_extra_mid` | 198 | $143.2M | 991 | $41.3M |
| `trade.ours_extra_rack` | 883 | $153.8M | 4,904 | $54.1M |

## Monte Carlo

2,000 draws, triangular distribution on every input with a range.

| P10 | P50 | P90 | P(NPV > 0) |
|---|---|---|---|
| -$61.0M | $106.8M | $563.6M | 75% |

![Monte Carlo](monte_carlo.png)

## Kill metrics

| Metric | Value | Threshold | Passes |
|---|---|---|---|
| MW class: our installed cost at NOAK / best non-spun alternative | 0.80 x (<=0.85 to pass) | 0.85 | yes |
| MW class: NOAK product cost / pumped-loop cost | 0.62 x (<=0.70 to pass) | 0.70 | yes |
| Spin-compatible share of orbital compute (kW-weighted) | 0.29 fraction | 0.25 | yes |
| Revenue at full scale vs big-enough line | 0.41 x | 1.00 | no |
| Probability NPV > 0 | 75% | 50% | yes |

## Scorecard

Economics is scored from P(NPV > 0); the rest are judgment scores set in the inputs file.

| Category | Weight | Score |
|---|---|---|
| impact | 20% | 3 |
| breakthrough | 20% | 4 |
| feasibility | 15% | 3 |
| economics | 15% | 4 |
| scalability | 10% | 4 |
| demand | 10% | 2 |
| white space | 5% | 3 |
| validation | 5% | 4 |
| **Weighted total** | | **3.40** |

## Notes

- Cash flow is EBIT: no taxes, working capital, capital equipment or terminal value (as the other moonshot TEAs).
- Price is value-based on the customer's installed thermal-subsystem cost (hardware + customer-side extras + launch), so falling launch prices change which vehicle classes we can serve.
- Per-kW costs and masses come from space_tea at the base IT boundary (70/60 degC coolant); see space_tea/RESULTS.md.
- Year 1 = 2027. Rack-class (Suncatcher-like) clusters rarely pay off: four despun optical terminals cost more than the radiator saves.

