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
| NPV | -$34.5M |
| IRR | 4% |
| Probability NPV > 0 (Monte Carlo) | 37% |
| Peak cash need | $186.0M |
| Cash breakeven year | 15 |
| Revenue in final year | $330.5M |
| NOAK reached in year | 11 |
| Extra cost paid while learning (FOAK to NOAK) | $88.5M |
| NPV if costs started at NOAK (no learning period) | -$1.2M |

## Customer cost vs BAU

**MW class (Stampede-like)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $947 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,115 | 1.18x |
| Loop heat pipes | $1,723 | 1.82x |
| Spun thermosiphon if priced at NOAK cost | $1,048 | 1.11x |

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
| hardware | 2.87 | 0.65 |
| qa | 2.87 | 0.65 |
| integration | 1.92 | 0.65 |

## Cash flow

| Year | Phase | Revenue | Gross profit | Operating cost | EBIT | Cumulative | Cost vs incumbent |
|---|---|---|---|---|---|---|---|
| 1 | R&D | $0 | $0 | $12.0M | -$12.0M | -$12.0M | 2.82 |
| 2 | R&D | $0 | $0 | $12.0M | -$12.0M | -$24.0M | 2.82 |
| 3 | R&D | $0 | $0 | $20.0M | -$20.0M | -$44.0M | 2.82 |
| 4 | commercial | $0 | $0 | $8.0M | -$8.0M | -$52.0M | 2.82 |
| 5 | commercial | $0 | $0 | $8.0M | -$8.0M | -$60.0M | 2.82 |
| 6 | commercial | $0 | $0 | $8.0M | -$8.0M | -$68.0M | 2.82 |
| 7 | commercial | $0 | $0 | $8.0M | -$8.0M | -$76.0M | 2.82 |
| 8 | commercial | $0 | $0 | $8.0M | -$8.0M | -$84.0M | 2.82 |
| 9 | commercial | $0 | $0 | $8.0M | -$8.0M | -$92.0M | 2.82 |
| 10 | commercial | $20.7M | -$64.6M | $8.0M | -$72.6M | -$164.6M | 2.82 |
| 11 | commercial | $68.1M | -$13.4M | $8.0M | -$21.4M | -$186.0M | 0.91 |
| 12 | commercial | $106.2M | $24.2M | $8.0M | $16.2M | -$169.8M | 0.65 |
| 13 | commercial | $161.7M | $46.9M | $8.0M | $38.9M | -$130.9M | 0.65 |
| 14 | commercial | $241.8M | $81.1M | $8.0M | $73.1M | -$57.8M | 0.65 |
| 15 | commercial | $330.5M | $122.1M | $8.0M | $114.1M | $56.3M | 0.65 |

Revenue in the final year by stream:

- MW class (Stampede-like): $164.8M (50%)
- 500 kW class (next-generation satellite): $122.3M (37%)
- Rack class (Suncatcher-like): $43.4M (13%)

## Break-evens

| Question | Answer | Base input |
|---|---|---|
| Price discount at which NPV = 0 | 0.111 | 0.15 |
| Orbital compute deployed in 2030 (MW) for NPV = 0 | no crossing in range | 80 |
| Spin-compatible share of MW-class vehicles for NPV = 0 | no crossing in range | 0.6 |
| 2030 launch price ($/kg) at which NPV = 0 | 619 | 800 |
| Launch price ($/kg) above which the MW-class spun thermosiphon (at NOAK cost) stops beating the best alternative | 754 | 500 |

## Sensitivity (one input at a time)

![Tornado](tornado.png)

| Input | Low | NPV at low | High | NPV at high |
|---|---|---|---|---|
| `trade.pl_extra` | 122 | -$65.3M | 1,217 | $203.2M |
| `company.price_discount` | 0.05 | $70.9M | 0.3 | -$76.8M |
| `launch.usd_per_kg_2030` | 300 | $51.3M | 2,000 | -$92.7M |
| `trade.pl_cost_mid` | 826 | -$51.5M | 1,908 | $83.3M |
| `trade.pl_cost_mw` | 730 | -$59.2M | 1,460 | $72.3M |
| `launch.decline` | 0.05 | -$76.8M | 0.25 | $33.4M |
| `trade.lhp_cost` | 1,435 | -$74.3M | 7,651 | $7.8M |
| `trade.ours_extra_rack` | 883 | $23.6M | 4,904 | -$46.0M |
| `trade.ours_extra_mid` | 198 | $6.7M | 993 | -$51.5M |
| `trade.ours_kg_mw` | 6.05 | $1.7M | 8.12 | -$55.7M |
| `trade.ours_cost_mw` | 481 | -$5.0M | 867 | -$61.4M |
| `company.commercial_opex` | 4,000,000 | -$14.1M | 15,000,000 | -$70.4M |
| `odc.growth` | 0.2 | -$77.7M | 0.6 | -$27.0M |
| `company.rd_opex` | 6,000,000 | -$19.6M | 25,000,000 | -$66.9M |
| `learning.noak_experience` | 50 | -$22.4M | 300 | -$69.0M |

## Monte Carlo

2,000 draws, triangular distribution on every input with a range.

| P10 | P50 | P90 | P(NPV > 0) |
|---|---|---|---|
| -$120.8M | -$45.0M | $244.5M | 37% |

![Monte Carlo](monte_carlo.png)

## Kill metrics

| Metric | Value | Threshold | Passes |
|---|---|---|---|
| MW class: our installed cost at NOAK / best non-spun alternative | 0.94 x (<=0.85 to pass) | 0.85 | no |
| MW class: NOAK product cost / pumped-loop cost | 0.65 x (<=0.70 to pass) | 0.70 | yes |
| Spin-compatible share of orbital compute (kW-weighted) | 0.29 fraction | 0.25 | yes |
| Revenue at full scale vs big-enough line | 0.33 x | 1.00 | no |
| Probability NPV > 0 | 37% | 50% | no |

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

