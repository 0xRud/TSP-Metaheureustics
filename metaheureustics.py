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
            # this function will be used one time only ! to create the global list of edges.

def generate_cycle_edges(list_wilayas, edges):
    # this function basically does : given a list_wilayas , construct the coressponding list of edges
    cycle_edges = []
    
    for i in range(len(list_wilayas)-1):
        start = list_wilayas[i]
        end = list_wilayas[i + 1]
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
    # why cant we just append directly ? that is because the tuples in edges are (start , end , distance)
    # we search using : start - end , grap the matching edge , and append it to cycle edges
    # or we could have just reclaculated the value directly without looping

    return cycle_edges

def cost(list_edges):
    total_cost = 0
    for tuple in list_edges:
        total_cost = total_cost + tuple[2] # the tuple will be like (start , end , value) , the tuple[2] = value
    return total_cost

def generate_random_cycle(wilaya):
    return [wilaya[0]] + random.sample(wilaya[1:], len(wilaya) - 1)

def randomnized_search(data_tuples, wilaya, num_iterations=RAND_SEARCH_ITERATION):
    iterations_passed = 0
    best_cycle = generate_random_cycle(wilaya)
    best_cost = cost(generate_cycle_edges(best_cycle, edges))
    
    while iterations_passed < num_iterations:
        # algeria - random wilayas , this will be our wilayas of the cycle
        cycle = generate_random_cycle(wilaya)
        cycle_cost = cost(generate_cycle_edges(cycle, edges))
        if cycle_cost < best_cost:
            best_cost = cycle_cost
            best_cycle = cycle
        iterations_passed += 1
    print(f"RANDOM SEARCH - Optimized Hamiltonian Cycle found : {best_cycle} to Algiers | Cost = {best_cost}")


#--------------------------------------------------------------------------------------------------------
#LOCAL SEARCH ALGORITHMS
#--------------------------------------------------------------------------------------------------------
def generate_candidate(edge, list_edges, opt_k):
    # this function basically takes an edge , the correesponding list of edges that the edge comes from and finds candidates for swapping
    candidates = []
    temporary_list = []
    temporary_list = list_edges.copy()
    n = len(temporary_list)

    if opt_k == 2:
        # find edges that share no vertices with the given edge (basically list_edges - neighbours(edge) - edge)
        current_index = temporary_list.index(edge)
        next_index = (current_index + 1) % n
        prev_index = (current_index - 1) % n # i handled with modulo in case current index is 0 , so prev index would be n-1
        to_remove = {prev_index , current_index , next_index}

        for i in range(n):
            if i not in to_remove:
                candidates.append(temporary_list[i])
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


def lookup_value(start , end , edges): # this funtion will return value of (start , end) using the edges list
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
    current_cycle = generate_random_cycle(wilaya)
    current_edges = generate_cycle_edges(current_cycle, edges)
    best_cost = cost(current_edges)

    while True:
        improvement = False

        # generate for each edge the list of candidates
        for edge in current_edges:
            candidates = generate_candidate(edge, current_edges, opt_k)

            for cand in candidates:
                # try reversing the segment between edge and candidate
                temp_edges = reverse_edges(edge, cand, current_edges, edges)
                new_cost = cost(temp_edges)

                if new_cost < best_cost:
                    # accept the first improvement reversed edges and re run the search
                    current_edges = temp_edges
                    best_cost = new_cost
                    improvement = True
                    break 

            if improvement:
                break  # break out of edge loop to restart from updated cycle

        if not improvement:
            break  # no improvement found, local optimum reached

    # now that we got the edges rebuild the sequence of wilayas
    best_cycle = [current_edges[0][0]]
    for edge in current_edges:
        a, b = edge[:2]  # handle possible extra data in edges
        if a == best_cycle[-1]:
            best_cycle.append(b)
        else:
            best_cycle.append(a)

    print(f"LOCAL SEARCH - Optimized Hamilton Cycle found: {best_cycle} | Cost = {best_cost}")
    return current_edges

#--------------------------------------------------------------------------------------------------------------
# HILL CLIMB ALGORITHM
#--------------------------------------------------------------------------------------------------------------
def hill_climb_search(data_tuples, wilaya, edges, opt_k=2):
    """
    Steepest-ascent hill climbing using 2-opt neighborhood
    Explores all candidates before choosing the best move
    """
    # Generate initial random solution
    current_cycle = generate_random_cycle(wilaya)
    current_edges = generate_cycle_edges(current_cycle, edges)
    current_cost = cost(current_edges)

    best_cycle = current_cycle
    best_edges = current_edges
    best_cost = current_cost

    while True:
        improvement = False
        best_move_edges = None
        best_move_cost = current_cost

        # the only difference here is that we dont break on the first improvement
        for edge in current_edges:
            candidates = generate_candidate(edge, current_edges, opt_k)

            for cand in candidates:
                temp_edges = reverse_edges(edge, cand, current_edges, edges)
                temp_cost = cost(temp_edges)

                if temp_cost < best_move_cost:
                    best_move_cost = temp_cost
                    best_move_edges = temp_edges
                    improvement = True

        if improvement:
            current_edges = best_move_edges
            current_cost = best_move_cost

            if current_cost < best_cost:
                best_cost = current_cost
                best_edges = current_edges
        else:
            break

    best_cycle = [best_edges[0][0]]
    for edge in best_edges:
        a, b = edge[:2]
        if a == best_cycle[-1]:
            best_cycle.append(b)
        else:
            best_cycle.append(a)

    print(f"\nHILL CLIMB SEARCH - Optimized Hamiltonian Cycle found: {best_cycle}")
    print(f"Cost = {best_cost:.2f}")
    return best_cycle, best_cost

#-----------------------------------------------------------
# SIMULATED ANNEALING ALGORITHM
#-----------------------------------------------------------

def probability_accepted(delta_e, temp):
    # only consider positive delta_e (worse solution)
    if delta_e <= 0:
        return True # this means that the solution is actually better , no need to check with probabilities
    probability = math.exp(-delta_e / temp)
    return random.random() < probability # if rand<probability accept , else dont 

def generate_neighbours_2opt(cities, edges): 
    """
    given a list of cities , generate all possible neighbours by doing 2 swaps
    """
    n = len(cities)
    neighbors = []

    for i in range(n - 1):
        for j in range(i + 2, n if i > 0 else n - 1):
            # Create a new tour by reversing the segment [i+1, j]
            new_tour = cities[:i+1] + cities[i+1:j+1][::-1] + cities[j+1:]

            new_cost = cost(generate_cycle_edges(new_tour, edges))
            neighbors.append((new_tour, new_cost)) # now we have (wilayas , value)

    return neighbors


def init_temp(list_wilaya, edges , init_proba = 0.9):
    # initial temp t0 is calculated based on the average of the values
    m = random.randint(5, len(list_wilaya)-1) # m is the size of the sample we will pick from list_wilaya
    current_cost = cost(generate_cycle_edges(list_wilaya, edges))
    values = []
    neigh = generate_neighbours_2opt(list_wilaya, edges)
    
    sampled_neigh = random.sample(neigh, m)
    for neigh_cycle, neigh_cost in sampled_neigh:
        delta_e = neigh_cost - current_cost
        if delta_e > 0:
            values.append(delta_e)
    
    # Return average or default if no positive deltas found
    return -(sum(values)/len(values)) / math.log(init_proba)


def generate_temp_schedule(init_temp, num_steps):
    """Generate temperature schedule using geometric cooling"""
    alpha = 0.9
    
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

def simulated_annealing_search(data_tuples, wilaya, edges , init_proba = 0.9):
    """
    num_steps: number of temperature steps (default 600)
    """
    current_cycle = generate_random_cycle(wilaya)
    current_cost = cost(generate_cycle_edges(current_cycle, edges))

    best_cycle = current_cycle
    best_cost = current_cost

    t0 = init_temp(current_cycle, edges , init_proba = 0.9)
    print(f"Initial temperature : {t0}")
    
    temp_schedule = generate_temp_schedule(t0, 600)

    for temp in temp_schedule: # this means we will run 600 steps
        neighbors = generate_neighbours_2opt(current_cycle, edges)# choose random neighbour

        neigh_cycle, neigh_cost = random.choice(neighbors) # (wilayas , value) neigh_cycle recieves wilayas and vlue goes to neigh cost
        delta_e = neigh_cost - current_cost

        if probability_accepted(delta_e, temp):
            current_cycle = neigh_cycle
            current_cost = neigh_cost

        if current_cost < best_cost:
            best_cost = current_cost
            best_cycle = current_cycle[:]
            print(f"New best cost = {best_cost:.2f}")


    print("\nSIMULATED ANNEALING SEARCH - Optimized Hamiltonian Cycle found:")
    print(best_cycle)
    print(f"Cost = {best_cost:.2f}")
    return best_cycle, best_cost



#-------------------------------------------------------------------------
# TABU SEARCH ALGORITHM
#-------------------------------------------------------------------------
    
def tabu_search(data_tuples, wilaya, edges):
    # k is  size of tabu list (randomly chosen between 5 and 20)

    k = random.randint(5, 20)
    initial_cycle = generate_random_cycle(wilaya)
    best_cycle = initial_cycle
    best_cost = cost(generate_cycle_edges(best_cycle, edges))
    tabu_list = []
    no_improvement = 0

    while no_improvement < 10 * k:

        # the neighbours will be (wilayas , cost)
        neighbours_s = generate_neighbours_2opt(initial_cycle, edges)

        # filtering the neighbours
        valid_neighbors = []
        for neighbor in neighbours_s:
            neighbor_cycle = neighbor[0]
            neighbor_cost = neighbor[1]

            if tuple(neighbor_cycle) not in tabu_list or neighbor_cost < best_cost: # break the tabu criterion and accept the solution temporarily
                valid_neighbors.append(neighbor)

        # find the best neighbour among all the neighbours
        best_neighbor = valid_neighbors[0]
        for neighbor in valid_neighbors:
            if neighbor[1] < best_neighbor[1]:
                best_neighbor = neighbor

        # once the best neighbour amoung the neighbours is found update the values
        initial_cycle = best_neighbor[0]
        neighbor_cost = best_neighbor[1]

        # Update tabu list
        tabu_list.append(tuple(initial_cycle))
        if len(tabu_list) > k:
            tabu_list.pop(0)

        # Update global best if improved
        if neighbor_cost < best_cost:
            best_cost = neighbor_cost
            best_cycle = initial_cycle
            no_improvement = 0
        else:
            no_improvement += 1

    # Print final solution
    print("TABU SEARCH - Best cycle found:", best_cycle)
    print("Cost:", best_cost, "KM")
    return best_cycle, best_cost


'''
genetic algorithm
generate an initial population
evaluate their costs
the best 2 members and breed em
breeding will be : combining parts randomly of genes of parents to create the next population
choose mutation probability that is the probability to switch two wilayas
'''

#--------------------------------------------
# GENETIC ALGORITHM
#--------------------------------------------
from itertools import product
import random

import random
from itertools import product


def population_creation(size, list_wilaya):
    """
    Create initial random population
    """
    population = set()
    
    for _ in range(size):
        member = tuple(generate_random_cycle(list_wilaya))
        population.add(member)
    
    return list(population)


def partition_integer(n, k):
    """
    wilaya is of size 20, first wilaya (Algiers) preserved -> n = 19
    k is partitioning factor, e.g., k = 3 -> 19 = 7 + 8 + 4
    Returns all tuples of k positive integers that sum to n
    """
    partitions = []
    
    for tuple_part in product(range(1, n), repeat=k):
        if sum(tuple_part) == n:
            partitions.append(tuple_part)
    
    return partitions


def mutate(member):
    """
    Given a member algiers | w2 |...|wn|, swap two wilayas
    """
    member = list(member)
    n = len(member)

    i = random.randint(1, n - 1)
    j = random.randint(1, n - 1)
    
    while j == i:
        j = random.randint(1, n - 1)

    member[i], member[j] = member[j], member[i]
    
    return tuple(member)


def crossover(parent1, parent2, partitions, population_size, mutation_prob):
    """
    Partitioned crossover:
    - Pick a random partition tuple, e.g., (4,5,3,7)
    - Take segment 0 from parent1, segment 1 from parent2, segment 2 from parent1, etc.
    - Repeat until new population reaches desired size
    """
    new_population = []

    while len(new_population) < population_size:
        
        partition = random.choice(partitions)
        new_member = [parent1[0]]
        used_wilayas = set(new_member)

        i = 0
        while i < len(partition):
            
            segment_len = partition[i]
            
            if i % 2 == 0:
                current_parent = parent1
            else:
                current_parent = parent2

            count = 0
            for wilaya in current_parent[1:]:
                if wilaya in used_wilayas:
                    continue
                    
                new_member.append(wilaya)
                used_wilayas.add(wilaya)
                count = count + 1
                
                if count == segment_len:
                    break

            i = i + 1

        if random.random() < mutation_prob:
            new_member = mutate(new_member)

        new_population.append(tuple(new_member))

    return new_population


def evaluate_population(population, edges):
    """
    Evaluate population and return top 5 best members as list of [member, cost]
    """
    evaluated_population = []
    
    for member in population:
        cycle_edges = generate_cycle_edges(list(member), edges)
        cycle_cost = cost(cycle_edges)
        evaluated_population.append([member, cycle_cost])

    # Sort ascending by cost
    for i in range(len(evaluated_population)):
        for j in range(i + 1, len(evaluated_population)):
            if evaluated_population[j][1] < evaluated_population[i][1]:
                temp = evaluated_population[i]
                evaluated_population[i] = evaluated_population[j]
                evaluated_population[j] = temp
    
    # Take top 5
    top5_members = []
    for i in range(5):
        top5_members.append(evaluated_population[i])
    
    return top5_members


def genetic_algorithm(data_tuples, wilaya, edges, population_size=20, generations=100, mutation_probability=0.1, k=4):
    """
    1. Generate initial population
    2. Evaluate their costs
    3. Select best 2 members
    4. Breed them using crossover with partitions
    5. Apply mutation
    6. Repeat for given generations
    """
    print(f"Population size: {population_size}, Generations: {generations}")
    print(f"Mutation probability: {mutation_probability}, Partition factor k: {k}\n")

    n = len(wilaya) - 1
    partitions = partition_integer(n, k)

    current_population = population_creation(population_size, wilaya)

    global_best_member = current_population[0]
    global_best_cost = cost(generate_cycle_edges(list(global_best_member), edges))

    for gen in range(generations):
        
        top5_list = evaluate_population(current_population, edges)
        
        member1 = top5_list[0][0]
        cost1 = top5_list[0][1]
        
        if len(top5_list) > 1:
            member2 = top5_list[1][0]
            cost2 = top5_list[1][1]
        else:
            member2 = top5_list[0][0]
            cost2 = top5_list[0][1]

        if cost1 < global_best_cost:
            global_best_cost = cost1
            global_best_member = member1
            print(f"Generation {gen}: New best cost = {cost1:.2f} km")
        elif gen % 10 == 0:
            print(f"Generation {gen}: Best = {cost1:.2f} km, 2nd best = {cost2:.2f} km")

        new_population = crossover(member1, member2, partitions, population_size, mutation_probability)
        current_population = new_population

    final_top5 = evaluate_population(current_population, edges)
    final_best_member = final_top5[0][0]
    final_best_cost = final_top5[0][1]

    if global_best_cost < final_best_cost:
        final_best_member = global_best_member
        final_best_cost = global_best_cost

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
#tabu_search(data_tuples , wilaya , edges)
genetic_algorithm(data_tuples, wilaya, edges, population_size=35, generations=500, mutation_probability=0.3, k=4)
#local_search(data_tuples, wilaya, edges, opt_k=2)
#hill_climb_search(data_tuples, wilaya, edges)
#randomnized_search(data_tuples, wilaya, RAND_SEARCH_ITERATION)
#simulated_annealing_search(data_tuples, wilaya, edges , 0.9)


