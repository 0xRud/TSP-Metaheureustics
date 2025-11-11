import csv, math, random

data_tuples = []  # we will have tuples of (wilaya, x_km, y_km)
edges = [] # this will be the list of all possible edges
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
RAND_SEARCH_ITERATION = 50000

def csv_to_list(csv_file):
    with open('algeria_20_cities_xy.csv', 'r', newline='' , encoding='utf-8') as csvfile:
        # in case i dont use utf8 encoding , i encountered some problems with edge generation , which led to wrong results
        # for example bejaia was named B@ja↓a in on of the end points of edges 
        # the computer will see an edge containing bejaia as an endpoint to be non existent hence its value is set to 0
        csv_reader = csv.reader(csvfile)
        next(csv_reader)
        for row in csv_reader:
            wilaya_name = row[0]
            x_km = float(row[3])
            y_km = float(row[4])
            data_tuples.append((wilaya_name, x_km, y_km))

def euclidian_distance(tuple1, tuple2):
    return math.sqrt((tuple1[1] - tuple2[1])**2 + (tuple1[2] - tuple2[2])**2) # (x-x') (y-y')

def create_edges(data_tuples):
    for i in range(len(data_tuples)):
        for j in range(i + 1, len(data_tuples)):
            w1 = data_tuples[i] # w1 means wilaya 1
            w2 = data_tuples[j]
            distance = euclidian_distance(w1, w2)
            edges.append((w1[0], w2[0], distance))
            edges.append((w2[0], w1[0], distance))
            # why are we generating the edges in both sides ? that is because hamiltonian cyclces must be directed graphs in general case
            # so later on , we will use on of the sides only

def generate_cycle_edges(list_wilayas, edges):
    cycle_edges = []
    # Since we have Algiers at both start and end, loop through all consecutive pairs
    for i in range(len(list_wilayas)-1):
        start = list_wilayas[i]
        end = list_wilayas[i + 1] # the module trick 
        found = False
        for edge in edges:
            if (edge[0] == start and edge[1] == end):
                cycle_edges.append(edge)
                found = True
                break
            
    # dont forget to connect the list of wilayas to algiers back
    start = list_wilayas[-1]
    end = list_wilayas[0]
    found = False
    for edge in edges:
        if (edge[0] == start and edge[1] == end):
            cycle_edges.append(edge)
            found = True
            break

    return cycle_edges

def cost(list_edges):
    total_cost = 0
    for tuple in list_edges:
        total_cost = total_cost + tuple[2] # the tuple will be like (start , end , value)
    return total_cost

def randomnized_search(data_tuples, wilaya, num_iterations=RAND_SEARCH_ITERATION):
    iterations_passed = 0
    best_cycle = wilaya
    best_cost = cost(generate_cycle_edges(best_cycle, edges))
    
    while iterations_passed < num_iterations:
        # algeria - random wilayas , this will be our wilayas of the cycle
        cycle = [wilaya[0]] + random.sample(wilaya[1:], len(wilaya) - 1)
        cycle_cost = cost(generate_cycle_edges(cycle, edges))
        if cycle_cost < best_cost:
            best_cost = cycle_cost
            best_cycle = cycle
        iterations_passed += 1
    print(f"RANDOM SEARCH - Optimized Hamiltonian Cycle found : {best_cycle} to Algiers | Cost = {best_cost}")


### the local search algorihtm
def generate_candidate(edge, list_edges, opt_k):
    # this function basically takes an edge , the correesponding list of edges that the edge comes from and finds candidates for swapping
    candidates = []
    if opt_k == 2:
        # find edges that share no vertices with the given edge
        for other_edge in list_edges:
            if (edge[0] != other_edge[0] and edge[0] != other_edge[1] and 
                edge[1] != other_edge[0] and edge[1] != other_edge[1]):
                candidates.append(other_edge)
    '''
    if opt_k == 3:
        # for opt 3 we can make use of recursion and opt 2
        # suppose you have : edge - candidates 
        # candidates share no edges , so what remains is finding two edges from candidates list that they dont share
        # this is more like applying the opt 2 function as generate_candidate(every_edge_in_candidate , candidate , 2)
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
                    '''
    
    return candidates


def lookup_value(start , end , edges): # this funtion will return a distance value if you give it start and end edge
    for edge in edges:
        if (edge[0] == start and edge[1] == end):
            return edge[2]
        
def swap_edges(edge1, edge2, edges):
    # for 2-opt: remove edge1 and edge2, add two new edges crossing them
    # begining of edge1 to begining of edge2 , end to end
    new_edge1 = (edge1[0], edge2[0], lookup_value(edge1[0], edge2[0], edges))
    new_edge2 = (edge1[1], edge2[1], lookup_value(edge1[1], edge2[1], edges))
    return new_edge1, new_edge2

def reverse_edges(edge1, edge2, list_edges, edges):
    # the intuition is as follows
    # you have a list of edges of the current cycle
    # your list_edges is something like :edges | edge1 | edges in between | edge2 | edges
    # after switching the edges switch the edges between em
    
    # given a list of edges build list of wilayas
    wilaya_seq = [list_edges[0][0]] # append the start of the first edge
    for edge in list_edges:
        if edge[0] == wilaya_seq[-1]: # if start of edge == end of wilaya sequence 
            wilaya_seq.append(edge[1])
        else:
            wilaya_seq.append(edge[0])
    
    # find positions of the two edges
    ind_edge1 = list_edges.index(edge1)
    ind_edge2 = list_edges.index(edge2)
    
    # make sure i1 comes before i2
    if ind_edge1 > ind_edge2:
        ind_edge1, ind_edge2 = ind_edge2, ind_edge1 # swap
    
    # reverse the segment between them
    reversed_sequence = (wilaya_seq[:ind_edge1+1] + wilaya_seq[ind_edge1+1:ind_edge2+1][::-1] + wilaya_seq[ind_edge2+1:])
    # ONE MAY SAY : WHY wilaya_seq[i1+1:i2+1] AND NOT wilaya_seq[i1+1:i2] ? That is because i2 is inversed as well so that the connection is preserved in the cycle

    new_edges = generate_cycle_edges(reversed_sequence[:len(reversed_sequence) - 1], edges)
    # the sequence was something like algiers -- wilayas - algiers , but a list of wilayas (verticies must be) algiers - wilayas , thats why we remove the last on
    return new_edges

def local_search(data_tuples, wilaya, edges, opt_k=2):
    current_cycle = [wilaya[0]] + random.sample(wilaya[1:], len(wilaya) - 1)
    current_edges = generate_cycle_edges(current_cycle, edges)
    best_edges = current_edges.copy()
    best_cost = cost(current_edges)
    
    reversed_pairs = []

    while True: # by default the algorithm converges by itself , but for reasons 
        improvement = False
        
        for edge in current_edges:
            candidates = generate_candidate(edge, current_edges, opt_k)
            # now that we generated the candidates , check if the pair of candidates was consumed already
            # this is important so that we do not unreverse by accident
            for cand in candidates:
                if (edge, cand) in reversed_pairs or (cand, edge) in reversed_pairs:
                    continue #skip
                
                # try reversing the segment between these edges
                temp_edges = reverse_edges(edge, cand, current_edges, edges)
                reversed_pairs.append((edge, cand))
                new_cost = cost(temp_edges)
                
                # if it's better, keep it
                if new_cost < best_cost:
                    best_cost = new_cost
                    current_edges = temp_edges
                    best_edges = temp_edges
                    improvement = True
                    break
            
            if improvement: # you found a better solution , restart the search from it
                break
        
        if not improvement:# finished all the search but found no better solution , then stop
            break  
        
    
    # build the city sequence from edges
    best_cycle = [best_edges[0][0]]
    for edge in best_edges:
        if edge[0] == best_cycle[-1]:
            best_cycle.append(edge[1])
        else:
            best_cycle.append(edge[0])
    
    print(f"LOCAL SEARCH - Optimized Hamilton Cycle found: {best_cycle} | Cost = {best_cost}")

def generate_neighbours(list_wilayas, edges):
    neighbours = []
    # two configurations are said to be neighbours if they differ in two elements positions
    # we will operate on list wilayas
    mid_ind = list(range(1, len(list_wilayas) - 1)) # in this list ill store the indexes of the wilaya list without the algiers endpoints
    
    if len(mid_ind) < 2:
        return # you cant generate neighbours
    
    current_edges = generate_cycle_edges(list_wilayas, edges)
    
    for i in range(len(mid_ind)):
        for j in range(i + 1, len(mid_ind)):
            # suppose you have 1 2 3 4 ... n-1 incideces from middle indices
            # 1 | 2 3 4 ... n-1 and swap
            pos_i = mid_ind[i]
            pos_j = mid_ind[j]
            
            neighbour = list_wilayas.copy() # since we dont want to mess with the original list
            neighbour[pos_i], neighbour[pos_j] = neighbour[pos_j], neighbour[pos_i]
            neighbours.append(neighbour) # append here to the list of the neighbours
            # now the connection is broken we need to fix it

            edge1 = current_edges[pos_i - 1]#those are the edges you revert between
            edge2 = current_edges[pos_j]
            reversed_edges = reverse_edges(edge1, edge2, current_edges, edges) 
            reversed_cities = [reversed_edges[0][0]]
            
            # now i generate the cities from the edges
            for e in reversed_edges:
                if e[0] == reversed_cities[-1]:
                    reversed_cities.append(e[1])
                else:
                    reversed_cities.append(e[0])
            neighbours.append(reversed_cities[:-1])
    
    return neighbours


def hillclimb_search(data_tuples, wilaya, edges):
    best_cycle = [wilaya[0]] + random.sample(wilaya[1:], len(wilaya) - 1)
    best_cost = cost(generate_cycle_edges(best_cycle, edges))
    
    while True:
        neighbours = generate_neighbours(best_cycle, edges)
        
        if not neighbours:
            break
        
        best_neighbour = None
        best_neighbour_cost = float('inf')
        
        for neighbour in neighbours:
            neighbour_cost = cost(generate_cycle_edges(neighbour, edges))
            if neighbour_cost < best_neighbour_cost:
                best_neighbour_cost = neighbour_cost
                best_neighbour = neighbour
        
        if best_neighbour_cost < best_cost:
            best_cycle = best_neighbour
            best_cost = best_neighbour_cost
        else:
            break
    best_cycle.append("Algiers")
    print(f"HILL CLIMB SEARCH - Best cycle found: {best_cycle} | Cost = {best_cost}")


        

csv_to_list('algeria_20_cities_xy.csv')
create_edges(data_tuples)
hillclimb_search(data_tuples, wilaya, edges)

    
    
    

local_search(data_tuples, wilaya, edges, opt_k=2)

randomnized_search(data_tuples, wilaya, RAND_SEARCH_ITERATION)
