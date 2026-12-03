# Volunteer Home-Visit Routing in Mueang Phan Subdistrict, Thailand

Data, models, and scripts for the manuscript:

> *A Comparison of Optimal and Heuristic GIS-Based Vehicle Routing Procedures: Rural Healthcare Delivery in Thailand.* World Medical & Health Policy (under review).

The study compares two ways of routing 20 Village Health Volunteers to 100 patients in Mueang Phan Subdistrict, Chiang Rai Province, with each volunteer serving at most five patients and every route starting and ending at the volunteer's home:

1. **Heuristic:** the ArcGIS Pro Network Analyst Vehicle Routing Problem (VRP) solver.
2. **Exact workflow:** an integer program solved in [lp_solve](https://lpsolve.sourceforge.net/5.5/) assigns patients to volunteers, and each volunteer's route is then ordered by trying every possible visiting order (at most 5! = 120 per volunteer).

| Method | Total network distance |
|---|---|
| Exact workflow (lp_solve assignment + route sequencing) | 62,657.28 m |
| ArcGIS Pro VRP heuristic | 79,661.80 m |

## Privacy

**All patient and volunteer locations in this repository are synthetic.** They were randomized to protect the privacy of real patients and volunteers while preserving their general spatial distribution. No real locations are included.

## Repository contents

```
data/
  locations/
    volunteers.csv              20 volunteer homes (depots)
    patients.csv                100 patient locations
    volunteers.*                volunteer homes as an ArcGIS depots shapefile
    patients_arcgis_orders.*    patients as an ArcGIS orders shapefile (includes solver output fields)
  network/
    roads.*                     road network used for all network distances
  distance_matrices/
    volunteer_to_patient_m.csv  network distance (m) from each volunteer home to each patient
    patient_to_patient_m.csv    network distance (m) between every pair of patients
exact_workflow/
  assignment_model.lp           lp_solve model (assignment stage)
  lp_solve_solution.csv         volunteer-patient assignment returned by lp_solve
arcgis_heuristic/
  routes.*                      routes produced by the ArcGIS Pro VRP solver
  routes_summary.csv            distance, travel time, and cost settings for each route
scripts/
  compute_route_lengths.py      orders each volunteer's patients into the shortest round trip
results/
  exact_workflow_routes.csv     best visiting order and route length for each volunteer
```

Coordinates in the shapefiles and in the `x_web_mercator` / `y_web_mercator` columns use WGS 1984 Web Mercator (EPSG:3857). The `lon` / `lat` columns are WGS 1984 geographic coordinates (EPSG:4326). Volunteer IDs in the data run 1, 2, 4, 6–14, 16, 17 and 19–24; the manuscript's Table 1 numbers them 1–20 in the same order.

## Reproducing the exact workflow

**Stage 1: assignment.** The model in `exact_workflow/assignment_model.lp` minimizes the total network distance from each volunteer's home to each assigned patient, subject to each patient being assigned to exactly one volunteer and each volunteer receiving at most five patients:

```
lp_solve -S4 exact_workflow/assignment_model.lp
```

The objective value is 58,691.71 m. This is the sum of one-way home-to-patient distances, not a route length. The resulting assignment is saved in `exact_workflow/lp_solve_solution.csv`.

**Stage 2: route sequencing.** With Python 3 (standard library only), run from the repository root:

```
python scripts/compute_route_lengths.py
```

This tries every visiting order for each volunteer's assigned patients, keeps the shortest round trip, and writes `results/exact_workflow_routes.csv`. The total is 62,657.28 m.

Because the two stages are solved separately, the result is a feasible solution to the full multi-depot VRP rather than a guaranteed optimum of it. Its total route length is therefore an upper bound on the optimal solution.

## ArcGIS Pro heuristic

The routes in `arcgis_heuristic/` were produced with the ArcGIS Pro Network Analyst VRP solver. Each route starts and ends at the volunteer's home and is limited to five orders, with no service times, time windows, or maximum route duration. The route cost settings are recorded in `routes_summary.csv`.

## Software

- ArcGIS Pro, Network Analyst extension (heuristic VRP)
- lp_solve 5.5 (Berkelaar, Eikland, & Notebaert)
- QGIS (mapping)
- Python 3 (route sequencing)
