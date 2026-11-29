"""Display rounding for the comparison deck (28 Nov 2026): $ and lengths to 2 sig figs ending in 0 or 5,
rpm to 1 sig fig, tube counts as ~500-1,000. Ordered: specific strings first. Applied deck-wide (slides and notes)."""
import json
R = [
 # combined cells / phrases first
 ("$816/kW vs $1,395 for a pumped loop", "$800/kW vs $1,500 for a pumped loop"),
 ("($843/kW)", "($850/kW)"),
 ("$170 → −6% (chillers $259)", "−6% (chillers ~$250)"),
 ("$107 → +3% (propane $76)", "+3% (propane ~$75)"),
 ("$11.0k → −3%", "−3%"),
 ("$81.6k → −26% (Thwaites $1.15B)", "−26% (Thwaites ~$1B)"),
 ("$81.6k → −26%", "−26%"),
 ("$4,154 → +0.1%", "+0.1%"),
 ("$8.1M vs $7.2M/yr", "$8M vs $7M/yr"),
 ("threaded $130", "threaded ~$150"),
 ("(raw metal $19)", "(raw metal ~$20)"),
 ("$19 per tube", "~$20 per tube"),
 ("$370 per tube", "~$350 per tube"),
 ("$2,150 (−22%)", "~$2,000 (−22%)"),
 ("$2,450 (−11%)", "~$2,500 (−11%)"),
 ("$2,760", "~$3,000"), ("$4,880", "~$5,000"),
 ("$3,600", "$3,500"),
 ("+$42M", "+$40M"), ("−$54M", "−$55M"), ("$392M", "$400M"), ("$328M", "$350M"),
 ("~$38M", "~$40M"),
 ("$2.48/kg", "$2.5/kg"), ("$5.3/kg", "$5.5/kg"), ("$1.52/kg", "$1.5/kg"),
 ("$159", "~$150"), ("$110", "~$100"), ("$10.8k", "~$10k"), ("$60.4k", "~$60k"), ("$60.5k", "~$60k"),
 ("$4,157", "~$4,000"), ("$4,159", "~$4,000"),
 # rpm
 ("4.9–5.2 rpm", "~5 rpm"), ("4.9 rpm", "5 rpm"), ("2.1 rpm", "2 rpm"),
 # lengths
 ("13.9 m", "~15 m"), ("16.9 m", "~15 m"), (">12 m get", ">10 m get"), ("11.9 m", "~10 m"), ("12 m ", "~10 m "),
 ("25.4 mm", "25 mm"), ("16.6 mm", "~15 mm"), ("1.9 mm", "2 mm"), ("19 mm", "20 mm"),
 ("114 mm", "~100 mm"), ("136 mm", "~150 mm"), ("27 mm", "25 mm"),
 # tube counts
 ("878 sealed tubes", "~500–1,000 sealed tubes"), ("~880 tubes per MW", "~500–1,000 tubes per MW"),
]
reqs = [{"replaceAllText": {"containsText": {"text": a, "matchCase": True}, "replaceText": b}} for a, b in R]
json.dump(reqs, open("rounding.json", "w"), ensure_ascii=False)
print(len(reqs))
