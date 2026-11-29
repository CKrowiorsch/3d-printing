"""Reproduzierbare, rein lesende Prüfung dieses 3MF (Python-Standardbibliothek).

Aufruf: python models/gaming/dsa/pruefe_modell.py
Keine Reparatur, kein Slicing; Selbstüberschneidungen werden nicht geprüft.
"""
from collections import Counter
from pathlib import Path, PurePosixPath
import hashlib
import json
import math
import xml.etree.ElementTree as ET
import zipfile


def main():
    path = Path(__file__).with_name('Nordlandtrilogie-V2-P2S.3mf')
    report = {'file': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None, 'Beschädigtes ZIP'
        names = archive.namelist()
        assert len(names) == len(set(names)), 'Doppelte Archivpfade'
        xml_files = [n for n in names if n.endswith(('.xml', '.rels', '.model'))]
        for name in xml_files:
            if not name.endswith('object_10.model'):
                root = ET.fromstring(archive.read(name))
                if name.endswith('.rels'):
                    base = PurePosixPath(name).parent.parent
                    for rel in root:
                        assert rel.get('TargetMode') != 'External', 'Externe Referenz'
                        target = rel.get('Target')
                        resolved = target.lstrip('/') if target.startswith('/') else str(base / target)
                        assert resolved in names, (name, target)
        model = ET.fromstring(archive.read('3D/3dmodel.model'))
        assert model.get('unit') == 'millimeter'
        ns = {'m': 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
        item = model.find('m:build/m:item', ns)
        component = model.find('m:resources/m:object/m:components/m:component', ns)
        assert item.get('objectid') == model.find('m:resources/m:object', ns).get('id')
        identity = [1., 0., 0., 0., 1., 0., 0., 0., 1.]
        transform = list(map(float, item.get('transform').split()))
        assert transform[:9] == identity, 'Andere Transformation: Prüfung anpassen'
        assert list(map(float, component.get('transform').split())) == identity + [0., 0., 0.]
        mesh_path = component.get('{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path').lstrip('/')
        vertices, edges, faces = [], {}, set()
        parents = []
        def find(i):
            while parents[i] != i:
                parents[i] = parents[parents[i]]
                i = parents[i]
            return i
        count = degenerate = duplicates = 0
        volume6 = bottom_area2 = 0.
        with archive.open(mesh_path) as stream:
            for event, element in ET.iterparse(stream, events=('end',)):
                tag = element.tag.rsplit('}', 1)[-1]
                if tag == 'object':
                    assert element.get('id') == component.get('objectid')
                if tag == 'vertex':
                    v = tuple(float(element.get(k)) for k in ('x', 'y', 'z'))
                    assert all(map(math.isfinite, v)), 'Nicht-endliche Koordinate'
                    parents.append(len(vertices))
                    vertices.append(v)
                elif tag == 'triangle':
                    ids = tuple(int(element.get(k)) for k in ('v1', 'v2', 'v3'))
                    assert all(0 <= i < len(vertices) for i in ids), 'Ungültiger Vertexindex'
                    a, b, c = (vertices[i] for i in ids)
                    ab = tuple(b[i] - a[i] for i in range(3))
                    ac = tuple(c[i] - a[i] for i in range(3))
                    cross = (ab[1]*ac[2]-ab[2]*ac[1], ab[2]*ac[0]-ab[0]*ac[2], ab[0]*ac[1]-ab[1]*ac[0])
                    degenerate += sum(x*x for x in cross) <= 1e-20
                    volume6 += sum(a[i]*cross[i] for i in range(3))
                    if a[2] == b[2] == c[2] == 0:
                        bottom_area2 += abs(cross[2])
                    x, y, z = sorted(ids)
                    key = (x * len(vertices) + y) * len(vertices) + z
                    duplicates += key in faces
                    faces.add(key)
                    for u, v in zip(ids, (ids[1], ids[2], ids[0])):
                        key = min(u, v) * len(vertices) + max(u, v)
                        # Untere 32 Bit: Anzahl; obere Bits: Richtungsbilanz.
                        edges[key] = edges.get(key, 0) + 1 + ((1 if u < v else -1) << 32)
                        ru, rv = find(u), find(v)
                        if ru != rv:
                            parents[rv] = ru
                    count += 1
                element.clear()
        edge_counts = Counter(v & 0xffffffff for v in edges.values())
        orientation_errors = sum((v & 0xffffffff) == 2 and v >> 32 != 0 for v in edges.values())
        bounds = [[min(v[i] for v in vertices), max(v[i] for v in vertices)] for i in range(3)]
        placed = [[bounds[i][j] + transform[9+i] for j in range(2)] for i in range(3)]
        settings = json.loads(archive.read('Metadata/project_settings.config'))
        assert settings['printable_area'] == ['0x0', '256x0', '256x256', '0x256']
        fits = all(0 <= a <= b <= limit for (a,b), limit in zip(placed, (256,256,float(settings['printable_height']))))
        changes = ET.fromstring(archive.read('Metadata/custom_gcode_per_layer.xml'))
        report.update(zip_crc_ok=True, xml_files_checked=len(xml_files), vertices=len(vertices),
                      triangles=count, unique_coordinates=len(set(vertices)),
                      bounds_mm=bounds, placed_bounds_mm=placed,
                      dimensions_mm=[b-a for a,b in bounds], edge_incidence=dict(edge_counts),
                      inconsistent_edges=orientation_errors, degenerate_triangles=degenerate,
                      duplicate_triangles=duplicates, connected_components=len({find(i) for i in range(len(vertices))}),
                      euler_characteristic=len(vertices)-len(edges)+count,
                      signed_volume_mm3=volume6/6, bottom_area_mm2=bottom_area2/2,
                      fits_embedded_profile=fits,
                      profile={k:settings[k] for k in ('printer_settings_id','print_settings_id','layer_height','initial_layer_print_height','nozzle_diameter','enable_support','filament_type','filament_colour')},
                      color_changes=[e.attrib for e in changes.iter('layer')],
                      sliced_toolpath_present=any(n.lower().endswith(('.gcode','.gcode.3mf')) for n in names))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
