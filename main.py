# main.py
# Menu principal amélioré : possibilité d'enregistrer la trace complète dans un fichier

import sys
import io
from generator import generate_transport_problem, generate_many
from transport import TransportProblem
import time

def save_trace(pb, filename):
    """Exécute NO/BH/Marche-pied et sauvegarde la trace complète dans filename."""
    buf = io.StringIO()
    old_stdout = sys.stdout
    try:
        sys.stdout = buf
        buf.write("=== TRACE COMPLETE DU PROBLÈME ===\n\n")
        buf.write("-> Matrice des coûts :\n")
        pb.display_matrix(pb.costs, "Matrice des Coûts", True, silent=False)

        buf.write("\n--- Nord-Ouest ---\n")
        pb.solve_north_west(silent=False)

        pb2 = TransportProblem(data=(pb.n, pb.m, pb.costs, pb.supply, pb.demand))
        buf.write("\n--- Balas-Hammer ---\n")
        pb2.solve_balas_hammer(silent=False)

        buf.write("\n--- Marche-Pied sur la proposition NO ---\n")
        if sum(sum(row) for row in pb.transport_matrix) == 0:
            pb.solve_north_west(silent=False)
        pb.optimize_stepping_stone(silent=False)

    finally:
        sys.stdout = old_stdout

    with open(filename, "w", encoding="utf-8") as f:
        f.write(buf.getvalue())
    print(f"Trace sauvegardée dans '{filename}'")

def main():
    pb = None

    while True:
        print("\n" + "="*40)
        print("  PROJET RO - TRANSPORT (SM502)")
        print("="*40)
        print("1. Générer problème aléatoire (n*n)")
        print("2. Charger fichier .txt")
        print("3. Résoudre Nord-Ouest (NO)")
        print("4. Résoudre Balas-Hammer (BH)")
        print("5. Lancer Marche-Pied (Optimisation)")
        print("6. Sauvegarder trace complète (NO + BH + Marche-pied)")
        print("7. Générer plusieurs fichiers aléatoires (utile pour rendu)")
        print("8. Quitter")

        choix = input("Choix : ").strip()

        if choix == "1":
            try:
                n = int(input("Taille n : "))
                fname = input("Nom fichier (enter pour random_pb.txt) : ").strip() or "random_pb.txt"
                generate_transport_problem(n, filename=fname)
                pb = TransportProblem(fname)
                pb.display_matrix(pb.costs, "Matrice des Coûts", True)
            except ValueError:
                print("Erreur de saisie.")

        elif choix == "2":
            fname = input("Nom du fichier : ").strip()
            pb = TransportProblem(fname)
            if pb.n > 0:
                pb.display_matrix(pb.costs, "Matrice des Coûts", True)

        elif choix == "3":
            if pb:
                start = time.time()
                pb.solve_north_west()
                print(f"Temps NO: {time.time()-start:.5f}s")
            else:
                print("Chargez un problème d'abord !")

        elif choix == "4":
            if pb:
                start = time.time()
                pb.solve_balas_hammer()
                print(f"Temps BH: {time.time()-start:.5f}s")
            else:
                print("Chargez un problème d'abord !")

        elif choix == "5":
            if pb:
                total = sum(sum(row) for row in pb.transport_matrix)
                if total == 0:
                    print("Attention: Aucune solution initiale. Lancement Nord-Ouest auto.")
                    pb.solve_north_west()
                start = time.time()
                pb.optimize_stepping_stone()
                print(f"Temps Optimisation: {time.time()-start:.5f}s")
            else:
                print("Chargez un problème d'abord !")

        elif choix == "6":
            if pb:
                fname = input("Nom du fichier trace (ex: trace1.txt) : ").strip() or "trace.txt"
                save_trace(pb, fname)
            else:
                print("Chargez un problème d'abord !")

        elif choix == "7":
            try:
                howmany = int(input("Combien de fichiers à générer ? "))
                n = int(input("Taille n pour chaque fichier : "))
                base = input("Nom de base (ex: pb) : ").strip() or "pb"
                generate_many(howmany, n, base)
            except ValueError:
                print("Entrées invalides.")

        elif choix == "8":
            print("Au revoir.")
            break

if __name__ == "__main__":
    main()