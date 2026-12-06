# reads tuneT_<c>.json (tracking-DAC layout); env SO_SET=R reads tuneR_<c>.json (EV2 res4)
# one value of a corner's settled channel-37 point:  tv.py CORNER KEY
import json, os, sys
print(f"{json.load(open('/foss/designs/pll_compact/sim/signoff/tune' + os.environ.get('SO_SET', 'T') + '_' + sys.argv[1] + '.json'))[sys.argv[2]]:.4f}")
