"""Reroute A01 oscillator nets while retaining the existing device landings."""
import argparse
import hashlib
import heapq
import itertools
import json
from pathlib import Path
import random

import klayout.db as db
import numpy as np

from layout_connectivity import METAL, VIA, l2n_of


ROOT = Path(__file__).resolve().parent
PHASES = [f'O{k}{p}' for k in range(1, 5) for p in 'PN']
WIRE = 140
PAD = 200
CUT = 130


def rectangle(x, y, radius):
    return db.Box(x-radius, y-radius, x+radius, y+radius)


def masks(xs, ys, regions, clearance, radius):
    """Rasterize spacing keepouts for the given wire or landing half-width."""
    shape = (len(xs), len(ys))
    result = np.zeros((len(regions), *shape), dtype=bool)
    edge = clearance + radius
    for level, region in enumerate(regions):
        for polygon in region.decompose_trapezoids_to_region().each():
            b = polygon.bbox()
            xlo = xs.searchsorted(b.left-edge, side='right')
            xhi = xs.searchsorted(b.right+edge)
            ylo = ys.searchsorted(b.bottom-edge, side='right')
            yhi = ys.searchsorted(b.top+edge)
            result[level, xlo:xhi, ylo:yhi] = True
    return result


def route(start, goals, grid, blocked, landing, access, coupling, layer_cost, via_cost):
    xs, ys = grid
    nx, ny = len(xs), len(ys)
    target = np.array([(xs[x], ys[y]) for _, x, y in goals])
    min_x, min_y = target.min(axis=0)
    max_x, max_y = target.max(axis=0)
    weight = min(layer_cost)

    def estimate(x, y):
        return weight * (max(min_x-xs[x], xs[x]-max_x, 0) + max(min_y-ys[y], ys[y]-max_y, 0))

    distance = {start: 0.0}
    parent = {start: None}
    queue = [(estimate(*start[1:]), 0.0, start)]
    while queue:
        _, cost, point = heapq.heappop(queue)
        if cost != distance[point]:
            continue
        if point in goals:
            path = [point]
            while parent[path[-1]] is not None:
                path.append(parent[path[-1]])
            return path
        z,x,y = point
        options = []
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            xx,yy = x+dx,y+dy
            if 0 <= xx < nx and 0 <= yy < ny and not blocked[z,xx,yy]:
                length = abs(int(xs[xx]-xs[x])) + abs(int(ys[yy]-ys[y]))
                options.append(((z,xx,yy), length * (layer_cost[z]+coupling[z,xx,yy])))
        for zz in (z-1,z+1):
            cut = min(z,zz)
            if (0 <= zz < len(blocked) and not landing[z,x,y] and not landing[zz,x,y]
                    and not access[cut,x,y]):
                options.append(((zz,x,y), via_cost))
        for neighbor, step in options:
            new = cost+step
            if new < distance.get(neighbor, float('inf')):
                distance[neighbor] = new
                parent[neighbor] = point
                heapq.heappush(queue, (new+estimate(*neighbor[1:]), new, neighbor))
    raise RuntimeError(f'Cannot reach remaining terminals from {start}')


def trace(path, grid, layers, cuts, nodes, vias_used):
    xs,ys = grid
    nodes.update(path)
    previous = None
    start = stop = path[0]

    def finish(a,b):
        z,x,y = a
        _,xx,yy = b
        layers[z].insert(db.Box(int(min(xs[x],xs[xx]))-WIRE, int(min(ys[y],ys[yy]))-WIRE,
                                int(max(xs[x],xs[xx]))+WIRE, int(max(ys[y],ys[yy]))+WIRE))

    for a,b in itertools.pairwise(path):
        z,x,y = a
        zz,xx,yy = b
        if z != zz:
            finish(start,stop)
            lx,ly = int(xs[x]),int(ys[y])
            for level in (z,zz):
                layers[level].insert(rectangle(lx,ly,PAD))
            cut_layer = min(z,zz)
            cuts[cut_layer].insert(rectangle(lx,ly,CUT))
            vias_used.add((cut_layer,x,y))
            start = stop = b
            previous = None
            continue
        direction = (x == xx)
        if previous is not None and direction != previous:
            finish(start,stop)
            start = a
        previous = direction
        stop = b
    finish(start,stop)


def build(args):
    ly = db.Layout()
    source = ROOT/'source_A01.gds' if not args.base else ROOT/args.base/'A01_VCO_low_cap.gds'
    source_manifest = ROOT/'source_assembly.json' if not args.base else ROOT/args.base/'assembly.json'
    ly.read(str(source))
    cell = ly.cell('Differential_VCO')
    manifest = json.loads(source_manifest.read_text())
    parent = ly.cell(manifest['top'])
    dx,dy = manifest['placement']['vco']['delta_dbu']
    local = db.Trans(-dx,-dy)
    cell.flatten(False)
    mapping, topology = l2n_of(ly,cell)
    circuit = mapping.netlist().circuit_by_name(cell.name)
    by_name = {net.expanded_name():net for net in circuit.each_net()}
    selected = args.phases or PHASES
    number = args.layers
    metals, vias = METAL[1:1+number], VIA[1:number]
    own = {phase: [mapping.shapes_of_net(by_name[phase],layer,True).merged()
                   for layer in topology['met'][1:1+number] + topology['via'][1:number]]
           for phase in selected}
    terminals = {phase: sorted({(poly.bbox().center().x,poly.bbox().center().y)
                               for poly in mapping.shapes_of_net(by_name[phase],topology['via'][0],True).each()})
                 for phase in selected}
    for phase in selected:
        if len(terminals[phase]) < 2:
            raise ValueError(f'Incomplete access terminals for {phase}: {terminals[phase]}')
        for layer in topology['met'][1+number:]:
            if not mapping.shapes_of_net(by_name[phase],layer,True).is_empty():
                raise ValueError(f'{phase} uses a metal outside the optimization layers')
    fixed = []
    for i,spec in enumerate(metals+vias):
        fixed.append(db.Region(cell.shapes(ly.layer(*spec))).merged() -
                     sum((own[p][i] for p in selected),db.Region()).merged())
    lower = db.Region(cell.shapes(ly.layer(*METAL[0]))).merged()
    boundary = db.Region(cell.bbox().enlarged(4000))
    parent_geometry = [(db.Region(parent.shapes(ly.layer(*layer))).transformed(local)&boundary).merged()
                       for layer in metals+vias]
    all_points = [p for group in terminals.values() for p in group]
    first_x, first_y = (min(t)-2500 for t in zip(*all_points))
    last_x, last_y = (max(t)+2500 for t in zip(*all_points))
    pitch = args.pitch
    xs = np.array(sorted(set(range(first_x,last_x,pitch)) | {x for x,_ in all_points}))
    ys = np.array(sorted(set(range(first_y,last_y,pitch)) | {y for _,y in all_points}))
    xm, ym = ({int(p):i for i,p in enumerate(coord)} for coord in (xs,ys))
    layer_cost = args.layer_cost[:number]
    coupling = masks(xs,ys,[lower,*fixed[:number-1]],0,WIRE).astype(float)*args.coupling
    order = selected.copy()
    if args.seed:
        random.Random(args.seed).shuffle(order)
    if args.order:
        order = args.order
        if sorted(order) != sorted(selected):
            raise ValueError('Explicit order must contain every routed phase exactly once')
    values = {}
    reserved = {phase: (db.Region([rectangle(x,y,200) for x,y in terminals[phase]]) & own[phase][0])
                for phase in selected}
    for phase in order:
        other_landings = sum((reg for other,reg in reserved.items() if other != phase), db.Region())
        search_metals = [(fixed[z]+parent_geometry[z]).merged() for z in range(number)]
        search_metals[0] = (search_metals[0]+other_landings).merged()
        pad = masks(xs,ys,search_metals,args.space,PAD)
        blocked = masks(xs,ys,search_metals,args.space,WIRE)
        cut_obstacles = masks(xs,ys,[(a+b).merged() for a,b in
                                   zip(fixed[number:],parent_geometry[number:])],260,CUT)
        # Consecutive-level stacked vias are permitted. Consecutive vias on the
        # same level must keep the ordinary edge spacing.
        phase_layers = [db.Region() for _ in metals]
        phase_cuts = [db.Region() for _ in vias]
        nodes = set()
        existing_vias = set()
        accesses = [(0,xm[x],ym[y]) for x,y in terminals[phase]]
        for x,y in terminals[phase]:
            if pad[0,xm[x],ym[y]]:
                # Preserve the existing landing aperture when a following wire
                # has less space than a new square pad needs.
                window = db.Region(rectangle(x,y,240))
                original = window & own[phase][0]
                if original.is_empty():
                    raise RuntimeError(f'{phase}: missing M2 landing at {(x,y)}')
                phase_layers[0] += original
            else:
                phase_layers[0].insert(rectangle(x,y,PAD))
        remaining = set(accesses)
        nodes.add(remaining.pop())
        while remaining:
            start = min(remaining,key=lambda p:min(abs(int(xs[p[1]]-xs[q[1]]))+
                          abs(int(ys[p[2]]-ys[q[2]])) for q in nodes))
            same_net_cut = cut_obstacles | masks(xs,ys,phase_cuts,260,CUT)
            for cut,x,y in existing_vias:
                same_net_cut[cut,x,y] = False
            try:
                path = route(start,nodes,(xs,ys),blocked,pad,same_net_cut,coupling,
                             layer_cost,args.via_cost)
            except RuntimeError as failure:
                _,i,j = start
                raise RuntimeError(f'{phase} terminal {(xs[i],ys[j])} cannot reach {len(nodes)} nodes. '
                                   f'Wire blocked {blocked[:,i,j].tolist()}, pad blocked {pad[:,i,j].tolist()}') from failure
            trace(path,(xs,ys),phase_layers,phase_cuts,nodes,existing_vias)
            remaining.difference_update(nodes)
        for z, shape in enumerate(phase_layers):
            before = shape.merged()
            closed = before
            for dx,dy in ((140,0),(0,140)):
                closed = closed.sized(dx,dy,2).merged().sized(-dx,-dy,2).merged()
            clearance = search_metals[z].sized(args.space,2)
            phase_layers[z] = (before + ((closed-before)-clearance)).merged()
        for i,extra in enumerate(phase_layers+phase_cuts):
            fixed[i] = (fixed[i]+extra).merged()
        for metal,_ in METAL:
            for shape in list(cell.shapes(ly.layer(metal,10)).each()):
                if shape.is_text() and shape.text.string == phase:
                    shape.delete()
        x,y = terminals[phase][len(terminals[phase])//2]
        cell.shapes(ly.layer(METAL[1][0],10)).insert(db.Text(phase,db.Trans(x,y)))
        values[phase] = {'anchors':len(accesses), 'via2_and_via3':len(existing_vias),
                         'old_area_um2':sum(p.area() for p in own[phase][:number])*1e-6,
                         'new_area_um2':sum(p.area() for p in phase_layers)*1e-6}
        print(phase, values[phase],flush=True)
    for spec,region in zip(metals+vias,fixed):
        target = cell.shapes(ly.layer(*spec))
        target.clear()
        target.insert(region)
    verification, layers = l2n_of(ly,cell)
    found = verification.netlist().circuit_by_name(cell.name)
    verified = {net.expanded_name():net for net in found.each_net()}
    for phase in selected:
        net = verified.get(phase)
        if net is None or not (mapping.shapes_of_net(by_name[phase],topology['via'][0],True) ^
                               verification.shapes_of_net(net,layers['via'][0],True)).is_empty():
            raise RuntimeError(f'{phase} has a short or open after rerouting')
    output = ROOT/args.name
    output.mkdir(exist_ok=True)
    gds = output/'A01_VCO_low_cap.gds'
    ly.write(str(gds))
    options = db.SaveLayoutOptions()
    options.select_cell(cell.cell_index())
    ly.write(str(output/'Differential_VCO_low_cap.gds'),options)
    manifest['gds_sha256'] = hashlib.sha256(gds.read_bytes()).hexdigest()
    (output/'assembly.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (output/'route_geometry.json').write_text(json.dumps(values,indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name')
    parser.add_argument('--base')
    parser.add_argument('--phases',nargs='+',choices=PHASES)
    parser.add_argument('--order',nargs='+',choices=PHASES)
    parser.add_argument('--layers',type=int,default=3,choices=(2,3))
    parser.add_argument('--pitch',type=int,default=200)
    parser.add_argument('--seed',type=int,default=0)
    parser.add_argument('--space',type=int,default=280)
    parser.add_argument('--coupling',type=float,default=.20)
    parser.add_argument('--via-cost',type=float,default=900)
    parser.add_argument('--layer-cost',type=float,nargs=3,default=[1.0,.95,.87])
    build(parser.parse_args())
