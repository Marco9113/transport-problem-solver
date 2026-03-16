# etude_complexite.py
# Étude de complexité : génère problèmes aléatoires et mesure NO/BH + optimisation

import time
import random
import csv
from transport import TransportProblem

SIZES_TO_TEST = [10, 40, 100, 400, 1000, 4000, 10000]

ITERATIONS = 100

def generate_data_in_memory(n):
    """Génère les données sans écrire sur le disque (équilibrées)."""
    costs = [[random.randint(1, 100) for _ in range(n)] for _ in range(n)]
    temp = [[random.randint(1, 100) for _ in range(n)] for _ in range(n)]
    supply = [sum(temp[i]) for i in range(n)]
    demand = [sum(temp[i][j] for i in range(n)) for j in range(n)]
    return (n, n, costs, supply, demand)

def run_study():
    print("=== Lancement de l'Étude de Complexité ===")
    results = []

    for n in SIZES_TO_TEST:
        print(f"\nTraitement taille N={n} ({ITERATIONS} itérations)...")
        times_n = []

        for i in range(ITERATIONS):
            if i % 10 == 0:
                print(f"  Iter {i}/{ITERATIONS}...", end="\r")

            data = generate_data_in_memory(n)

            # ---- Temps Nord-Ouest ----
            pb_no = TransportProblem(data=data)
            t0 = time.time()
            pb_no.solve_north_west(silent=True)
            t1 = time.time()
            theta_no = t1 - t0

            t2 = time.time()
            pb_no.optimize_stepping_stone(silent=True)
            t3 = time.time()
            t_no = t3 - t2

            # ---- Temps Balas-Hammer ----
            pb_bh = TransportProblem(data=data)

            t4 = time.time()
            pb_bh.solve_balas_hammer(silent=True)
            t5 = time.time()
            theta_bh = t5 - t4

            # ---- Marche-pied BH ----
            t6 = time.time()
            pb_bh.optimize_stepping_stone(silent=True)
            t7 = time.time()
            t_bh = t7 - t6

            times_n.append({
                "theta_no": theta_no,
                "t_no": t_no,
                "theta_bh": theta_bh,
                "t_bh": t_bh,
                "total_no": theta_no + t_no,
                "total_bh": theta_bh + t_bh
            })

        # Maxima sur les 100 exécutions
        max_theta_no = max(t["theta_no"] for t in times_n)
        max_t_no = max(t["t_no"] for t in times_n)
        max_theta_bh = max(t["theta_bh"] for t in times_n)
        max_t_bh = max(t["t_bh"] for t in times_n)
        max_tot_no = max(t["total_no"] for t in times_n)
        max_tot_bh = max(t["total_bh"] for t in times_n)

        results.append([
            n,
            max_theta_no,
            max_t_no,
            max_theta_bh,
            max_t_bh,
            max_tot_no,
            max_tot_bh
        ])

        print(f"  -> Terminé. Max NO: {max_tot_no:.4f}s | Max BH: {max_tot_bh:.4f}s")

    # Sauvegarde CSV
    csv_file = "resultats_complexite.csv"
    with open(csv_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "Theta_NO", "t_NO", "Theta_BH", "t_BH", "Total_NO", "Total_BH"])
        writer.writerows(results)

    print(f"\nRésultats sauvegardés dans '{csv_file}'.")

if __name__ == "__main__":
    run_study()
