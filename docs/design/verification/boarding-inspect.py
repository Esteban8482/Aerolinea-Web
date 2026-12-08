"""Offline PDF checks using the same external PyMuPDF tool used in the original QA.

Not a product dependency. Run via the existing external QA environment.
"""
import json
import re
from pathlib import Path

import pymupdf

root = Path(__file__).resolve().parents[3]
evidence = root / 'docs/qa/evidence'
fixtures = json.loads(Path('/tmp/alas-boarding-regression.json').read_text())
private = json.loads(Path('/tmp/alas-boarding-private.json').read_text())
results_file = Path('/tmp/alas-boarding-results.json')
results = json.loads(results_file.read_text())


def inspect(name):
    document = pymupdf.open(evidence / name)
    assert len(document) == 1
    page = document[0]
    assert abs(page.rect.width - 200 * 72 / 25.4) < .01
    assert abs(page.rect.height - 90 * 72 / 25.4) < .01
    text = page.get_text()
    assert not re.search(r'ECONOMICA|PRIMERA_CLASE|America/|Europe/|académic|simulad', text, re.I)
    assert page.get_images(), 'Brand must be embedded, not a network dependency.'
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            for span in line['spans']:
                box = pymupdf.Rect(span['bbox'])
                assert page.rect.contains(box), (name, 'text outside page')
    return document, text


for number, (name, purchase, flight_key, code_suffix) in enumerate([
    ('boarding-domestic-authenticated.pdf', 'normalGroup', 'domestic', '-01'),
    ('boarding-domestic-first.pdf', 'first', 'domestic', '-01'),
    ('boarding-international.pdf', 'international', 'international', '-01'),
    ('boarding-domestic-guest.pdf', 'domestic', 'domestic', '-01'),
    ('boarding-domestic-minor.pdf', 'domestic', 'domestic', '-02'),
    ('boarding-authenticated-guest.pdf', 'domestic', 'domestic', '-01'),
    ('boarding-email.pdf', 'domestic', 'domestic', '-02'),
], 1):
    record = fixtures['purchases'][purchase]
    flight = fixtures['flights'][flight_key]
    code = record['localizador'] + code_suffix
    ticket = next(t for t in record['tiquetes'] if t['codigo_tiquete'] == code)
    document, text = inspect(name)
    traveller = ticket['viajero']
    seat = (private['changedSeat'] if purchase == 'domestic' and code_suffix == '-01'
            else str(ticket['silla']['numero_silla']))
    expected = [traveller['nombres']+' '+traveller['apellidos'], flight['codigo_vuelo'],
                flight['ruta']['origen']['nombre'], flight['ruta']['destino']['nombre'],
                '/'.join(reversed(flight['fecha_salida'].split('-'))), flight['hora_salida'][:5],
                '/'.join(reversed(flight['fecha_llegada'].split('-'))), flight['hora_llegada'][:5],
                'Primera clase' if ticket['clase'] == 'PRIMERA_CLASE' else 'Económica',
                seat, record['localizador'], code]
    for value in expected:
        assert value in text, (name, 'required data mismatch')
    if name in {'boarding-domestic-guest.pdf', 'boarding-domestic-first.pdf', 'boarding-international.pdf'}:
        document[0].get_pixmap(matrix=pymupdf.Matrix(2, 2)).save(evidence / name.replace('.pdf', '.png'))
    item = dict(id=f'PDF-R{number:02}', scenario=name,
                status='PASS', actual='Una página 200×90 mm; marca embebida; doce campos comparados con datos reales de compra/vuelo y silla actual; sin valores técnicos ni texto fuera de página.',
                evidence='evidence/' + name)
    results = [r for r in results if r['id'] != item['id']] + [item]

# All information must agree across guest and authenticated-session guest downloads.
assert (pymupdf.open(evidence/'boarding-domestic-guest.pdf')[0].get_text()
        == pymupdf.open(evidence/'boarding-authenticated-guest.pdf')[0].get_text())
long_document, long_text = inspect('boarding-long.pdf')
for value in ['Ángela', 'Muñoz', 'Núñez', 'Concepción', 'España', '12/12/2026', '13/12/2026']:
    assert value in long_text
long_document[0].get_pixmap(matrix=pymupdf.Matrix(2, 2)).save(evidence/'boarding-long.png')
results = [r for r in results if r['id'] != 'PDF-R08'] + [dict(
    id='PDF-R08', scenario='Nombres y ciudades largos con acentos y llegada al día siguiente',
    status='PASS', actual='Fixture aislado renderizado e inspeccionado: información completa y legible, una página, sin recortes. No es una descarga de compra persistida.',
    evidence='evidence/boarding-long.png')]
results_file.write_text(json.dumps(results, ensure_ascii=False, indent=2))
print('8 PDF cases passed; actual appearance must also be reviewed in the rendered images.')
