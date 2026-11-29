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
| NPV | $79.7M |
| IRR | 19% |
| Probability NPV > 0 (Monte Carlo) | 70% |
| Peak cash need | $98.3M |
| Cash breakeven year | 12 |
| Revenue in final year | $388.2M |
| NOAK reached in year | 9 |
| Extra cost paid while learning (FOAK to NOAK) | $36.7M |
| NPV if costs started at NOAK (no learning period) | $99.5M |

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
| 4 | commercial | $284,979 | -$765,171 | $8.0M | -$8.8M | -$52.8M | 2.69 |
| 5 | commercial | $3.0M | -$6.6M | $8.0M | -$14.6M | -$67.3M | 2.39 |
| 6 | commercial | $10.2M | -$8.9M | $8.0M | -$16.9M | -$84.2M | 1.53 |
| 7 | commercial | $20.8M | -$3.4M | $8.0M | -$11.4M | -$95.6M | 1.04 |
| 8 | commercial | $31.3M | $5.3M | $8.0M | -$2.7M | -$98.3M | 0.80 |
| 9 | commercial | $46.4M | $16.2M | $8.0M | $8.2M | -$90.0M | 0.66 |
| 10 | commercial | $68.1M | $28.6M | $8.0M | $20.6M | -$69.5M | 0.62 |
| 11 | commercial | $99.1M | $43.7M | $8.0M | $35.7M | -$33.8M | 0.62 |
| 12 | commercial | $143.1M | $65.6M | $8.0M | $57.6M | $23.7M | 0.62 |
| 13 | commercial | $205.6M | $97.0M | $8.0M | $89.0M | $112.8M | 0.62 |
| 14 | commercial | $294.1M | $142.1M | $8.0M | $134.1M | $246.8M | 0.62 |
| 15 | commercial | $388.2M | $191.1M | $8.0M | $183.1M | $429.9M | 0.62 |

Revenue in the final year by stream:

- MW class (Stampede-like): $193.4M (50%)
- 500 kW class (next-generation satellite): $145.4M (37%)
- Rack class (Suncatcher-like): $49.4M (13%)

## Break-evens

| Question | Answer | Base input |
|---|---|---|
| Price discount at which NPV = 0 | 0.215 | 0.15 |
| Orbital compute deployed in 2030 (MW) for NPV = 0 | 41.6 | 80 |
| Spin-compatible share of MW-class vehicles for NPV = 0 | no crossing in range | 0.6 |
| 2030 launch price ($/kg) at which NPV = 0 | 1,803 | 800 |
| Launch price ($/kg) above which the MW-class spun thermosiphon (at NOAK cost) stops beating the best alternative | 6,750 | 500 |

## Sensitivity (one input at a time)

![Tornado](tornado.png)

| Input | Low | NPV at low | High | NPV at high |
|---|---|---|---|---|
| `company.price_discount` | 0.05 | $203.2M | 0.3 | -$128.9M |
| `trade.pl_extra` | 122 | $7.3M | 1,217 | $326.1M |
| `odc.growth` | 0.2 | -$44.6M | 0.6 | $193.7M |
| `odc.mw_first_year` | 30 | -$24.9M | 200 | $205.7M |
| `trade.pl_cost_mid` | 826 | $23.0M | 1,908 | $187.9M |
| `trade.pl_cost_mw` | 730 | $38.3M | 1,460 | $187.3M |
| `launch.usd_per_kg_2030` | 300 | $117.4M | 2,000 | -$15.7M |
| `launch.decline` | 0.05 | -$12.9M | 0.25 | $109.5M |
| `spin.compat_mid` | 0.1 | $39.2M | 0.5 | $147.7M |
| `trade.ours_extra_mid` | 198 | $114.0M | 991 | $12.0M |
| `company.rd_years` | 2 | $129.5M | 4 | $30.6M |
| `finance.company_discount_rate` | 0.08 | $115.5M | 0.15 | $24.4M |
| `odc.share_mw_class` | 0.1 | $46.1M | 0.5 | $136.5M |
| `trade.lhp_cost` | 1,435 | $21.2M | 7,651 | $108.9M |
| `spin.compat_mw` | 0.3 | $41.1M | 0.9 | $118.9M |

## Monte Carlo

2,000 draws, triangular distribution on every input with a range.

| P10 | P50 | P90 | P(NPV > 0) |
|---|---|---|---|
| -$75.0M | $82.3M | $501.4M | 70% |

![Monte Carlo](monte_carlo.png)

## Kill metrics

| Metric | Value | Threshold | Passes |
|---|---|---|---|
| MW class: our installed cost at NOAK / best non-spun alternative | 0.80 x (<=0.85 to pass) | 0.85 | yes |
| MW class: NOAK product cost / pumped-loop cost | 0.62 x (<=0.70 to pass) | 0.70 | yes |
| Spin-compatible share of orbital compute (kW-weighted) | 0.29 fraction | 0.25 | yes |
| Revenue at full scale vs big-enough line | 0.39 x | 1.00 | no |
| Probability NPV > 0 | 70% | 50% | yes |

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

