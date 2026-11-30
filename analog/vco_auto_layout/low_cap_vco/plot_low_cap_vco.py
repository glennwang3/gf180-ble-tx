"""Compare rerouted metal and extracted node capacitances."""
import csv
import json
from pathlib import Path
import sys

import klayout.db as db
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

from check_low_cap_vco import measures
from layout_connectivity import l2n_of


ROOT = Path(__file__).resolve().parent
COLORS = {'O1P':'#0062a1','O1N':'#007d65','O2P':'#b36111','O3P':'#6c54a3','O4N':'#b1345a'}


def plot_regions(ax,region,color,alpha):
    polygons = [[(p.x*.001,p.y*.001) for p in poly.each_point_hull()] for poly in region.each()]
    ax.add_collection(PolyCollection(polygons,facecolor=color,alpha=alpha,edgecolors='none'))


def geometry(ax,file):
    layout=db.Layout()
    layout.read(str(file))
    cell=layout.cell('Differential_VCO')
    for layer in (22,30,34,36,42,46):
        plot_regions(ax,db.Region(cell.begin_shapes_rec(layout.layer(layer,0))),
                     '#383b46' if layer in (22,30) else '#555d72',.18 if layer in (22,30) else .09)
    mapping,levels=l2n_of(layout,cell)
    circuit=mapping.netlist().circuit_by_name(cell.name)
    for item in circuit.each_net():
        name=item.expanded_name()
        if name not in COLORS:
            continue
        for layer in levels['met'][1:4]:
            plot_regions(ax,mapping.shapes_of_net(item,layer,True).merged(),COLORS[name],.84)
    ax.set(xlim=(-14,9),ylim=(-10,17),aspect='equal',xlabel='Horizontal position (µm)')
    ax.grid(alpha=.12)


def main(final):
    baseline=measures(ROOT/'source_rf.spice')
    updated=json.loads((final/'capacitance.json').read_text())
    entries=[]
    for node,before in baseline['phase'].items():
        after=updated['phase'][node]
        entries.append((node,before['ground_ff'],after['ground_ff'],before['total_ff'],after['total_ff']))
    with (final/'node_capacitance.csv').open('w',newline='') as file:
        writer=csv.writer(file)
        writer.writerow(['node','old_ground_ff','new_ground_ff','old_total_ff','new_total_ff'])
        for node,*values in entries:
            writer.writerow([node,*(f'{value:.4f}' for value in values)])
    fig,axes=plt.subplots(1,2,figsize=(9.6,6.3),layout='constrained',sharey=True)
    for ax,file,title in zip(axes,(ROOT/'baseline_vco.gds',final/'Differential_VCO_low_cap.gds'),
                             ('Original A01 VCO','Lower-capacitance routing')):
        geometry(ax,file)
        ax.set_title(title)
    axes[0].set_ylabel('Vertical position (µm)')
    handles=[plt.Line2D([0],[0],color=color,lw=3,label=label) for label,color in COLORS.items()]
    fig.legend(handles=handles,loc='outside lower center',ncol=5,frameon=False)
    fig.savefig(final/'routing_comparison.png',dpi=190)


if __name__=='__main__':
    main(ROOT/sys.argv[1])
