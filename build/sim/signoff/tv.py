# one value of a corner's settled channel-37 point:  tv.py CORNER KEY
import json, sys
print(f"{json.load(open('/foss/designs/pll_compact/sim/signoff/tune_' + sys.argv[1] + '.json'))[sys.argv[2]]:.4f}")
