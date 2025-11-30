import csv, math, random
from itertools import product # ill use this for genetic algorithm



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
RAND_SEARCH_ITERATION = 1000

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
                if (edge, cand) in reversed_pairs :
                    continue #we did this so that we dont unreverse1
                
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


# the part of the hill climb
def generate_neighbour_2opt(list_wilayas, edges):
    current_edges = generate_cycle_edges(list_wilayas, edges)
    
    best_candidate_edges = None
    best_candidate_cities = None
    best_cost = float('inf')
    
    # Try all possible pairs of edges for 2-opt
    for i in range(len(current_edges)):
        edge1 = current_edges[i]
        
        # Find candidates that don't share vertices with edge1
        for j in range(i + 2, len(current_edges)):
            edge2 = current_edges[j]
            
            if (edge1[0] == edge2[0] or edge1[0] == edge2[1] or 
                edge1[1] == edge2[0] or edge1[1] == edge2[1]):
                continue
            
            # Use reverse_edges to create neighbor
            temp_edges = reverse_edges(edge1, edge2, current_edges, edges)
            temp_cost = cost(temp_edges)
            
            if temp_cost < best_cost:
                best_cost = temp_cost
                best_candidate_edges = temp_edges
                
                # Reconstruct city sequence from edges
                best_candidate_cities = [temp_edges[0][0]]
                for edge in temp_edges:
                    if edge[0] == best_candidate_cities[-1]:
                        best_candidate_cities.append(edge[1])
                    else:
                        best_candidate_cities.append(edge[0])
                # Remove duplicate Algiers at end
                best_candidate_cities = best_candidate_cities[:-1]
    
    return best_candidate_cities, best_cost

def hill_climb_search(data_tuples, wilaya, edges):
    """
    Hill climbing search using 2-opt neighborhood
    Restarts from random solution when stuck at local optimum
    """
    # Generate initial random solution
    current_cycle = [wilaya[0]] + random.sample(wilaya[1:], len(wilaya) - 1)
    current_cost = cost(generate_cycle_edges(current_cycle, edges))
    
    # Track best solution globally
    best_cycle = current_cycle
    best_cost = current_cost
    
    while True:
        neighbor_cycle, neighbor_cost = generate_neighbour_2opt(current_cycle, edges)
        
        if neighbor_cost < current_cost:
            # Improvement found - move to neighbor
            current_cycle = neighbor_cycle
            current_cost = neighbor_cost
            
            # Update global best if this is better
            if current_cost < best_cost:
                best_cost = current_cost
                best_cycle = current_cycle
        else:
            break
        
    
    print(f"\nHILL CLIMB SEARCH - Optimized Hamiltonian Cycle found: {best_cycle}")
    print(f"Cost = {best_cost:.2f}")
    return best_cycle, best_cost
    pass

def probability_accepted(delta_e, temp):
    # Only consider positive delta_e (worse solution)
    if delta_e <= 0:
        return True
    probability = math.exp(-delta_e / temp)
    return random.random() < probability

def generate_neighbours_2opt(list_wilayas, edges):
    current_edges = generate_cycle_edges(list_wilayas, edges)
    neighbours = []
    
    # Try all possible pairs of edges for 2-opt
    for i in range(len(current_edges)):
        edge1 = current_edges[i]
        
        # Find candidates that don't share vertices with edge1
        for j in range(i + 2, len(current_edges)):
            edge2 = current_edges[j]
            
            if (edge1[0] == edge2[0] or edge1[0] == edge2[1] or 
                edge1[1] == edge2[0] or edge1[1] == edge2[1]):
                continue
            
            # Use reverse_edges to create neighbor
            temp_edges = reverse_edges(edge1, edge2, current_edges, edges)
            temp_cost = cost(temp_edges)
            
            # Reconstruct city sequence from edges
            temp_cities = [temp_edges[0][0]]
            for edge in temp_edges:
                if edge[0] == temp_cities[-1]:
                    temp_cities.append(edge[1])
                else:
                    temp_cities.append(edge[0])
            # Remove duplicate Algiers at end
            temp_cities = temp_cities[:-1]
            
            neighbours.append((temp_cities, temp_cost))
    
    return neighbours

def init_temp(list_wilaya, edges):
    """Calculate initial temperature based on average positive cost differences"""
    m = random.randint(1, len(list_wilaya)-1)
    current_cost = cost(generate_cycle_edges(list_wilaya, edges))
    values = []
    neigh = generate_neighbours_2opt(list_wilaya, edges)
    
    sampled_neigh = random.sample(neigh, m)
    for neigh_cycle, neigh_cost in sampled_neigh:
        delta_e = neigh_cost - current_cost
        if delta_e > 0:
            values.append(delta_e)
    
    # Return average or default if no positive deltas found
    return abs(sum(values) / len(values))

def generate_temp_schedule(init_temp, num_steps):
    """Generate temperature schedule using geometric cooling"""
    alpha = 0.9
    
    # Validation with proper return
    if init_temp <= 0 or num_steps <= 0:
        print(f"Warning: Invalid parameters (init_temp={init_temp}, num_steps={num_steps})")
        return [100.0]  # Return default instead of None
    
    temp_sch = []
    temp = init_temp
    for i in range(num_steps):
        temp_sch.append(temp)
        temp = temp * alpha
    return temp_sch
'''
first get the temp t0
build an array of temps using t0 and define the steps
then for temp in temps do the follow :
count the cost of the current config 
generate the neighbour configurations along with their costs
if if the change in cost is negative , accept the new configuration else the configuration is bad and that's where u use the probability of acceptance
use continious unifrom distribution as a reference

'''

def simulated_annealing_search(data_tuples, wilaya, edges):
    """
    Simulated Annealing search for TSP
    num_steps: number of temperature steps (default 1000)
    """
    # --- Initialize with RANDOM solution ---
    current_cycle = [wilaya[0]] + random.sample(wilaya[1:], len(wilaya) - 1)  #   RANDOM!
    current_cost = cost(generate_cycle_edges(current_cycle, edges))

    best_cycle = current_cycle[:]
    best_cost = current_cost

    # --- INITIAL TEMPERATURE ---
    t0 = init_temp(current_cycle, edges)
    
    temp_schedule = generate_temp_schedule(t0, num_steps)
    
    if temp_schedule is None or len(temp_schedule) == 0:
        return best_cycle, best_cost

    for step, temp in enumerate(temp_schedule):
        # Pick a random neighbor
        neighbors = generate_neighbours_2opt(current_cycle, edges)
        if not neighbors:
            print("Warning: No neighbors available")
            break
            
        neigh_cycle, neigh_cost = random.choice(neighbors)
        delta_e = neigh_cost - current_cost

        # Always accept improvement
        if delta_e < 0:
            current_cycle = neigh_cycle
            current_cost = neigh_cost
        else:
            # Sometimes accept worse solution
            if probability_accepted(delta_e, temp):
                current_cycle = neigh_cycle
                current_cost = neigh_cost

        # Track global best
        if current_cost < best_cost:
            best_cost = current_cost
            best_cycle = current_cycle[:]
            print(f"Step {step}: New best cost = {best_cost:.2f}")

    print("\nSIMULATED ANNEALING SEARCH - Optimized Hamiltonian Cycle found:")
    print(best_cycle)
    print(f"Cost = {best_cost:.2f}")
    return best_cycle, best_cost



  # Add num_steps parameter
    
def tabu_search(data_tuples, wilaya, edges):
    # debuter with une solution aleatoire
    # for k ill choose it to be between 5 and 20 cause they said so < 100cities
    k = random.randint(5, 20)
    initial_cycle = [wilaya[0]] + random.sample(wilaya[1:], len(wilaya) - 1)
    best_cycle = initial_cycle
    best_cost = cost(generate_cycle_edges(best_cycle, edges))
    tabu_list = [] # now stores tuples of cycles
    no_improvement = 0

    # stopping condition is : if after 10*k there's no improvement break
    while no_improvement < 10*k:
        neighbours_s = generate_neighbours_2opt(initial_cycle, edges)
        if not neighbours_s:
            # if no neighbors, break to avoid max() on empty list
            break

        # use precomputed costs from helper
        list_values_neighbours = [neigh[1] for neigh in neighbours_s] # costs
        list_cycles_neighbours = [neigh[0] for neigh in neighbours_s] # cycles

        # find best non-tabu (min cost)
        min_value = float('inf')
        min_index = -1
        for i in range(len(neighbours_s)):
            neigh_cycle = list_cycles_neighbours[i]
            neigh_cost = list_values_neighbours[i]
            is_tabu = tuple(neigh_cycle) in tabu_list
            if not is_tabu or neigh_cost < best_cost:  # not tabu or aspiration
                if neigh_cost < min_value:
                    min_value = neigh_cost
                    min_index = i

        if min_index == -1:
            # all tabu, no aspiration, stop
            break

        initial_cycle = list_cycles_neighbours[min_index]
        # add to tabu
        tabu_list.append(tuple(initial_cycle))
        if len(tabu_list) > k:
            tabu_list.pop(0)

        if min_value < best_cost:
            best_cost = min_value
            best_cycle = initial_cycle
            no_improvement = 0
        else:
            no_improvement += 1

    print(f"best cycle found :{best_cycle} | cost : {best_cost} KM")

#local_search(data_tuples, wilaya, edges, opt_k=2)
#hill_climb_search(data_tuples, wilaya, edges)
#randomnized_search(data_tuples, wilaya, RAND_SEARCH_ITERATION)
#simulated_annealing_search(data_tuples, wilaya, edges)



'''
genetic algorithm
generate an initial population
evaluate their costs
the best 2 members and breed em
breeding will be : combining parts randomly of genes of parents to create the next population
choose mutation probability that is the probability to switch two wilayas
'''
from itertools import product
from random import sample

def population_creation(size, list_wilaya=wilaya):
    population = set()
    # size defines the size of the population
    for i in range(0, size):
        member = tuple([list_wilaya[0]] + random.sample(list_wilaya[1:], len(list_wilaya) - 1))
        population.add(member)
    return list(population)  #   Convert to list for indexing


def partition_integer(n, k):
    # wilaya is of size 20 so are the members, the first wilaya which is algiers must be preserved, so we get 19
    # k is the integer partitioning factor, for instance if k = 3 and size = 19, 19 = 7 + 8 + 4
    # cause we excluded algiers
    partitions = []
    for tuple_part in product(range(0, n+1), repeat=k):  #   Fixed: added repeat=k
        if sum(tuple_part) == n and all(x > 0 for x in tuple_part):  #   No zero partitions
            partitions.append(tuple_part)
    return partitions
    # please choose k to be even


def crossover(member1, member2, partitions, population_size, probability):
    # pick number of tuples from partitions to be equal to population_size
    # for each member in population, affect a corresponding partition
    # for example the partition tuple says (4, 5, 3, 7) it means 4 wilayas from member1, 5 from member2, 3 from member1 and 7 from member2
    
    #   Pick population_size random partitions
    num_to_sample = min(population_size, len(partitions))
    candidate_partitions = list(random.sample(partitions, num_to_sample))
    
    new_population = list()
    
    #   Loop through CANDIDATE_PARTITIONS (not all partitions)
    for p in candidate_partitions:
        # Build one offspring from this partition
        offspring = [member1[0]]  # Start with Algiers
        used_cities = set([member1[0]])
        
        #   Alternate taking segments from member1 and member2
        current_index_m1 = 1  # Track position in member1 (skip Algiers)
        current_index_m2 = 1  # Track position in member2 (skip Algiers)
        
        for i in range(len(p)):
            segment_size = p[i]
            
            # i % 2 == 0: take from member1, else: take from member2
            if i % 2 == 0:
                # Take segment_size cities from member1
                parent = member1
            else:
                # Take segment_size cities from member2
                parent = member2
            
            # Add cities from the chosen parent
            added = 0
            for city in parent[1:]:  # Skip Algiers
                if city not in used_cities and added < segment_size:
                    offspring.append(city)
                    used_cities.add(city)
                    added += 1
                    if added >= segment_size:
                        break
        
        #   Fill any remaining cities (in case partition didn't cover all 19)
        for city in member1[1:] + member2[1:]:
            if city not in used_cities:
                offspring.append(city)
                used_cities.add(city)
        
        new_population.append(tuple(offspring))
    
    #   Now that we got the new population, we must consider mutation
    # let the default probability be 0.1
    # if you enter the mutation mode you can either do 1 swap or 2 swaps randomly
    for i in range(len(new_population)):
        if random.random() < probability:
            new_population[i] = mutate(new_population[i])

    return new_population


def mutate(member):
    """Mutate by swapping 1 or 2 pairs of cities"""
    member = list(member)
    n = len(member)
    
    if n <= 2:  # not enough cities to swap (just Algiers + 1 city)
        return tuple(member)

    num_swaps = random.choice([1, 2])  # we can either do one swap or two swaps
    
    if num_swaps == 1:
        if n > 2:
            i, j = random.sample(range(1, n), 2)  # we don't want to swap algiers
            member[i], member[j] = member[j], member[i]
    else:  # num_swaps == 2
        if n > 4:  # need at least 5 cities total (Algiers + 4 others)
            i1, j1, i2, j2 = random.sample(range(1, n), 4)
            member[i1], member[j1] = member[j1], member[i1]
            member[i2], member[j2] = member[j2], member[i2]
        elif n > 2:
            # fallback to 1 swap if not enough cities
            i, j = random.sample(range(1, n), 2)
            member[i], member[j] = member[j], member[i]

    return tuple(member)


def evaluate_population(population, edges):
    """
    Evaluate population and return top 2 best members as dict
    """
    evaluated_population = {}
    for member in population:
        cycle_edges = generate_cycle_edges(list(member), edges)
        cycle_cost = cost(cycle_edges)
        evaluated_population[member] = cycle_cost
    
    # Sort and get top 2 correctly
    sorted_items = sorted(evaluated_population.items(), key=lambda item: item[1])
    top2_items = sorted_items[:5]  # Slice the list, not dict
    top2_members = dict(top2_items)  # Convert back to dict
    
    return top2_members


def genetic_algorithm(data_tuples, wilaya, edges, population_size=20, generations=100, mutation_probability=0.1, k=4):
    """
    Genetic Algorithm following your approach:
    1. Generate initial population
    2. Evaluate their costs
    3. Select best 2 members
    4. Breed them using crossover with partitions
    5. Apply mutation
    6. Repeat for given generations
    
    Parameters:
    - population_size: size of population
    - generations: number of generations
    - mutation_probability: probability of mutation
    - k: partition factor (must be even)
    """
    
    print(f"Starting Genetic Algorithm...")
    print(f"Population size: {population_size}, Generations: {generations}")
    print(f"Mutation probability: {mutation_probability}, Partition factor k: {k}\n")
    
    # Generate partitions once (19 cities excluding Algiers)
    n = len(wilaya) - 1  # 19
    partitions = partition_integer(n, k)
    print(f"Generated {len(partitions)} valid partitions\n")
    
    if len(partitions) == 0:
        print("ERROR: No valid partitions found!")
        return None, float('inf')
    
    # Generate initial population
    current_population = population_creation(population_size, wilaya)
    
    # Track global best
    global_best_member = None
    global_best_cost = float('inf')
    
    # Evolution loop
    for gen in range(generations):
        # Evaluate population and get top 2 best members
        top_2_dict = evaluate_population(current_population, edges)
        
        # Extract the 2 best members
        best_members = list(top_2_dict.keys())
        best_costs = list(top_2_dict.values())
        
        member1 = best_members[0]
        member2 = best_members[1] if len(best_members) > 1 else best_members[0]
        cost1 = best_costs[0]
        cost2 = best_costs[1] if len(best_costs) > 1 else best_costs[0]
        
        # Update global best
        if cost1 < global_best_cost:
            global_best_cost = cost1
            global_best_member = member1
            print(f"Generation {gen}: New best cost = {cost1:.2f} km")
        elif gen % 10 == 0:
            print(f"Generation {gen}: Best = {cost1:.2f} km, 2nd best = {cost2:.2f} km")
        
        # Breed the best 2 members to create new population
        new_population = crossover(member1, member2, partitions, population_size, mutation_probability)
        
        # Update population
        current_population = new_population
    
    # Final evaluation
    final_top_2 = evaluate_population(current_population, edges)
    final_best_member = list(final_top_2.keys())[0]
    final_best_cost = list(final_top_2.values())[0]
    
    # Use global best if better
    if global_best_cost < final_best_cost:
        final_best_member = global_best_member
        final_best_cost = global_best_cost
    
    # Print results
    print("\n" + "="*60)
    print("GENETIC ALGORITHM - RESULTS")
    print("="*60)
    print(f"Generations completed: {generations}")
    print(f"Final best cost: {final_best_cost:.2f} km")
    print(f"\nOptimized Hamiltonian Cycle:")
    print(list(final_best_member))
    print("="*60)
    
    return list(final_best_member), final_best_cost
csv_to_list('algeria_20_cities_xy.csv')
create_edges(data_tuples)
tabu_search(data_tuples , wilaya , edges)
#genetic_algorithm(data_tuples, wilaya, edges, population_size=35, generations=500, mutation_probability=0.3, k=4)


