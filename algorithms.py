import heapq
import math
import random

# --- DIJKSTRA STANDARD ---
def dijkstra(n, adj, start_node):
    nodes_expanded = 0
    edges_relaxed = 0
    distances = [float('inf')] * n
    distances[start_node] = 0
    pq = [(0, start_node)]
    
    while pq:
        current_dist, u = heapq.heappop(pq)
        nodes_expanded += 1
        
        if current_dist > distances[u]: continue
        
        for v, weight in adj[u]:
            if distances[u] + weight < distances[v]:
                distances[v] = distances[u] + weight
                edges_relaxed += 1
                heapq.heappush(pq, (distances[v], v))
                
    return distances, nodes_expanded, edges_relaxed

# --- A* (Distanza Euclidea) ---
def a_star(n, adj, start_node, target_node, coords):
    tx, ty = coords[target_node]
    nodes_expanded = 0
    edges_relaxed = 0
    distances = [float('inf')] * n
    distances[start_node] = 0
    
    # Calcolo h(start) con distanza euclidea
    h_start = math.sqrt((coords[start_node][0] - tx)**2 + (coords[start_node][1] - ty)**2)
    pq = [(h_start, start_node)]
    
    while pq:
        curr_f, u = heapq.heappop(pq)
        nodes_expanded += 1
        
        if u == target_node: break
        
        # Calcolo h(u) al volo per il check f_score
        h_u = math.sqrt((coords[u][0] - tx)**2 + (coords[u][1] - ty)**2)
        if curr_f > distances[u] + h_u: continue
        
        for v, weight in adj[u]:
            new_g = distances[u] + weight
            if new_g < distances[v]:
                distances[v] = new_g
                edges_relaxed += 1
                h_v = math.sqrt((coords[v][0] - tx)**2 + (coords[v][1] - ty)**2)
                heapq.heappush(pq, (new_g + h_v, v))
                
    return distances, nodes_expanded, edges_relaxed

# --- BELLMAN-FORD (Ottimizzato Early Exit) ---
def bellman_ford(n, adj, start_node):
    nodes_expanded = 0 # In BF contiamo le iterazioni esterne come "passate"
    edges_relaxed = 0
    distances = [float('inf')] * n
    distances[start_node] = 0
    edges = [(u, v, w) for u in range(n) for v, w in adj[u]]
    
    for _ in range(n - 1):
        nodes_expanded += 1 # Ogni passata completa sugli archi
        any_change = False
        for u, v, w in edges:
            if distances[u] != float('inf') and distances[u] + w < distances[v]:
                distances[v] = distances[u] + w
                edges_relaxed += 1
                any_change = True
        if not any_change: break
        
    return distances, nodes_expanded, edges_relaxed

# --- FASE OFFLINE: PRECOMPUTE LANDMARKS (Per ALT A*) ---
def precompute_landmarks(n, adj, num_landmarks=3):
    landmarks = random.sample(range(n), min(num_landmarks, n))
    L_dists = []
    for L in landmarks:
        dists, _, _ = dijkstra(n, adj, L)
        L_dists.append(dists)
    return L_dists

# --- FASE ONLINE: ALT A* (Per grafi non spaziali) ---
def alt_a_star(n, adj, start_node, target_node, L_dists):
    nodes_expanded = 0
    edges_relaxed = 0
    distances = [float('inf')] * n
    distances[start_node] = 0
    
    def calc_h(u):
        if u == target_node: return 0
        max_h = 0
        for dists in L_dists:
            h = abs(dists[u] - dists[target_node])
            if h > max_h: max_h = h
        return max_h
        
    h_start = calc_h(start_node)
    pq = [(h_start, start_node)]
    
    while pq:
        curr_f, u = heapq.heappop(pq)
        nodes_expanded += 1
        if u == target_node: break
        
        if curr_f > distances[u] + calc_h(u): continue
        
        for v, weight in adj[u]:
            new_g = distances[u] + weight
            if new_g < distances[v]:
                distances[v] = new_g
                edges_relaxed += 1
                heapq.heappush(pq, (new_g + calc_h(v), v))
                
    return distances, nodes_expanded, edges_relaxed