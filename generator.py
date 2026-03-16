# generator.py
# Générateur de fichiers problèmes (format demandé)

import random

def generate_transport_problem(n, filename="random_pb.txt"):
    """Génère un fichier problème au format strict demandé."""
    costs = [[random.randint(1, 100) for _ in range(n)] for _ in range(n)]
    temp = [[random.randint(1, 100) for _ in range(n)] for _ in range(n)]

    supply = [sum(temp[i]) for i in range(n)]
    demand = [sum(temp[i][j] for i in range(n)) for j in range(n)]

    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"{n}\n{n}\n")
        for i in range(n):
            for j in range(n):
                f.write(f"{costs[i][j]}\n")
            f.write(f"{supply[i]}\n")
        f.write(" ".join(map(str, demand)))
    print(f"Fichier '{filename}' généré (Taille {n}x{n}).")

def generate_many(k, n, base_name="pb"):
    """Génère k fichiers pb1.txt, pb2.txt, ..."""
    for t in range(1, k+1):
        fname = f"{base_name}{t}.txt"
        generate_transport_problem(n, filename=fname)

if __name__ == "__main__":
    generate_transport_problem(5)
