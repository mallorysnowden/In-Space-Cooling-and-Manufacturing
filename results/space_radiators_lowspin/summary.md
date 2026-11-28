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
| NPV | -$54.1M |
| IRR | -1% |
| Probability NPV > 0 (Monte Carlo) | 31% |
| Peak cash need | $225.1M |
| Cash breakeven year | not within horizon |
| Revenue in final year | $354.1M |
| NOAK reached in year | 12 |
| Extra cost paid while learning (FOAK to NOAK) | $127.7M |
| NPV if costs started at NOAK (no learning period) | -$10.1M |

## Customer cost vs BAU

**MW class (Stampede-like)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $1,080 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,271 | 1.18x |
| Loop heat pipes | $1,947 | 1.80x |
| Spun thermosiphon if priced at NOAK cost | $1,217 | 1.13x |

Installed cost incl. launch at $500/kg, annualized over 5 years. At this launch price the value-based price is below our NOAK cost, so this class is NOT served.

**250 kW class (Starmind-like)** ($ per kW rejected per yr)

| Option | Annual cost | vs ours |
|---|---|---|
| Spun thermosiphon at our price | $1,257 | 1.00x |
| Pumped NH3 loop (incumbent) | $1,479 | 1.18x |
| Loop heat pipes | $1,885 | 1.50x |
| Spun thermosiphon if priced at NOAK cost | $1,430 | 1.14x |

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
| 11 | commercial | $34.0M | -$102.7M | $8.0M | -$110.7M | -$210.7M | 2.73 |
| 12 | commercial | $108.2M | -$6.4M | $8.0M | -$14.4M | -$225.1M | 0.80 |
| 13 | commercial | $168.5M | $40.1M | $8.0M | $32.1M | -$192.9M | 0.64 |
| 14 | commercial | $256.0M | $76.4M | $8.0M | $68.4M | -$124.6M | 0.64 |
| 15 | commercial | $354.1M | $121.2M | $8.0M | $113.2M | -$11.4M | 0.64 |

Revenue in the final year by stream:

- MW class (Stampede-like): $166.7M (47%)
- 250 kW class (Starmind-like): $143.1M (40%)
- Rack class (Suncatcher-like): $44.2M (12%)

## Break-evens

| Question | Answer | Base input |
|---|---|---|
| Price discount at which NPV = 0 | 0.104 | 0.15 |
| Orbital compute deployed in 2030 (MW) for NPV = 0 | no crossing in range | 80 |
| Spin-compatible share of MW-class vehicles for NPV = 0 | no crossing in range | 0.6 |
| 2030 launch price ($/kg) at which NPV = 0 | 530 | 800 |
| Launch price ($/kg) above which the MW-class spun thermosiphon (at NOAK cost) stops beating the best alternative | 681 | 500 |

## Sensitivity (one input at a time)

![Tornado](tornado.png)

| Input | Low | NPV at low | High | NPV at high |
|---|---|---|---|---|
| `trade.pl_extra` | 120 | -$72.9M | 1,200 | $171.2M |
| `trade.pl_cost_mid` | 1,300 | -$65.8M | 3,000 | $126.3M |
| `trade.pl_cost_mw` | 800 | -$74.9M | 1,600 | $68.6M |
| `company.price_discount` | 0.05 | $64.8M | 0.3 | -$76.8M |
| `launch.usd_per_kg_2030` | 300 | $52.5M | 2,000 | -$76.8M |
| `launch.decline` | 0.05 | -$76.8M | 0.25 | $20.0M |
| `trade.ours_extra_mid` | 400 | $25.5M | 2,002 | -$65.8M |
| `trade.lhp_cost` | 1,500 | -$102.3M | 8,000 | -$11.8M |
| `trade.ours_extra_rack` | 900 | $11.8M | 5,002 | -$59.6M |
| `trade.ours_kg_mw` | 7.09 | -$9.1M | 9.5 | -$72.7M |
| `learning.noak_experience` | 50 | -$37.5M | 300 | -$95.0M |
| `company.commercial_opex` | 4,000,000 | -$33.6M | 15,000,000 | -$89.9M |
| `trade.ours_cost_mw` | 520 | -$19.9M | 935 | -$75.7M |
| `company.rd_opex` | 6,000,000 | -$39.2M | 25,000,000 | -$86.4M |
| `trade.ours_cost_mid` | 521 | -$18.3M | 938 | -$60.4M |

## Monte Carlo

2,000 draws, triangular distribution on every input with a range.

| P10 | P50 | P90 | P(NPV > 0) |
|---|---|---|---|
| -$141.7M | -$64.6M | $214.6M | 31% |

![Monte Carlo](monte_carlo.png)

## Kill metrics

| Metric | Value | Threshold | Passes |
|---|---|---|---|
| MW class: our installed cost at NOAK / best non-spun alternative | 0.96 x (<=0.85 to pass) | 0.85 | no |
| MW class: NOAK product cost / pumped-loop cost | 0.64 x (<=0.70 to pass) | 0.70 | yes |
| Spin-compatible share of orbital compute (kW-weighted) | 0.29 fraction | 0.25 | yes |
| Revenue at full scale vs big-enough line | 0.35 x | 1.00 | no |
| Probability NPV > 0 | 31% | 50% | no |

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

