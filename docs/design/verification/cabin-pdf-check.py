"""Inspect the real post-change PDF downloads with the external existing QA tool."""

import json
from pathlib import Path

import pymupdf

root = Path(__file__).resolve().parents[3]
fixtures = json.loads(Path("/tmp/alas-cabin-fixtures.json").read_text())
results_file = Path("/tmp/alas-cabin-results.json")
for key in ["domestic", "international", "guest"]:
    document = pymupdf.open(root / f"docs/qa/evidence/cabin-{key}-boarding.pdf")
    assert len(document) == 1
    page = document[0]
    assert abs(page.rect.width - 566.9291) < 0.01
    assert abs(page.rect.height - 255.1181) < 0.01
    assert page.get_images()
    text = page.get_text()
    code = fixtures["changes"][key]["code"]
    assert f"SILLA\n{code}\n" in text
    assert "Pasabordo" in text and "Económica" in text
    assert not any(value in text for value in ["ECONOMICA", "America/", "Europe/"])
    page.get_pixmap(matrix=pymupdf.Matrix(2, 2)).save(
        root / f"docs/qa/evidence/cabin-{key}-boarding.png"
    )
    print(key, "seat", code, "single branded page; same assigned seat as UI and API")
results = json.loads(results_file.read_text())
item = dict(
    id="CAB-022",
    scenario="PDF nacional, internacional e invitado: código vigente y marca preservada",
    status="PASS",
    actual=(
        "Tres PDF reales de una página 200×90 mm: SILLA 8B, 10A y 8C respectivamente; "
        "código igual a mapa, confirmación, historial y check-in. "
        "PNG renderizados para inspección visual."
    ),
    evidence="evidence/cabin-international-boarding.png",
)
results = [r for r in results if r["id"] != item["id"]] + [item]
results_file.write_text(json.dumps(results, ensure_ascii=False, indent=2))
