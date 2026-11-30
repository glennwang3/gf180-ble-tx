"""Use the existing A01 extraction and LVS reference on rerouted layouts."""
import json
import os
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parent
DESIGN = ROOT.parent
sys.path.insert(0, str(DESIGN/'a01_short_clock_125c'))
import extract_short_clock as a01


PHASES = [f'O{k}{p}' for k in range(1,5) for p in 'PN']
VALUES = {'':1e15,'f':1,'p':1e3,'n':1e6,'u':1e9,'a':.001}


def measures(path):
    data = {n:{'ground_ff':0.,'couplings_ff':{}} for n in PHASES}
    for line in path.read_text().splitlines():
        if not re.match(r'^C\d+\b',line,re.I):
            continue
        _,a,b,value,*_ = line.split()
        a,b = (re.sub(r'\.[tn]\d+$','',p) for p in (a,b))
        number,suffix = re.fullmatch(r'([+-]?[\d.]+(?:[eE][+-]?\d+)?)([A-Za-z]*)',value).groups()
        ff = float(number)*VALUES[suffix.lower()]
        if a == b:
            continue
        for source,target in ((a,b),(b,a)):
            if source not in data:
                continue
            if target in ('0','VSS','GND'):
                data[source]['ground_ff'] += ff
            else:
                couplings = data[source]['couplings_ff']
                couplings[target] = couplings.get(target,0) + ff
    for phase,entry in data.items():
        entry['total_ff'] = entry['ground_ff'] + sum(entry['couplings_ff'].values())
        if not entry['total_ff']:
            raise RuntimeError(f'No extracted capacitances on {phase}')
    caps = {phase:entry['total_ff'] for phase,entry in data.items()}
    imbalance = [abs(caps[f'O{k}P']-caps[f'O{k}N']) for k in range(1,5)]
    return {'phase':data, 'total_ff':sum(caps.values()), 'max_pair_delta_ff':max(imbalance),
            'mean_pair_delta_ff':sum(imbalance)/4}


if __name__ == '__main__':
    os.environ['PATH'] = '/foss/tools/bin:' + os.environ['PATH']
    a01.pex.OSC_PORTS += ('DOUBLER_K','MIM_TOP')
    a01.pex.PART_PORTS['rf'] |= set(a01.pex.OSC_PORTS)
    for name in sys.argv[1:]:
        directory = ROOT/name
        output = directory/'extraction_rf'
        a01.extract_if_missing(directory/'A01_VCO_low_cap.gds', directory/'assembly.json',output,'rf')
        data = measures(output/'pll_rcpex.spice')
        data['lvs'] = a01.verify_lvs(output)
        (directory/'capacitance.json').write_text(json.dumps(data,indent=2)+'\n')
        baseline = measures(ROOT/'source_rf.spice')
        print(name, {key:tuple(round(d[key],3) for d in (baseline,data)) for key in
                     ('total_ff','max_pair_delta_ff','mean_pair_delta_ff')},data['lvs'],flush=True)
