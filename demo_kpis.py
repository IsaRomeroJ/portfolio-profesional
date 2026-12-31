"""Caso de demostración: KPI de reclutamiento sobre datos sintéticos."""
import csv
from collections import defaultdict
from pathlib import Path

source = Path(__file__).with_name("demo_data.csv")
totals = defaultdict(lambda: [0, 0, 0, 0])
with source.open(encoding="utf-8-sig", newline="") as handle:
    for row in csv.DictReader(handle):
        values = [int(row[key]) for key in (
            "solicitadas", "cubiertas", "en_sla", "dias_totales_cierre"
        )]
        requested, closed, sla, days = values
        assert 0 <= sla <= closed <= requested and days >= 0
        totals[row["periodo"]] = [a + b for a, b in zip(totals[row["periodo"]], values)]

def ratio(numerator, denominator):
    return numerator / denominator if denominator else 0

for period, (requested, closed, sla, days) in sorted(totals.items()):
    print(f"{period} | solicitadas: {requested} | cobertura: "
          f"{ratio(closed, requested):.1%} | SLA: {ratio(sla, closed):.1%} | "
          f"días medios de cierre: {ratio(days, closed):.1f}")
