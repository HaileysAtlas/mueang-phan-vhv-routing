"""Sequence the lp_solve assignment into round-trip routes.

For each volunteer, every visiting order of the assigned patients is tried
(at most 5 patients -> at most 120 orders), and the shortest round trip
home -> patients -> home is kept, using network distances.

Usage (from the repository root):
    python scripts/compute_route_lengths.py

Inputs:
    data/distance_matrices/volunteer_to_patient_m.csv
    data/distance_matrices/patient_to_patient_m.csv
    exact_workflow/lp_solve_solution.csv
Output:
    results/exact_workflow_routes.csv
"""
import csv
import itertools
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(path):
    with open(ROOT / path, newline="") as f:
        return list(csv.DictReader(f))


vp = {(r["volunteer"], r["patient"]): float(r["distance_m"])
      for r in read("data/distance_matrices/volunteer_to_patient_m.csv")}
pp = {(r["from_patient"], r["to_patient"]): float(r["distance_m"])
      for r in read("data/distance_matrices/patient_to_patient_m.csv")}

assigned = defaultdict(list)
for r in read("exact_workflow/lp_solve_solution.csv"):
    assigned[r["volunteer"]].append(r["patient"])


def route_length(volunteer, order):
    # Network distances are symmetric, so patient -> home uses the home -> patient value.
    legs = sum(pp[(order[i], order[i + 1])] for i in range(len(order) - 1))
    return vp[(volunteer, order[0])] + legs + vp[(volunteer, order[-1])]


rows, total_assignment, total_routes = [], 0.0, 0.0
for volunteer in sorted(assigned, key=lambda v: int(v.split()[1])):
    patients = assigned[volunteer]
    one_way = sum(vp[(volunteer, p)] for p in patients)
    best = min(itertools.permutations(patients), key=lambda o: route_length(volunteer, o))
    length = route_length(volunteer, best)
    total_assignment += one_way
    total_routes += length
    rows.append([volunteer, " > ".join(best), round(one_way, 2), round(length, 2)])

out = ROOT / "results" / "exact_workflow_routes.csv"
out.parent.mkdir(exist_ok=True)
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["volunteer", "best_visit_order", "assignment_objective_m", "round_trip_route_m"])
    w.writerows(rows)
    w.writerow(["TOTAL", "", round(total_assignment, 2), round(total_routes, 2)])

print(f"Assignment objective (sum of home-to-patient distances): {total_assignment:,.2f} m")
print(f"Round-trip route length (best visiting order):          {total_routes:,.2f} m")
