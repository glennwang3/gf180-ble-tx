"""Compare the low-C layout against A01 using the existing SS/125 C RF stimulus."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import sys

import numpy as np


ROOT = Path(__file__).resolve().parent
DESIGN = ROOT.parent
sys.path.insert(0,str(DESIGN/'a01_short_clock_125c'))
import test_short_clock as bench


def phase_result(wave, start):
    t = wave['time']
    selection = t > start
    tt = t[selection]
    edges = [bench.pll.crossings(tt,(wave[f'v(o{k}p)']-wave[f'v(o{k}n)'])[selection],0)
             for k in range(1,5)]
    if min(map(len,edges)) < 4:
        return {}
    period = np.median(np.diff(edges[0]))
    offsets = [0.]
    for stage in edges[1:]:
        # Nearest rising crossing, followed by reduction modulo a differential half-cycle.
        ref = edges[0][2:-2]
        indices = np.clip(np.searchsorted(stage,ref),1,len(stage)-1)
        lag = (stage[indices]-ref + period/4) % (period/2) - period/4
        offsets.append(float((np.median(lag)*360/period)%180))
    spacing = np.diff(np.r_[np.sort(offsets),180.])
    return {'differential_edge_angles_deg':offsets,'interphase_spacings_deg':spacing.tolist(),
            'phase_spacing_rms_error_deg':float(np.sqrt(np.mean((spacing-45.)**2))),
            'cycle_period_std_ps':float(np.std(np.diff(edges[0]))*1e12)}


def main(name, voltages):
    destination = ROOT/name
    is_baseline = name.startswith('baseline')
    is_loaded = name.startswith('load_')
    cap,_,layout = name.removeprefix('load_').partition('_') if is_loaded else ('0','','')
    cap = float(cap)
    net = (ROOT/'source_rf.spice' if is_baseline else
           (ROOT/(layout or 'final_candidate') if is_loaded else destination)/'extraction_rf/pll_rcpex.spice')
    bench.ROOT = destination
    bench.pll.PARTS = net.parent
    if is_baseline:
        # Internal seed lookup uses <parts>/rf.spice for the device-node graph.
        destination.mkdir(exist_ok=True)
        (destination/'rf.spice').write_text(net.read_text())
        bench.pll.PARTS = destination
    else:
        (net.parent/'rf.spice').write_text(net.read_text())
    (bench.pll.PARTS/'vco.spice').write_text((DESIGN/'a01_short_clock_125c/netlists/vco.spice').read_text())
    bench.pll.extracted_files = lambda *names: [f'.include "{net}"']
    simulate = bench.pll.simulate
    extra_probes = [f'o{k}{p}' for k in (2,3,4) for p in 'pn']
    def save_phases(directory,title,includes,circuit,probes,**kwargs):
        if cap:
            circuit = [*circuit, *(f'Clowcap_{k}{p} O{k}{p} 0 {cap}f' for k in range(1,5) for p in 'PN')]
        return simulate(directory,title,includes,circuit,[*probes,*extra_probes],**kwargs)
    bench.pll.simulate = save_phases
    source = re.sub(r'\n\s*\+\s*',' ',net.read_text())
    ports = next(line.split()[2:] for line in source.splitlines() if line.startswith('.subckt PLL_PEX '))
    def test(item):
        voltage, mode = item
        case = bench.Case(125,3.30,2.05,mode,float(voltage))
        result = bench.run(case,ports)
        wave = bench.pll.read_wave(destination/'cases'/case.name/'wave.raw')
        result.update(phase_result(wave,result['window_start_s']))
        result['added_symmetric_cap_ff_per_node'] = cap
        (destination/'cases'/case.name/'metrics.json').write_text(json.dumps(result,indent=2)+'\n')
        return result
    with ThreadPoolExecutor(max_workers=3) as workers:
        results = list(workers.map(test,voltages))
    (destination/'rf_validation.json').write_text(json.dumps(bench.read_results(),indent=2)+'\n')


if __name__ == '__main__':
    main(sys.argv[1], [(v,int(m)) for v,m in (s.split(',') for s in sys.argv[2:])])
