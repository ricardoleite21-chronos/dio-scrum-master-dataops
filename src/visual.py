"""Deterministic, dependency-free SVG charts for synthetic DataOps metrics."""
from html import escape
from src.model import ROOT, load_data, sprint_metrics, sprint_series, ops_metrics, backlog_status

COLORS = ("#087E89", "#8599AD", "#CC9146")


def chart(title, rows, category, fields, kind="line", ceiling=None):
    """Render grouped bars or lines from numeric metric columns (no image decoding)."""
    width, height = 560, 244
    left, top, plot_w, plot_h = 43, 46, 495, 150
    vals = [float(row.get(key) or 0) for row in rows for key, _ in fields]
    high = max([1, ceiling or 0, *vals])
    step = plot_w / max(1, len(rows))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">',
             '<rect width="560" height="244" rx="12" fill="#fff"/>',
             f'<text x="18" y="23" fill="#142D47" font-size="15" font-weight="bold">{escape(title)}</text>']
    for n in range(5):
        y = top + plot_h * n / 4
        parts.append(f'<path d="M{left} {y}H{left+plot_w}" stroke="#DCE5EC"/>')
        parts.append(f'<text x="5" y="{y+4}" font-size="10" fill="#52677B">{high*(4-n)/4:.1f}</text>')
    for i, row in enumerate(rows):
        label = escape(str(row[category]))
        parts.append(f'<text x="{left+(i+.5)*step:.2f}" y="210" text-anchor="middle" font-size="10" fill="#52677B">{label}</text>')
    for j, (key, label) in enumerate(fields):
        color = COLORS[j % len(COLORS)]
        points = []
        for i, row in enumerate(rows):
            val = float(row.get(key) or 0)
            x, y = left+(i+.5)*step, top+plot_h*(1-val/high)
            if kind == "bar":
                bw = step*.70/len(fields)
                parts.append(f'<rect x="{x-step*.35+j*bw:.2f}" y="{y:.2f}" width="{bw-2:.2f}" height="{top+plot_h-y:.2f}" fill="{color}"><title>{escape(str(row[category]))}: {val:g}</title></rect>')
            else:
                points.append(f"{x:.2f},{y:.2f}")
                parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3" fill="{color}"><title>{escape(str(row[category]))}: {val:g}</title></circle>')
        if kind == "line" and points:
            parts.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        parts.append(f'<rect x="{20+j*170}" y="224" width="10" height="10" fill="{color}"/><text x="{34+j*170}" y="233" fill="#142D47" font-size="10">{escape(label)}</text>')
    if not rows:
        parts.append('<text x="280" y="122" text-anchor="middle" fill="#52677B">Sem dados</text>')
    return "".join(parts) + "</svg>"


def render_preview(d):
    trends = [sprint_metrics(d, s["id"]) for s in d["sprints"]]
    operations = ops_metrics(d["runs"])
    ratios = [{"sprint": s["id"], **ops_metrics([r for r in d["runs"] if r["sprint"] == s["id"]])} for s in d["sprints"]]
    statuses = [{"status": label, "count": operations[key]} for key, label in (("succeeded", "Sucesso"), ("failed", "Falha"), ("cancelled", "Cancelamento"))]
    panels = [
        chart("Entregas por Sprint", trends, "sprint", [("initial_points", "Plano inicial"), ("completed_points", "Concluído")], "bar"),
        chart("Burnup · S2", sprint_series(d, "S2"), "day", [("scope", "Escopo"), ("done", "Concluído")]),
        chart("Cumprimento do SLA", ratios, "sprint", [("sla_pct", "SLA %")], "bar", 100),
        chart("Estado das execuções", statuses, "status", [("count", "Execuções")], "bar"),
    ]
    metrics = [(len(trends), "Sprints simuladas"), (sum(i["state"] == "Done" for i in backlog_status(d)), "PBIs concluídos"),
               (sum(v["completed_points"] for v in trends), "Pontos concluídos"), (operations["runs"], "Execuções sintéticas")]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 710" role="img" aria-label="Agile DataOps visão executiva">',
             '<rect width="1200" height="710" fill="#F4F7FA"/>',
             '<text x="35" y="42" font-family="sans-serif" font-size="29" font-weight="bold" fill="#142D47">Agile DataOps Command Center</text>',
             '<text x="35" y="68" font-family="sans-serif" font-size="15" fill="#52677B">Formação DIO · Gestão de entrega e operação · Dados simulados</text>']
    for i, (value, label) in enumerate(metrics):
        x = 35 + i*290
        parts.append(f'<rect x="{x}" y="85" width="265" height="78" rx="11" fill="#fff"/><text x="{x+15}" y="120" fill="#087E89" font-size="27" font-weight="bold">{value}</text><text x="{x+15}" y="146" fill="#142D47" font-size="14">{escape(label)}</text>')
    for i, panel in enumerate(panels):
        x, y = 25+(i%2)*590, 178+(i//2)*253
        parts.append(f'<svg x="{x}" y="{y}" width="570" height="244">{panel}</svg>')
    parts.append('<text x="35" y="695" fill="#52677B" font-size="12">Story points não são meta de produtividade. Sucesso e SLA excluem cancelamentos.</text></svg>')
    return "".join(parts)


def main():
    output = ROOT / "docs/assets/visao-executiva.svg"
    output.write_text(render_preview(load_data()), encoding="utf-8")
    print("PASS: static executive SVG preview generated from validated synthetic data.")


if __name__ == "__main__":
    main()
