import csv, math, random

data_tuples = []  # we will have tuples of (wilaya, x_km, y_km)
edges = []
wilaya = [
    "Algiers",
    "Oran",
    "Constantine",
    "Annaba",
    "Blida",
    "Batna",
    "Sétif",
    "Béjaïa",
    "Tlemcen",
    "Sidi Bel Abbès",
    "Jijel",
    "Skikda",
    "Tizi Ouzou",
    "Biskra",
    "Mostaganem",
    "Chlef",
    "Bordj Bou Arréridj",
    "Mascara",
    "El Oued",
    "Médéa"
]
CARD = 20

RAND_SEARCH_ITERATION = 50000

def csv_to_list(csv_file):
    with open('algeria_20_cities_xy.csv', 'r', newline='' , encoding='utf-8') as csvfile:
        csv_reader = csv.reader(csvfile)
        next(csv_reader)
        for row in csv_reader:
            wilaya_name = row[0]
            x_km = float(row[3])
            y_km = float(row[4])
            data_tuples.append((wilaya_name, x_km, y_km))

def euclidian_distance(tuple1, tuple2):
    return math.sqrt((tuple1[1] - tuple2[1])**2 + (tuple1[2] - tuple2[2])**2)

def create_edges(data_tuples):
    for i in range(len(data_tuples)):
        for j in range(i + 1, len(data_tuples)):
            city1 = data_tuples[i]
            city2 = data_tuples[j]
            distance = euclidian_distance(city1, city2)
            edges.append((city1[0], city2[0], distance))

def generate_cycle_edges(list_wilayas, edges):
    # back propagate
    cycle_edges = []
    # Since we have Algiers at both start and end, loop through all consecutive pairs
    for i in range(len(list_wilayas)):
        start = list_wilayas[i]
        end = list_wilayas[(i + 1) % len(list_wilayas)]
        found = False
        for edge in edges:
            if (edge[0] == start and edge[1] == end) or (edge[0] == end and edge[1] == start):  # since our graph is not directed
                cycle_edges.append(edge)
                found = True
                break
    return cycle_edges

def swap_counter(opt_k, card):
    # card means the cardinality of the set of wilayas
    if opt_k == 2 or opt_k == 3:
        return int((card / opt_k) * math.comb(card - opt_k - 1, opt_k - 1))
    # we wont go for higher k orders since they are computationally expensive and require  some special optimization techniques

def cost(list_edges):
    total_cost = 0
    for tuple in list_edges:
        total_cost = total_cost + tuple[2]
    return total_cost

def randomnized_search(data_tuples, wilaya, num_iterations=RAND_SEARCH_ITERATION):
    iterations_passed = 0
    # Keep Algiers at start and end, shuffle the middle cities (indices 1 to 19)
    best_cycle = [wilaya[0]] + wilaya[1:]
    best_cost = cost(generate_cycle_edges(best_cycle, edges))
    
    while iterations_passed < num_iterations:
        # Keep Algiers at start and end, shuffle only the middle cities
        cycle = [wilaya[0]] + random.sample(wilaya[1:], len(wilaya) - 1)
        cycle_cost = cost(generate_cycle_edges(cycle, edges))
        if cycle_cost < best_cost:
            best_cost = cycle_cost
            best_cycle = cycle
        iterations_passed += 1
    print(f"Optimized Hamilton Cycle found : {best_cycle} to Algiers | Cost = {best_cost}")

def generate_candidate(edge, list_edges, opt_k):
    candidates = []
    if opt_k == 2:
        # find edges that share no vertices with the given edge
        for other_edge in list_edges:
            if (edge[0] != other_edge[0] and edge[0] != other_edge[1] and 
                edge[1] != other_edge[0] and edge[1] != other_edge[1]):
                candidates.append(other_edge)
    
    if opt_k == 3:
        # recursively build on opt_k=2
        candidates_2 = generate_candidate(edge, list_edges, 2)
        for cand in candidates_2:
            # find candidates of each candidate
            sub_candidates = generate_candidate(cand, list_edges, 2)
            for sub_cand in sub_candidates:
                # ensure no vertex overlap with original edge and not already in list
                if (sub_cand[0] != edge[0] and sub_cand[0] != edge[1] and
                    sub_cand[1] != edge[0] and sub_cand[1] != edge[1] and
                    sub_cand not in candidates):
                    candidates.append(sub_cand)
    
    return candidates
def lookup_value(start , end , edges): # this funtion will return a distance value if you give it start and end
    for edge in edges:
        if (edge[0] == start and edge[1] == end) or (edge[0] == end and edge[1] == start):
            return edge[2]
        
def swap_edges(edge1, edge2, edges):
    # for 2-opt: remove edge1 and edge2, add two new edges crossing them
    # since graph is undirected, we just reconnect: edge1[0] to edge2[0], edge1[1] to edge2[1]
    new_edge1 = (edge1[0], edge2[0], lookup_value(edge1[0], edge2[0], edges))
    new_edge2 = (edge1[1], edge2[1], lookup_value(edge1[1], edge2[1], edges))
    return new_edge1, new_edge2

def reverse_edges(edge1, edge2, list_edges, edges):
    # convert edges to city sequence
    city_sequence = [list_edges[0][0]]
    for edge in list_edges:
        if edge[0] == city_sequence[-1]:
            city_sequence.append(edge[1])
        else:
            city_sequence.append(edge[0])
    
    # find positions of the two edges
    i1 = list_edges.index(edge1)
    i2 = list_edges.index(edge2)
    
    # make sure i1 comes before i2
    if i1 > i2:
        i1, i2 = i2, i1
    
    # reverse the segment between them
    reversed_sequence = (city_sequence[:i1+1] + 
                        city_sequence[i1+1:i2+1][::-1] + 
                        city_sequence[i2+1:])
    
    # convert back to edges (remove last city since it's duplicate of first)
    new_edges = generate_cycle_edges(reversed_sequence[:-1], edges)
    return new_edges

def local_search(data_tuples, wilaya, edges, num_iterations, opt_k=2):
    current_cycle = [wilaya[0]] + wilaya[1:]
    current_edges = generate_cycle_edges(current_cycle, edges)
    best_edges = current_edges.copy()
    best_cost = cost(current_edges)
    
    reversed_pairs = []
    iterations = 0

    while iterations < num_iterations:
        improvement = False
        
        for edge in current_edges[:]:
            candidates = generate_candidate(edge, current_edges, opt_k)
            
            for cand in candidates:
                # skip if we already tried this pair
                if (edge, cand) in reversed_pairs or (cand, edge) in reversed_pairs:
                    continue
                
                # try reversing the segment between these edges
                temp_edges = reverse_edges(edge, cand, current_edges, edges)
                reversed_pairs.append((edge, cand))
                new_cost = cost(temp_edges)
                
                # if it's better, keep it
                if new_cost < best_cost:
                    best_cost = new_cost
                    current_edges = temp_edges
                    best_edges = temp_edges.copy()
                    improvement = True
                    break
            
            if improvement:
                break
        
        if not improvement:
            break  # no more improvements found
        
        iterations += 1
    
    # build the city sequence from edges
    best_cycle = [best_edges[0][0]]
    for edge in best_edges:
        if edge[0] == best_cycle[-1]:
            best_cycle.append(edge[1])
        else:
            best_cycle.append(edge[0])
    
    print(f"Optimized Hamilton Cycle found: {best_cycle} | Cost = {best_cost}")
    return best_cycle, best_cost

csv_to_list('algeria_20_cities_xy.csv')
create_edges(data_tuples)
local_search(data_tuples, wilaya, edges, num_iterations=1000, opt_k=3)

#randomnized_search(data_tuples, wilaya, RAND_SEARCH_ITERATION)
