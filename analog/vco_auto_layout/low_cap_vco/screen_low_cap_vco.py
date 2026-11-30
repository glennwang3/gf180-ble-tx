"""Rank physically rerouted candidates by extracted capacitance and pair matching."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def screen(job):
    name, order, pitch, coupling, via, cost = job
    directory = ROOT/name
    arguments = [sys.executable,'route_low_cap_vco.py',name,'--phases',*order,
                 '--pitch',str(pitch),'--coupling',str(coupling),'--via-cost',str(via),
                 '--layer-cost',*map(str,cost)]
    with (ROOT/f'{name}.log').open('w') as log:
        if not directory.exists():
            result = subprocess.run(arguments, cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
            if result.returncode:
                return None
        result = subprocess.run([sys.executable,'check_low_cap_vco.py',name],
                                cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        if result.returncode:
            return None
    data = json.loads((directory/'capacitance.json').read_text())
    if data['lvs'] != {'unique_match':True,'device_property_errors':False}:
        return None
    return name,data['total_ff'],data['max_pair_delta_ff'],data['mean_pair_delta_ff']


if __name__ == '__main__':
    targets = [
        ('O2P','O3P','O4N','O1N'),
        ('O1N','O4N','O2P','O3P'),
        ('O3P','O2P','O4N','O1N'),
        ('O1N','O1P','O3P','O2P','O4N'),
        ('O3P','O2P','O1N'),
        ('O2P','O3P','O4N'),
        ('O2P','O3P'),
        ('O3P','O2P'),
        ('O4N','O1N'),
        ('O3P',),
        ('O2P',),
        ('O4N',),
        ('O1N',),
        ('O1P',),
        ('O1N','O1P'),
        ('O1P','O1N'),
        ('O3N','O1P','O1N','O3P','O2P','O2N','O4N','O4P'),
        ('O3N','O1N','O1P','O2P','O3P','O4N','O4P','O2N'),
    ]
    variations = [(140,.24,1400,[1,.91,.8]), (100,.48,600,[1,.95,.88]),
                  (165,.45,1250,[1,.78,.68]),(120,.10,1800,[1,.99,.95])]
    args = [(f'p{i:02d}_{k}', order,*variant) for (i,order),(k,variant)
            in product(enumerate(targets),enumerate(variations))]
    with ThreadPoolExecutor(max_workers=8) as pool:
        valid = [state for state in pool.map(screen,args) if state]
    ranked = sorted(valid,key=lambda row: row[1]+4*row[2]+3*row[3])
    (ROOT/'ranked.json').write_text(json.dumps(ranked,indent=2)+'\n')
    for row in ranked:
        print(row)
