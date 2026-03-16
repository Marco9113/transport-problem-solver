# etude_complexite_nuage.py
# Étude de complexité : génère problèmes aléatoires et mesure NO/BH + optimisation et trace les nuages de points.

import time
import random
import multiprocessing
import matplotlib.pyplot as plt
from transport import TransportProblem

SIZES_TO_TEST = [10, 40, 100, 200, 400] 
ITERATIONS = 100

def generate_data_in_memory(n):

    random.seed() 
    costs = [[random.randint(1, 100) for _ in range(n)] for _ in range(n)]
    temp = [[random.randint(1, 100) for _ in range(n)] for _ in range(n)]
    supply = [sum(temp[i]) for i in range(n)]
    demand = [sum(temp[i][j] for i in range(n)) for j in range(n)]
    return (n, n, costs, supply, demand)

def process_one_instance(n):

    data = generate_data_in_memory(n)

    pb_no = TransportProblem(data=data)
    
    t0 = time.time()
    pb_no.solve_north_west(silent=True)
    theta_no = time.time() - t0

    t2 = time.time()
    pb_no.optimize_stepping_stone(silent=True)
    t_no = time.time() - t2

    pb_bh = TransportProblem(data=data)

    t4 = time.time()
    pb_bh.solve_balas_hammer(silent=True)
    theta_bh = time.time() - t4

    t6 = time.time()
    pb_bh.optimize_stepping_stone(silent=True)
    t_bh = time.time() - t6

    return {
        'n': n,
        'theta_no': theta_no,
        't_no': t_no,
        'total_no': theta_no + t_no,
        'theta_bh': theta_bh,
        't_bh': t_bh,
        'total_bh': theta_bh + t_bh
    }

def run_study_parallel():
    print(f"=== Lancement de l'Étude (Parallèle sur {multiprocessing.cpu_count()} cœurs) ===")
    
    tasks = []
    for n in SIZES_TO_TEST:
        tasks.extend([n] * ITERATIONS)
    
    total_tasks = len(tasks)
    
    data_points = {
        'n': [], 'theta_no': [], 'theta_bh': [],
        't_no': [], 't_bh': [], 'total_no': [], 'total_bh': []
    }

    with multiprocessing.Pool() as pool:
        results_iterator = pool.imap_unordered(process_one_instance, tasks)
        
        start_time = time.time()
        
        for i, res in enumerate(results_iterator):
            if i % 10 == 0 or i == total_tasks - 1:
                elapsed = time.time() - start_time
                print(f"  Progression : {i+1}/{total_tasks} calculs terminés ({elapsed:.1f}s)", end="\r")
            
            # Stockage des résultats
            for key in data_points:
                data_points[key].append(res[key])

    print(f"\n\nTerminé en {time.time() - start_time:.2f} secondes.")
    print("Génération des graphiques...")
    plot_results(data_points)

def plot_results(data):
    fig, axs = plt.subplots(3, 2, figsize=(12, 15))
    fig.suptitle('Étude de Complexité : Nuages de points', fontsize=16)

    scatter_args = {'c': 'blue', 'alpha': 0.5, 's': 10, 'edgecolors': 'none'}
    X = data['n']

    axs[0, 0].scatter(X, data['theta_no'], **scatter_args)
    axs[0, 0].set_title(r'$\theta_{NO}(n)$ : Init Nord-Ouest')
    axs[0, 0].set_ylabel('Temps (s)')
    axs[0, 0].grid(True, linestyle='--', alpha=0.6)

    axs[0, 1].scatter(X, data['theta_bh'], **scatter_args)
    axs[0, 1].set_title(r'$\theta_{BH}(n)$ : Init Balas-Hammer')
    axs[0, 1].grid(True, linestyle='--', alpha=0.6)

    axs[1, 0].scatter(X, data['t_no'], **scatter_args)
    axs[1, 0].set_title(r'$t_{NO}(n)$ : Optimisation après NO')
    axs[1, 0].set_ylabel('Temps (s)')
    axs[1, 0].grid(True, linestyle='--', alpha=0.6)

    axs[1, 1].scatter(X, data['t_bh'], **scatter_args)
    axs[1, 1].set_title(r'$t_{BH}(n)$ : Optimisation après BH')
    axs[1, 1].grid(True, linestyle='--', alpha=0.6)

    axs[2, 0].scatter(X, data['total_no'], c='red', alpha=0.5, s=10)
    axs[2, 0].set_title(r'Total Nord-Ouest')
    axs[2, 0].set_xlabel('Taille n')
    axs[2, 0].set_ylabel('Temps (s)')
    axs[2, 0].grid(True, linestyle='--', alpha=0.6)

    axs[2, 1].scatter(X, data['total_bh'], c='red', alpha=0.5, s=10)
    axs[2, 1].set_title(r'Total Balas-Hammer')
    axs[2, 1].set_xlabel('Taille n')
    axs[2, 1].grid(True, linestyle='--', alpha=0.6)

    for ax in axs.flat:
        ax.set_xscale('log') 

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plt.show()

if __name__ == "__main__":
    run_study_parallel()