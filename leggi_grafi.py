import pickle
import os
import glob
from datetime import datetime
from collections import defaultdict

# Trova tutti i file nella directory saved_graphs
saved_files = glob.glob('saved_graphs/grafi_*.pkl')
if not saved_files:
    print("Errore: Nessun file trovato nella directory saved_graphs/")
    exit(1)

# Raggruppa i file per data
files_by_date = defaultdict(list)
for file in saved_files:
    # Estrai timestamp dal nome (formato: grafi_YYYYMMDD_HHMMSS.pkl)
    basename = os.path.basename(file)
    parts = basename.replace('grafi_', '').replace('.pkl', '').split('_')
    if len(parts) >= 2:
        data_str = parts[0]  # YYYYMMDD
        ora_str = parts[1]   # HHMMSS
        try:
            data_obj = datetime.strptime(data_str, '%Y%m%d')
            data_formattata = data_obj.strftime('%d/%m/%Y')
            files_by_date[data_formattata].append((file, ora_str))
        except:
            files_by_date['Formato sconosciuto'].append((file, ''))

# Stampa informazioni dettagliate sui grafi salvati
print("=" * 90)
print("INFORMAZIONI SUI GRAFI SALVATI - RAGGRUPPATI PER DATA DI GENERAZIONE")
print("=" * 90)

for data in sorted(files_by_date.keys(), reverse=True):
    print(f"\n📅 DATA: {data}")
    print("─" * 90)
    
    # Ordina i file per orario (più recente prima)
    for file_path, ora in sorted(files_by_date[data], key=lambda x: x[1], reverse=True):
        ora_formattata = f"{ora[:2]}:{ora[2:4]}:{ora[4:6]}" if len(ora) == 6 else ora
        print(f"\n  ⏰ Generazione delle ore: {ora_formattata}")
        print(f"  📂 File: {os.path.basename(file_path)}")
        
        with open(file_path, 'rb') as f:
            grafi_salvati = pickle.load(f)
        
        print(f"  📊 Totale grafi: {len(grafi_salvati)}\n")
        
        # Raggruppa per dimensione
        grafi_per_dimensione = defaultdict(list)
        for chiave in grafi_salvati.keys():
            num_nodi, tipo_grafo = chiave
            grafi_per_dimensione[num_nodi].append((tipo_grafo, grafi_salvati[chiave]))
        
        for dimensione in sorted(grafi_per_dimensione.keys()):
            print(f"    🔷 Dimensione {dimensione} nodi:")
            for tipo_grafo, (adj, num_archi, coords) in sorted(grafi_per_dimensione[dimensione]):
                num_nodi_effettivi = len(adj)
                densita = (2 * num_archi) / (num_nodi_effettivi * (num_nodi_effettivi - 1)) if num_nodi_effettivi > 1 else 0
                
                gradi = [len(neighbors) for neighbors in adj]
                grado_medio = sum(gradi) / num_nodi_effettivi if num_nodi_effettivi > 0 else 0
                grado_min = min(gradi) if gradi else 0
                grado_max = max(gradi) if gradi else 0
                
                print(f"       • {tipo_grafo:12} → Archi: {num_archi:6} | Densità: {densita:.6f} | "
                      f"Grado medio: {grado_medio:6.2f} | Min/Max: {grado_min}/{grado_max}")
            print()
        
        print("  " + "─" * 86)

