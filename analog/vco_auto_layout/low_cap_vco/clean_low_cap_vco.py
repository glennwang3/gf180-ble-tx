"""Repair inherited off-grid Metal1 and undersized body-tap active areas."""
import hashlib
import json
from pathlib import Path
import sys
from xml.etree import ElementTree

import klayout.db as db


def main(source,target):
    layout = db.Layout()
    layout.read(str(source/'A01_VCO_low_cap.gds'))
    top = layout.cell('Differential_VCO')
    if any(top.each_inst()):
        raise ValueError('Expected flattened VCO variant')
    report, = (source/'drc').glob('*main.lyrdb')
    xml = ElementTree.parse(report)
    active = top.shapes(layout.layer(22,0))
    contacts = db.Region(top.shapes(layout.layer(33,0)))
    implant = db.Region(top.shapes(layout.layer(31,0))) + db.Region(top.shapes(layout.layer(32,0)))
    count = 0
    via2_repairs = []
    for row in xml.findall('.//item'):
        category = row.findtext('category').strip("'")
        if category == 'V2.3d':
            marker = row.findtext('values/value').partition('polygon: ')[2]
            cut = db.DPolygon.from_s(marker).to_itype(layout.dbu).bbox()
            if (cut.width(),cut.height()) != (260,260):
                raise ValueError(f'Unexpected via cut marker {marker}')
            via2_repairs.append(cut.enlarged(70))
            continue
        if category != 'DF.9':
            continue
        marker = row.findtext('values/value').partition('polygon: ')[2]
        original = db.DPolygon.from_s(marker).to_itype(layout.dbu).bbox()
        enlarged = original.enlarged(25)
        if (original.width(),original.height()) != (400,400) or (contacts & db.Region(original)).is_empty():
            raise ValueError(f'Unexpected active marker: {marker}')
        if not (db.Region(enlarged.enlarged(160))-implant).is_empty():
            raise ValueError(f'Tap near implant boundary: {marker}')
        active.insert(enlarged)
        count += 1
    metal = top.shapes(layout.layer(34,0))
    old = db.Region(metal)
    if any(shape.is_text() for shape in metal.each()):
        raise ValueError('Unexpected label on conductor datatype')
    new = old.snapped(5,5)
    metal.clear()
    metal.insert(new.merged())
    for pad in via2_repairs:
        top.shapes(layout.layer(36,0)).insert(pad)
    target.mkdir(exist_ok=True)
    gds=target/'A01_VCO_low_cap.gds'
    layout.write(str(gds))
    options=db.SaveLayoutOptions()
    options.select_cell(top.cell_index())
    layout.write(str(target/'Differential_VCO_low_cap.gds'),options)
    spec=json.loads((source/'assembly.json').read_text())
    spec['gds_sha256']=hashlib.sha256(gds.read_bytes()).hexdigest()
    (target/'assembly.json').write_text(json.dumps(spec,indent=2)+'\n')
    print(f'Expanded {count} body taps and snapped Metal1 edges to 5 nm; '
          f'changed Metal1 area {(old ^ new).area()*1e-6:.3f} µm²')


if __name__ == '__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
