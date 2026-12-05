# reads tuneT_<c>.json (tracking-DAC layout)
# one value of a corner's settled channel-37 point:  tv.py CORNER KEY
import json, sys
print(f"{json.load(open('/foss/designs/pll_compact/sim/signoff/tuneT_' + sys.argv[1] + '.json'))[sys.argv[2]]:.4f}")
