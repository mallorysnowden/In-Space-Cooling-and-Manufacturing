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
| NPV | $64.5M |
| IRR | 18% |
| Probability NPV > 0 (Monte Carlo) | 60% |
| Peak cash need | $116.5M |
| Cash breakeven year | 13 |
| Revenue in final year | $419.2M |
| NOAK reached in year | 9 |
| Extra cost paid while learning (FOAK to NOAK) | $46.8M |
| NPV if costs started at NOAK (no learning period) | $88.4M |

## Customer cost vs BAU

**MW class (Stampede-like)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $1,080 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,271 | 1.18x |
| Loop heat pipes | $1,947 | 1.80x |
| Spun thermosiphon if priced at NOAK cost | $1,041 | 0.96x |

Installed cost incl. launch at $500/kg, annualized over 5 years. 

**250 kW class (Starmind-like)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $1,257 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,479 | 1.18x |
| Loop heat pipes | $1,885 | 1.50x |
| Spun thermosiphon if priced at NOAK cost | $1,248 | 0.99x |

Installed cost incl. launch at $500/kg, annualized over 5 years. 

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
| 7 | commercial | $17.3M | -$15.1M | $8.0M | -$23.1M | -$105.1M | 1.36 |
| 8 | commercial | $29.7M | -$3.4M | $8.0M | -$11.4M | -$116.5M | 0.89 |
| 9 | commercial | $45.7M | $9.3M | $8.0M | $1.3M | -$115.2M | 0.70 |
| 10 | commercial | $68.8M | $23.9M | $8.0M | $15.9M | -$99.2M | 0.62 |
| 11 | commercial | $102.1M | $39.3M | $8.0M | $31.3M | -$67.9M | 0.62 |
| 12 | commercial | $149.9M | $61.9M | $8.0M | $53.9M | -$14.0M | 0.62 |
| 13 | commercial | $218.1M | $94.9M | $8.0M | $86.9M | $72.8M | 0.62 |
| 14 | commercial | $315.1M | $142.6M | $8.0M | $134.6M | $207.4M | 0.62 |
| 15 | commercial | $419.2M | $195.6M | $8.0M | $187.6M | $395.1M | 0.62 |

Revenue in the final year by stream:

- MW class (Stampede-like): $199.5M (48%)
- 250 kW class (Starmind-like): $168.6M (40%)
- Rack class (Suncatcher-like): $51.2M (12%)

## Break-evens

| Question | Answer | Base input |
|---|---|---|
| Price discount at which NPV = 0 | 0.195 | 0.15 |
| Orbital compute deployed in 2030 (MW) for NPV = 0 | 45.7 | 80 |
| Spin-compatible share of MW-class vehicles for NPV = 0 | 0.061 | 0.6 |
| 2030 launch price ($/kg) at which NPV = 0 | 1,301 | 800 |
| Launch price ($/kg) above which the MW-class spun thermosiphon (at NOAK cost) stops beating the best alternative | no crossing in range | 500 |

## Sensitivity (one input at a time)

![Tornado](tornado.png)

| Input | Low | NPV at low | High | NPV at high |
|---|---|---|---|---|
| `company.price_discount` | 0.05 | $212.6M | 0.3 | -$201.9M |
| `trade.pl_extra` | 120 | -$10.0M | 1,200 | $308.9M |
| `trade.pl_cost_mid` | 1,300 | -$396,949 | 3,000 | $235.6M |
| `odc.growth` | 0.2 | -$52.8M | 0.6 | $165.6M |
| `odc.mw_first_year` | 30 | -$31.0M | 200 | $165.8M |
| `launch.usd_per_kg_2030` | 300 | $123.9M | 2,000 | -$65.7M |
| `launch.decline` | 0.05 | -$70.9M | 0.25 | $111.3M |
| `trade.pl_cost_mw` | 800 | $18.5M | 1,600 | $184.8M |
| `trade.ours_extra_mid` | 400 | $134.8M | 2,000 | -$396,949 |
| `trade.lhp_cost` | 1,500 | -$21.6M | 8,000 | $87.3M |
| `spin.compat_mid` | 0.1 | $25.6M | 0.5 | $129.5M |
| `company.rd_years` | 2 | $105.8M | 4 | $20.8M |
| `finance.company_discount_rate` | 0.08 | $97.7M | 0.15 | $14.2M |
| `odc.share_mw_class` | 0.1 | $32.7M | 0.5 | $116.2M |
| `trade.ours_cost_mw` | 500 | $96.9M | 900 | $13.7M |

## Monte Carlo

2,000 draws, triangular distribution on every input with a range.

| P10 | P50 | P90 | P(NPV > 0) |
|---|---|---|---|
| -$99.0M | $43.2M | $448.5M | 60% |

![Monte Carlo](monte_carlo.png)

## Kill metrics

| Metric | Value | Threshold | Passes |
|---|---|---|---|
| MW class: our installed cost at NOAK / best non-spun alternative | 0.82 x (<=0.85 to pass) | 0.85 | yes |
| MW class: NOAK product cost / pumped-loop cost | 0.62 x (<=0.70 to pass) | 0.70 | yes |
| Spin-compatible share of orbital compute (kW-weighted) | 0.29 fraction | 0.25 | yes |
| Revenue at full scale vs big-enough line | 0.42 x | 1.00 | no |
| Probability NPV > 0 | 60% | 50% | yes |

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

