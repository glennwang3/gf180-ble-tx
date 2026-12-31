#!/usr/bin/env python3
"""Gate-level Verilog netlist (output of place and route) -> SPICE subcircuit made of standard cell instances.

    python3 nl2spice.py NETLIST.v CELL_LIBRARY.spice OUT.spice NAME "PORT PORT ..." ["comment line" ...]

The four digital files in build/spice/macros are made with it (digital.sh).  Everything comes from the Verilog netlist; the layout is not
used.  The library (the PDK's SPICE netlists of the standard cells) only gives each cell's pin order and tells which cells hold devices.
  * supply pins: VDD and VNW (n-well) go to VDD, VSS and VPW (substrate) to VSS, as in the power grid of the block
  * order: logic, then antenna diodes, then decoupling cells.  Fill, end cap and tap cells hold no devices and are left out
  * a pin that the Verilog netlist does not connect gets a net of its own (nc_<instance>_<pin>)
It stops if a port, cell or pin does not fit, if two names differ only in upper / lower case (SPICE ignores case), or if an input floats.
"""
import collections
import re
import sys

SUPPLY = {"VDD": "VDD", "VNW": "VDD", "VPW": "VSS", "VSS": "VSS"}
PREFIX = re.compile(r"^gf180mcu_fd_sc_mcu\dt5v0__")


def library(path):
    """cell -> (pins in order, number of devices)"""
    cells, name = {}, None
    text = re.sub(r"\r?\n\+", " ", open(path).read())
    for line in text.splitlines():
        t = line.split()
        if not t or t[0].startswith("*"):
            continue
        if t[0].lower() == ".subckt":
            name = t[1]; cells[name] = [t[2:], 0]
        elif t[0].lower() == ".ends":
            name = None
        elif name:
            cells[name][1] += 1
    return cells


def tokens(text):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    # escaped names end at the next white space; then plain names with an optional bit select; then punctuation
    return [m.group(0) for m in re.finditer(r"\\\S+(?=\s)|[A-Za-z_][\w$]*(?:\s*\[\d+\])?|\[\d+:\d+\]|[();,.]|\S", text)]


def clean(name):
    return re.sub(r"\s", "", name[1:] if name.startswith("\\") else name)


def netlist(path):
    """module name, {port bit: direction}, [(cell, instance, {pin: net})]"""
    tk = tokens(open(path).read())
    assert tk.count("module") == 1 and tk[0] == "module", "one module per file"
    module, ports, inst, i = clean(tk[1]), {}, [], tk.index(";") + 1
    while tk[i] != "endmodule":
        j = tk.index(";", i)
        s = tk[i:j]; i = j + 1
        if s[0] in ("input", "output", "inout", "wire"):
            rng, names = None, s[1:]
            if re.match(r"^\[\d+:\d+\]$", names[0]):
                rng = [int(v) for v in names[0][1:-1].split(":")]; names = names[1:]
            if s[0] == "wire":
                continue
            for n in (clean(x) for x in names if x != ","):
                for b in ([None] if rng is None else range(min(rng), max(rng) + 1)):
                    ports[n if b is None else f"{n}[{b}]"] = s[0]
            continue
        cell, name = clean(s[0]), clean(s[1])
        assert s[2] == "(" and s[-1] == ")", ("statement not understood", s[:12])
        pins, k = {}, 3
        while k < len(s) - 1:
            assert s[k] == "." and s[k + 2] == "(", ("connection not understood", cell, name, s[k:k + 6])
            pin = clean(s[k + 1])
            assert pin not in pins, (name, pin)
            if s[k + 3] == ")":
                k += 4
            else:
                assert s[k + 4] == ")", ("only single nets are supported", cell, name, s[k:k + 8])
                pins[pin] = clean(s[k + 3]); k += 5
            if k < len(s) - 1:
                assert s[k] == ",", (name, s[k:k + 4])
                k += 1
        inst.append((cell, name, pins))
    return module, ports, inst


def wrap(words, width=118):
    out, line = [], words[0]
    for w in words[1:]:
        if len(line) + 1 + len(w) > width:
            out.append(line); line = "+ " + w
        else:
            line += " " + w
    return "\n".join(out + [line])


def main():
    src, lib, out, name, order = sys.argv[1:6]
    notes, cells, order = sys.argv[6:], library(lib), order.split()
    module, ports, inst = netlist(src)
    assert sorted(order) == sorted(list(ports) + ["VDD", "VSS"]), ("port list", sorted(set(order) ^ (set(ports) | {"VDD", "VSS"})))
    groups, dropped, used, drivers = collections.OrderedDict((g, []) for g in ("logic", "antenna", "decap")), collections.Counter(), set(), collections.Counter()
    loads = collections.Counter()
    for cell, iname, pins in inst:
        assert cell in cells, ("not in the library", cell)
        libpins, ndev = cells[cell]
        extra = set(pins) - set(libpins)
        assert not extra, (cell, iname, "pins not in the library", extra)
        short = PREFIX.sub("", cell)
        if ndev == 0:
            assert not set(pins) - set(SUPPLY), (cell, iname, "has no devices but is connected")
            dropped[re.sub(r"_\d+$", "", short)] += 1
            continue
        nodes = []
        for p in libpins:
            if p in SUPPLY:
                assert pins.get(p, SUPPLY[p]) == SUPPLY[p], (iname, p, pins.get(p))
                nodes.append(SUPPLY[p]); continue
            net = pins.get(p)
            if net is None:
                assert p in ("Z", "ZN", "Q", "QN", "CO", "S"), ("input not connected", cell, iname, p)
                net = f"nc_{iname}_{p}"
            nodes.append(net)
            (drivers if p in ("Z", "ZN", "Q", "QN", "CO", "S") and not (p == "S" and "mux" in short) else loads)[net] += 1
        used.update(nodes)
        g = "antenna" if short.startswith("antenna") else "decap" if short.startswith("fillcap") else "logic"
        groups[g].append(wrap(["X" + iname] + nodes + [cell]))
    # every net has exactly one driver (a cell output or an input port); no names that differ in case only
    for n in used - {"VDD", "VSS"}:
        d = drivers[n] + (ports.get(n) == "input")
        assert d == 1, ("net with", d, "drivers", n)
    for p, d in ports.items():
        assert p in used, ("port not connected", p)
    names = sorted(used | set(order))
    low = collections.Counter(n.lower() for n in names)
    assert not [n for n in names if low[n.lower()] > 1], "net names that differ in case only"
    low = collections.Counter(n.lower() for _, n, _ in inst)
    assert max(low.values()) == 1, "instance names that differ in case only"
    n = {g: len(v) for g, v in groups.items()}
    title = {"logic": "logic", "antenna": "antenna diodes", "decap": "decoupling capacitors between VDD and VSS"}
    with open(out, "w", newline="\n") as f:
        for c in notes:
            f.write(f"* {c}\n")
        f.write(wrap([".subckt", name] + order) + "\n")
        for g, v in groups.items():
            if v:
                f.write(f"* {title[g]}: {n[g]} cells\n" + "\n".join(v) + "\n")
        f.write(f".ends {name}\n")
    print(f"{name}: module {module}, {n['logic']} logic cells, {n['antenna']} antenna diodes, {n['decap']} decoupling cells, "
          f"{len(used) - 2} signal nets; left out (no devices): {dict(dropped)}")


if __name__ == "__main__":
    main()
