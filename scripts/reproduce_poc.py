#!/usr/bin/env python3
"""
UrbanFlow PoC reproduction script (Road Safety Hackathon 2027).

Re-runs the full backend flow on the included Kochi arterial dataset at 200%
rush-hour demand and writes data/processed/poc_results.json:

  1. Baseline User Equilibrium simulation (BPR + MSA, 30 iterations)
  2. Multi-core optimizer candidate evaluation (20 candidates, >=0.5% savings)
  3. Scenario simulations: one-way only, widening only, combined

Run from the repository root:
    python3 scripts/reproduce_poc.py
"""
import json
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND = os.path.join(ROOT, "backend")
if BACKEND not in sys.path:
    sys.path.insert(0, BACKEND)

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

CONFIG = {
    "algorithm": "msa",
    "max_iterations": 30,
    "convergence_tolerance": 0.001,
    "default_alpha": 0.15,
    "default_beta": 4.0,
    "cost_model": "bpr",
}

GRAPH_ID = "kochi_central"
DEMAND_MULTIPLIER = 2.0


def parse_sse_complete(text: str) -> dict:
    for line in reversed(text.splitlines()):
        if line.startswith("data: "):
            event = json.loads(line[len("data: "):])
            if event.get("type") == "complete":
                return event["result"]
    raise RuntimeError("Optimizer stream did not emit a complete result.")


def scenario_summary(report: dict) -> dict:
    metrics = report["intervention"]["summary_metrics"]
    return {
        "avg_travel_time_mins": metrics["avg_travel_time_mins"],
        "change_pct": report["delta"]["avg_travel_time_change_pct"],
        "avg_network_speed_kmh": metrics["avg_network_speed_kmh"],
        "severely_congested_edges_count": metrics["severely_congested_edges_count"],
        "actions_applied": len(report["modifications"]),
    }


def main() -> None:
    client = TestClient(app)
    started = time.time()

    graph_res = client.get(f"/api/graphs/{GRAPH_ID}")
    graph_res.raise_for_status()
    graph = graph_res.json()
    demand_res = client.get(f"/api/graphs/{GRAPH_ID}/demand")
    demand_res.raise_for_status()
    demand = demand_res.json()
    total_demand_vph = sum(d["volume_vph"] for d in demand["demands"])

    base_res = client.post(
        "/api/simulate",
        json={
            "graph_id": GRAPH_ID,
            "demand_multiplier": DEMAND_MULTIPLIER,
            "config": CONFIG,
        },
    )
    base_res.raise_for_status()
    baseline = base_res.json()

    opt_res = client.get(
        "/api/optimizer/stream-optimize",
        params={
            "graph_id": GRAPH_ID,
            "demand_multiplier": DEMAND_MULTIPLIER,
            "max_iterations": CONFIG["max_iterations"],
            "max_candidates": 20,
            "min_savings_pct": 0.5,
            "convergence_tolerance": CONFIG["convergence_tolerance"],
            "alpha": CONFIG["default_alpha"],
            "beta": CONFIG["default_beta"],
        },
    )
    opt_res.raise_for_status()
    optimization = parse_sse_complete(opt_res.text)

    recommendations = optimization["recommendations"]
    oneway = [r for r in recommendations if r["type"] == "MAKE_ONE_WAY"]
    widen = [r for r in recommendations if r["type"] == "WIDEN_ROAD"]
    oneway_ids = {r["edge_id"] for r in oneway}
    combined_actions = [r["action"] for r in oneway] + [
        r["action"] for r in widen if r["edge_id"] not in oneway_ids
    ]

    def evaluate(actions):
        payload = {
            "base_graph_id": GRAPH_ID,
            "demand_multiplier": DEMAND_MULTIPLIER,
            "modifications": actions,
            "config": CONFIG,
        }
        res = client.post("/api/interventions/evaluate", json=payload)
        res.raise_for_status()
        return res.json()

    oneway_report = evaluate([r["action"] for r in oneway])
    widen_report = evaluate([r["action"] for r in widen])
    combined_report = evaluate(combined_actions)

    summary = baseline["summary_metrics"]
    output = {
        "generated_by": "scripts/reproduce_poc.py",
        "conditions": {
            "graph_id": GRAPH_ID,
            "graph_name": graph["name"],
            "nodes": len(graph["nodes"]),
            "directed_links": len(graph["edges"]),
            "od_corridors": len(demand["demands"]),
            "baseline_demand_vph": total_demand_vph,
            "demand_multiplier": DEMAND_MULTIPLIER,
            "simulated_demand_vph": total_demand_vph * DEMAND_MULTIPLIER,
            "config": CONFIG,
            "optimizer_candidates_evaluated": optimization["total_candidates_evaluated"],
            "optimizer_min_savings_pct": 0.5,
            "converged_at_30_iterations": summary["converged"],
        },
        "baseline": {
            "avg_travel_time_mins": summary["avg_travel_time_mins"],
            "avg_network_speed_kmh": summary["avg_network_speed_kmh"],
            "total_travel_time_hours": summary["total_travel_time_hours"],
            "severely_congested_edges_count": summary["severely_congested_edges_count"],
            "iterations_run": summary["iterations_run"],
        },
        "optimizer": {
            "recommendations_count": len(recommendations),
            "oneway_recommendations": len(oneway),
            "widening_recommendations": len(widen),
            "projected_overall_improvement_pct": optimization["projected_overall_improvement_pct"],
            "top_recommendations": [
                {
                    "rank": r["rank"],
                    "type": r["type"],
                    "edge_id": r["edge_id"],
                    "edge_name": r["edge_name"],
                    "reduction_pct": r["travel_time_reduction_pct"],
                    "avg_travel_time_after_mins": r["avg_travel_time_after_mins"],
                }
                for r in recommendations[:5]
            ],
        },
        "scenarios": {
            "one_way_only": scenario_summary(oneway_report),
            "widenings_only": scenario_summary(widen_report),
            "combined": scenario_summary(combined_report),
        },
        "limitations": [
            "Static deterministic user equilibrium; OD demand is synthetic (gravity/hub model), not calibrated to field counts.",
            "BPR alpha=0.15, beta=4.0 and IRC:106 road-class capacity heuristics are defaults, not surveyed values.",
            "Results are congestion/travel-time proxies, not crash counts; field validation is required.",
            "One-way conversions can shift flow to parallel streets (widen-only scenario shows 295 -> 300 congested links) and need a safety audit.",
            "Demo configuration is capped at 30 MSA iterations; convergence flag was false at 30 iterations.",
        ],
    }

    out_path = os.path.join(ROOT, "data", "processed", "poc_results.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(output, fh, indent=2)

    b = output["baseline"]
    s = output["scenarios"]
    print("UrbanFlow PoC — Kochi arterial network, 200% demand")
    print(f"Network: {output['conditions']['nodes']} nodes / {output['conditions']['directed_links']} links")
    print(f"Baseline: {b['avg_travel_time_mins']:.1f} min | {b['avg_network_speed_kmh']:.1f} km/h | {b['severely_congested_edges_count']} congested links")
    print(f"Optimizer: {output['optimizer']['recommendations_count']} recommendations "
          f"({output['optimizer']['oneway_recommendations']} one-way, {output['optimizer']['widening_recommendations']} widening)")
    print(f"One-way only: {s['one_way_only']['avg_travel_time_mins']:.1f} min ({s['one_way_only']['change_pct']:.1f}%)")
    print(f"Widening only: {s['widenings_only']['avg_travel_time_mins']:.1f} min ({s['widenings_only']['change_pct']:.1f}%)")
    print(f"Combined: {s['combined']['avg_travel_time_mins']:.1f} min ({s['combined']['change_pct']:.1f}%)")
    print(f"Saved: {out_path} ({time.time() - started:.1f}s)")


if __name__ == "__main__":
    main()
