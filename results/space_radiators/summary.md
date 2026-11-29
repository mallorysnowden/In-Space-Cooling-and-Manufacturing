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
| NPV | $4.5M |
| IRR | 11% |
| Probability NPV > 0 (Monte Carlo) | 50% |
| Peak cash need | $98.2M |
| Cash breakeven year | 14 |
| Revenue in final year | $195.4M |
| NOAK reached in year | 11 |
| Extra cost paid while learning (FOAK to NOAK) | $30.8M |
| NPV if costs started at NOAK (no learning period) | $20.1M |

## Customer cost vs BAU

**MW class (Stampede-like)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $947 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,115 | 1.18x |
| Loop heat pipes | $1,723 | 1.82x |
| Spun thermosiphon if priced at NOAK cost | $1,202 | 1.27x |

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
| hardware | 3.82 | 0.87 |
| qa | 3.82 | 0.87 |
| integration | 2.55 | 0.87 |

## Cash flow

| Year | Phase | Revenue | Gross profit | Operating cost | EBIT | Cumulative | Cost vs incumbent |
|---|---|---|---|---|---|---|---|
| 1 | R&D | $0 | $0 | $12.0M | -$12.0M | -$12.0M | 3.77 |
| 2 | R&D | $0 | $0 | $12.0M | -$12.0M | -$24.0M | 3.77 |
| 3 | R&D | $0 | $0 | $20.0M | -$20.0M | -$44.0M | 3.77 |
| 4 | commercial | $295,779 | -$751,499 | $8.0M | -$8.8M | -$52.8M | 3.77 |
| 5 | commercial | $1.4M | -$2.5M | $8.0M | -$10.5M | -$63.3M | 3.35 |
| 6 | commercial | $5.0M | -$5.6M | $8.0M | -$13.6M | -$76.8M | 2.57 |
| 7 | commercial | $10.3M | -$3.6M | $8.0M | -$11.6M | -$88.4M | 1.81 |
| 8 | commercial | $15.6M | $563,082 | $8.0M | -$7.4M | -$95.9M | 1.39 |
| 9 | commercial | $23.2M | $5.7M | $8.0M | -$2.3M | -$98.2M | 1.16 |
| 10 | commercial | $34.1M | $13.1M | $8.0M | $5.1M | -$93.1M | 1.00 |
| 11 | commercial | $49.7M | $24.0M | $8.0M | $16.0M | -$77.2M | 0.87 |
| 12 | commercial | $71.8M | $36.0M | $8.0M | $28.0M | -$49.2M | 0.87 |
| 13 | commercial | $103.3M | $53.1M | $8.0M | $45.1M | -$4.0M | 0.87 |
| 14 | commercial | $147.9M | $77.7M | $8.0M | $69.7M | $65.6M | 0.87 |
| 15 | commercial | $195.4M | $104.3M | $8.0M | $96.3M | $161.9M | 0.87 |

Revenue in the final year by stream:

- 500 kW class (next-generation satellite): $146.0M (75%)
- Rack class (Suncatcher-like): $49.4M (25%)

## Break-evens

| Question | Answer | Base input |
|---|---|---|
| Price discount at which NPV = 0 | 0.157 | 0.15 |
| Orbital compute deployed in 2030 (MW) for NPV = 0 | 74.8 | 80 |
| Spin-compatible share of MW-class vehicles for NPV = 0 | no crossing in range | 0.6 |
| 2030 launch price ($/kg) at which NPV = 0 | 900 | 800 |
| Launch price ($/kg) above which the MW-class spun thermosiphon (at NOAK cost) stops beating the best alternative | 314 | 500 |

## Sensitivity (one input at a time)

![Tornado](tornado.png)

| Input | Low | NPV at low | High | NPV at high |
|---|---|---|---|---|
| `trade.pl_extra` | 122 | -$27.6M | 1,217 | $199.9M |
| `company.price_discount` | 0.05 | $91.0M | 0.3 | -$97.8M |
| `trade.pl_cost_mid` | 826 | -$52.6M | 1,908 | $112.8M |
| `odc.growth` | 0.2 | -$63.0M | 0.6 | $66.6M |
| `odc.mw_first_year` | 30 | -$52.3M | 200 | $73.6M |
| `spin.compat_mid` | 0.1 | -$35.9M | 0.5 | $72.9M |
| `trade.ours_extra_mid` | 198 | $38.9M | 991 | -$61.6M |
| `trade.lhp_cost` | 1,435 | -$55.6M | 7,651 | $33.7M |
| `launch.usd_per_kg_2030` | 300 | $35.1M | 2,000 | -$48.1M |
| `spin.compat_rack` | 0.0 | -$20.9M | 0.3 | $55.2M |
| `launch.decline` | 0.05 | -$43.6M | 0.25 | $31.8M |
| `trade.ours_extra_rack` | 883 | $49.4M | 4,904 | -$20.9M |
| `trade.pl_cost_mw` | 730 | $4.5M | 1,460 | $66.3M |
| `trade.ours_cost_mid` | 420 | $24.1M | 756 | -$35.0M |
| `company.commercial_opex` | 4,000,000 | $25.0M | 15,000,000 | -$31.3M |

## Monte Carlo

2,000 draws, triangular distribution on every input with a range.

| P10 | P50 | P90 | P(NPV > 0) |
|---|---|---|---|
| -$97.9M | -$1.2M | $271.8M | 50% |

![Monte Carlo](monte_carlo.png)

## Kill metrics

| Metric | Value | Threshold | Passes |
|---|---|---|---|
| MW class: our installed cost at NOAK / best non-spun alternative | 1.08 x (<=0.85 to pass) | 0.85 | no |
| MW class: NOAK product cost / pumped-loop cost | 0.87 x (<=0.70 to pass) | 0.70 | no |
| Spin-compatible share of orbital compute (kW-weighted) | 0.29 fraction | 0.25 | yes |
| Revenue at full scale vs big-enough line | 0.20 x | 1.00 | no |
| Probability NPV > 0 | 50% | 50% | no |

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

