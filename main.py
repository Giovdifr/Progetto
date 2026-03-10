import time
import random
import math
import statistics
import pickle
import os
from algorithms import dijkstra, a_star, bellman_ford, precompute_landmarks, alt_a_star

# --- GENERATORI ---
def gen_random(n, prob):
    adj = [[] for _ in range(n)]; m = 0
    for u in range(n):
        for v in range(u + 1, n):
            if random.random() < prob:
                w = random.randint(1, 10)
                adj[u].append((v, w)); adj[v].append((u, w)); m += 1
    return adj, m, None

def gen_grid(side):
    n = side * side; adj = [[] for _ in range(n)]; coords = []; m = 0
    for i in range(side):
        for j in range(side):
            u = i * side + j; coords.append((i, j))
            for di, dj in [(0, 1), (1, 0)]:
                ni, nj = i + di, j + dj
                if ni < side and nj < side:
                    v = ni * side + nj; w = random.randint(1, 5)
                    adj[u].append((v, w)); adj[v].append((u, w)); m += 1
    return adj, m, coords

def gen_scale_free(n, m_per_node=3):
    adj = [[] for _ in range(n)]
    m_total = 0
    repeated_nodes = [] 
    
    initial_nodes = max(m_per_node, 2)
    for i in range(initial_nodes):
        for j in range(i + 1, initial_nodes):
            w = random.randint(1, 10)
            adj[i].append((j, w)); adj[j].append((i, w))
            repeated_nodes.extend([i, j])
            m_total += 1
            
    for i in range(initial_nodes, n):
        targets = set()
        while len(targets) < m_per_node:
            targets.add(random.choice(repeated_nodes))
            
        for t in targets:
            w = random.randint(1, 10)
            adj[i].append((t, w)); adj[t].append((i, w))
            repeated_nodes.extend([i, t]) 
            m_total += 1
            
    return adj, m_total, None


def run_benchmarks():
    sizes = [500, 1000, 2000, 5000] 
    num_trials = 10
    
    # --- GESTIONE SALVATAGGIO/CARICAMENTO GRAFI MULTIPLI ---
    DIR_GRAFI = "saved_graphs"
    if not os.path.exists(DIR_GRAFI):
        os.makedirs(DIR_GRAFI) # Crea la cartella se non esiste
        
    grafi_salvati = {}
    
    print("\n" + "="*50)
    print(" BENCHMARK SHORTEST PATH ALGORITHMS")
    print("="*50)
    
    scelta = ""
    while scelta not in ['g', 'c']:
        scelta = input("Vuoi (G)enerare nuovi grafi o (C)aricare una simulazione passata? [g/c]: ").strip().lower()
        
    if scelta == 'c':
        # Trova tutti i file .pkl nella cartella
        files_disponibili = [f for f in os.listdir(DIR_GRAFI) if f.endswith('.pkl')]
        files_disponibili.sort(reverse=True) # Mostra i più recenti per primi
        
        if not files_disponibili:
            print(f"\n[!] Nessun file trovato nella cartella '{DIR_GRAFI}'.")
            print("[*] Procedo in automatico con la generazione di nuovi grafi...")
            scelta = 'g'
        else:
            print("\n[*] File di simulazione disponibili:")
            for idx, f_name in enumerate(files_disponibili):
                print(f"  {idx + 1}) {f_name}")
                
            scelta_idx = -1
            while scelta_idx < 1 or scelta_idx > len(files_disponibili):
                try:
                    risposta = input(f"\nSeleziona il numero del file da caricare (1-{len(files_disponibili)}): ")
                    scelta_idx = int(risposta)
                except ValueError:
                    pass
            
            file_scelto = os.path.join(DIR_GRAFI, files_disponibili[scelta_idx - 1])
            print(f"\n[*] Caricamento grafi dal file '{file_scelto}' in corso...")
            with open(file_scelto, 'rb') as f:
                grafi_salvati = pickle.load(f)
            print("[*] Grafi caricati con successo!\n")
            
    if scelta == 'g':
        # Generazione nome file univoco basato su data e ora
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        nuovo_file = os.path.join(DIR_GRAFI, f"grafi_{timestamp}.pkl")
        
        print("\n[*] Generazione nuovi grafi in corso (potrebbe richiedere qualche secondo)...")
        for n in sizes:
            grafi_salvati[(n, "Casuale")] = gen_random(n, 0.05)
            grafi_salvati[(n, "Griglia")] = gen_grid(int(math.sqrt(n)))
            grafi_salvati[(n, "Scale-Free")] = gen_scale_free(n, 3)
            
        with open(nuovo_file, 'wb') as f:
            pickle.dump(grafi_salvati, f)
        print(f"[*] Nuovi grafi generati e salvati con successo in '{nuovo_file}'.\n")


    # --- FASE DI ESECUZIONE E STAMPA ---
    W_LABEL = 12
    W_NODI = 6
    W_ARCHI = 7
    W_SUB = 39 
    
    h1 = f"{'':^{W_LABEL}} | {'':^{W_NODI}} | {'':^{W_ARCHI}} | {'Dijkstra':^{W_SUB}} | {'A* / ALT A*':^{W_SUB}} | {'Bellman-Ford':^{W_SUB}}"
    h2 = (f"{'Tipo Grafo':^{W_LABEL}} | {'Nodi':^{W_NODI}} | {'Archi':^{W_ARCHI}} | "
          f"{'Avg T(ms)':^9} {'Node Exp':^8} {'Edge Rel':^8} {'Std':^9} | "
          f"{'Avg T(ms)':^9} {'Node Exp':^8} {'Edge Rel':^8} {'Std':^9} | "
          f"{'Avg T(ms)':^9} {'Node Exp':^8} {'Edge Rel':^8} {'Std':^9}")
    
    print(h1)
    print(h2)
    print("-" * len(h2))

    for n in sizes:
        scenarios = [
            ("Casuale", grafi_salvati[(n, "Casuale")]),
            ("Griglia", grafi_salvati[(n, "Griglia")]),
            ("Scale-Free", grafi_salvati[(n, "Scale-Free")])
        ]

        for label, (adj, m, coords) in scenarios:
            n_eff = len(adj)
            results = {
                "Dijk": {"t": [], "n": [], "e": []},
                "A*":   {"t": [], "n": [], "e": []},
                "BF":   {"t": [], "n": [], "e": []}
            }

            # --- FASE OFFLINE: Preprocessing per ALT A* ---
            L_dists = None
            if not coords:
                L_dists = precompute_landmarks(n_eff, adj, 3)

            for _ in range(num_trials):
                # --- DIJKSTRA ---
                start_t = time.process_time()
                _, nodes, edges = dijkstra(n_eff, adj, 0)
                results["Dijk"]["t"].append((time.process_time() - start_t) * 1000)
                results["Dijk"]["n"].append(nodes)
                results["Dijk"]["e"].append(edges)
                
                # --- A* / ALT A* ---
                if coords:
                    start_t = time.process_time()
                    _, nodes, edges = a_star(n_eff, adj, 0, n_eff-1, coords)
                    results["A*"]["t"].append((time.process_time() - start_t) * 1000)
                    results["A*"]["n"].append(nodes)
                    results["A*"]["e"].append(edges)
                elif L_dists:
                    start_t = time.process_time()
                    _, nodes, edges = alt_a_star(n_eff, adj, 0, n_eff-1, L_dists)
                    results["A*"]["t"].append((time.process_time() - start_t) * 1000)
                    results["A*"]["n"].append(nodes)
                    results["A*"]["e"].append(edges)
                
                # --- BELLMAN-FORD ---
                start_t = time.process_time()
                _, nodes, edges = bellman_ford(n_eff, adj, 0)
                results["BF"]["t"].append((time.process_time() - start_t) * 1000)
                results["BF"]["n"].append(nodes)
                results["BF"]["e"].append(edges)

            # --- PREPARAZIONE RIGA OUTPUT ---
            row = f"{label:<{W_LABEL}} | {n_eff:^{W_NODI}} | {m:^{W_ARCHI}} | "
            
            for alg in ["Dijk", "A*", "BF"]:
                data = results[alg]
                if data["t"]:
                    avg_t = statistics.mean(data["t"])
                    avg_n = statistics.mean(data["n"])
                    avg_e = statistics.mean(data["e"])
                    std_t = statistics.stdev(data["t"]) if len(data["t"]) > 1 else 0.0
                    row += f"{avg_t:^9.5f} {avg_n:^8.0f} {avg_e:^8.0f} {std_t:^9.5f} | "
                else:
                    row += f"{'N/A':^9} {'N/A':^8} {'N/A':^8} {'N/A':^9} | "
            
            print(row)
        print("-" * len(h2))

if __name__ == "__main__":
    run_benchmarks()