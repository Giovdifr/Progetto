import pickle
nome_file = "benchmark_graphs.pkl"

with open(nome_file, 'rb') as f:
    grafi_salvati = pickle.load(f)

# Stampa grafi salvati (le chiavi del dizionario)
print("I grafi salvati nel file sono:")
for chiave in grafi_salvati.keys():
    print(f"- Nodi: {chiave[0]}, Tipo: {chiave[1]}")

