import copy
import random
import itertools
import numpy as np
from collections import Counter

MIN_INIT_TUPEL = 2
MAX_RETRIES = 10

MUTATION_REMOVE_RATE = 0.25
MUTATION_MODIFY_RATE = 0.5
IMMIGRANT_RATE = 0.05 

IMMIGRANT_RATE = 0.05
STAGNATION_LIMIT = 200
BOOST_WINDOW = 80
BOOST_MUTATION_RATE = 0.45
BOOST_IMMIGRANT_RATE = 0.12
IMM_PULSE_EVERY = 10

EPS=1e-6

def initialize_pop(lts1_state_number, lts2_state_number, population_size):

    max_possible = min(lts1_state_number, lts2_state_number)
    min_possible = min(lts1_state_number, lts2_state_number, MIN_INIT_TUPEL)
    max_init_size = max(min_possible, int( max_possible))

    population = []

    for i in range(population_size):
        r = random.random()

        # --- Size policy ---
        if r < 0.2:
            # near-empty
            size = random.randint(0, 2)
        elif r < 0.6:
            # small
            size = random.randint(1, max_init_size // 2 + 1)
        else:
            # medium
            size = random.randint(max_init_size // 2 + 1, max_init_size)

        chromosome = initialize_chromosome(lts1_state_number,lts2_state_number, size)
        population.append(chromosome)

    return population

def initialize_chromosome(lts1_state_number, lts2_state_number, chromosome_size):
    size = min(chromosome_size, min(lts1_state_number, lts2_state_number))

    states_A = list(range(lts1_state_number))
    states_B = list(range(lts2_state_number))

    random.shuffle(states_A)
    random.shuffle(states_B)

    chromosome = [
        (states_A[i], states_B[i])
        for i in range(size)
    ]

    return chromosome

def selection(chromosomes, fitnesses, elitism_rate, tournament_size):

    n = len(chromosomes)
    elite_count = max(2, int(elitism_rate * n))

    # -------- Elitism --------
    sorted_idx = sorted(
        range(n),
        key=lambda i: fitnesses[i],
        reverse=True
    )

    new_population = [
        copy.deepcopy(chromosomes[i])
        for i in sorted_idx[:elite_count]
    ]

    # -------- Tournament Pick --------
    def tournament_pick():
        # Randomly choose k individuals
        competitors = random.sample(range(n), tournament_size)

        # Select the best among them
        best_idx = max(
            competitors,
            key=lambda i: fitnesses[i]
        )

        return copy.deepcopy(chromosomes[best_idx])

    # -------- Fill Remaining Population --------
    while len(new_population) < n:
        new_population.append(tournament_pick())

    return new_population

def cross_over(chromosomes, many_to_many_threshold, crossover_rate):
    random.shuffle(chromosomes)

    for i in range(0, len(chromosomes) - 1, 2):

        if not does_it_cross_over(crossover_rate):
            continue

        p1 = set(chromosomes[i])
        p2 = set(chromosomes[i + 1])

        if not p1 or not p2:
            continue

        # --- Preserve common structure ---
        intersection = list(p1 & p2)
        difference = list((p1 | p2) - (p1 & p2))

        min_size = min(len(p1), len(p2))
        max_size = max(len(p1), len(p2))

        child1_size = random.randint(min_size, max_size)
        child2_size = random.randint(min_size, max_size)

        def build_child(target_size):
            child = intersection.copy()
            random.shuffle(difference)

            for gene in difference:
                if len(child) >= target_size:
                    break

                a, b = gene
                if random.random() > many_to_many_threshold:
                    used_A = {x for x, _ in child}
                    used_B = {y for _, y in child}

                    if a in used_A or b in used_B:
                        continue

                child.append(gene)

            return child

        child1 = build_child(child1_size)
        child2 = build_child(child2_size)

        chromosomes[i] = child1
        chromosomes[i + 1] = child2

def does_it_cross_over(crossover_rate):
    return random.random() <= crossover_rate

def mutation(chromosomes, many_to_many_threshold, states_A, states_B, mutation_rate):

    for ch in chromosomes:

        if not does_it_mutate(mutation_rate):
            continue

        op = random.random()

        # ------------------
        # 1) REMOVE
        # ------------------
        if op < MUTATION_REMOVE_RATE and len(ch) > 0:
            idx = random.randrange(len(ch))
            ch.pop(idx)

        # ------------------
        # 2) MODIFY
        # ------------------
        elif op < MUTATION_REMOVE_RATE + MUTATION_MODIFY_RATE and len(ch) > 0:

            idx = random.randrange(len(ch))
            old_a, old_b = ch[idx]

            for _ in range(MAX_RETRIES):
                if random.random() < 0.5:
                    new_a = random.choice(states_A)
                    new_b = old_b
                else:
                    new_a = old_a
                    new_b = random.choice(states_B)

                if random.random() > many_to_many_threshold:
                    used_A = {a for i, (a, _) in enumerate(ch) if i != idx}
                    used_B = {b for i, (_, b) in enumerate(ch) if i != idx}

                    if new_a in used_A or new_b in used_B:
                        continue

                ch[idx] = (new_a, new_b)
                break


        # ------------------
        # 3) ADD 
        # ------------------
        else:

            for _ in range(MAX_RETRIES):

                new_a = random.choice(states_A)
                new_b = random.choice(states_B)

                if random.random() > many_to_many_threshold:
                    used_A = {a for a, _ in ch}
                    used_B = {b for _, b in ch}

                    if new_a in used_A or new_b in used_B:
                        continue 

                ch.append((new_a, new_b))
                break

def does_it_mutate(mutation_rate):
    return random.random() <= mutation_rate

def inject_immigrants(population, lts1_n, lts2_n, immigrant_count, protected_count=0):

    if immigrant_count <= 0:
        return

    n = len(population)
    if protected_count >= n:
        return

    replaceable_indices = list(range(protected_count, n))
    if not replaceable_indices:
        return

    immigrant_count = min(immigrant_count, len(replaceable_indices))
    victims = random.sample(replaceable_indices, immigrant_count)

    max_possible = min(lts1_n, lts2_n)
    min_possible = min(lts1_n, lts2_n, MIN_INIT_TUPEL)
    max_init_size = max(min_possible, int(max_possible))

    for idx in victims:
        r = random.random()
        if r < 0.2:
            size = random.randint(0, 2)
        elif r < 0.6:
            size = random.randint(1, max_init_size // 2 + 1)
        else:
            size = random.randint(max_init_size // 2 + 1, max_init_size)

        population[idx] = initialize_chromosome(lts1_n, lts2_n, size)

def similarity_v2(state1, state2):

    state1_incoming = Counter(state1.get_incoming_transition_labels())
    state1_outgoing = Counter(state1.get_outgoing_transition_labels())

    state2_incoming = Counter(state2.get_incoming_transition_labels())
    state2_outgoing = Counter(state2.get_outgoing_transition_labels())

    matching_incoming = sum(
        min(state1_incoming[label], state2_incoming[label])
        for label in state1_incoming.keys() & state2_incoming.keys()
    )

    matching_outgoing = sum(
        min(state1_outgoing[label], state2_outgoing[label])
        for label in state1_outgoing.keys() & state2_outgoing.keys()
    )

    total_incoming = sum((state1_incoming | state2_incoming).values())
    total_outgoing = sum((state1_outgoing | state2_outgoing).values())

    total_adjacent_transitions = total_incoming + total_outgoing

    if total_adjacent_transitions == 0:
        return 1.0

    similarity = (matching_incoming + matching_outgoing) / total_adjacent_transitions

    return similarity

def count_transition_reducing_couples(lts1, lts2, match_set):
    count = 0

    id_to_index_1 = {st.id: i for i, st in enumerate(lts1.states)}
    id_to_index_2 = {st.id: i for i, st in enumerate(lts2.states)}

    match_lookup = set(match_set)

    for s1_idx, s2_idx in match_lookup:
        s1 = lts1.states[s1_idx]
        s2 = lts2.states[s2_idx]

        common_labels = (
            set(s1.outgoing_transitions.keys()) &
            set(s2.outgoing_transitions.keys())
        )

        for label in common_labels:
            q1_id = s1.outgoing_transitions[label]
            q2_id = s2.outgoing_transitions[label]

            q1_idx = id_to_index_1.get(q1_id)
            q2_idx = id_to_index_2.get(q2_id)

            if q1_idx is not None and q2_idx is not None:
                if (q1_idx, q2_idx) in match_lookup:
                    count += 1

    return count

def normalize(value, max_value, eps=EPS):
    if max_value == 0:
        raise Exception("Zero Max Value for Normalize")
    return (value + eps) / (max_value + eps)

def fitness_function_v6(
    lts1, lts2,
    match_map,
    similarity_cache,
    alpha, beta, omega, gamma, 
    local_sim_threshold,
):
    if similarity_cache is None:
        similarity_cache = {}

    if not match_map:
        return EPS, similarity_cache

    unique_match_set = set(match_map)

    init_pair = (
        lts1.get_initial_state_index(),
        lts2.get_initial_state_index()
    )

    unique_match_set.add(init_pair)

    # -----------------------------------
    # Local Quality (NO AVERAGING)
    # -----------------------------------
    local_score = 0.0
    valid_pairs = 0

    for a_idx, b_idx in unique_match_set:
        state_a = lts1.states[a_idx]
        state_b = lts2.states[b_idx]

        key = (state_a.id, state_b.id)

        if key in similarity_cache:
            sim = similarity_cache[key]
        else:
            sim = similarity_v2(state_a, state_b)
            similarity_cache[key] = sim

        if sim >= local_sim_threshold:
            local_score += sim ** gamma
            valid_pairs += 1

    if valid_pairs == 0:
        return EPS, similarity_cache

    local_quality = (local_score)

    # -----------------------------------
    # Structural Quality
    # -----------------------------------
    transition_reduction = count_transition_reducing_couples(
        lts1, lts2, unique_match_set
    )

    max_transition = sum(
        min(len(lts1.states[a].outgoing_transitions),
            len(lts2.states[b].outgoing_transitions))
        for a, b in unique_match_set
    )

    if max_transition == 0:
        transition_norm = EPS
    else:
        transition_norm = (transition_reduction + EPS) / (max_transition + EPS)

    structural_quality = (transition_norm ** beta)

    # -----------------------------------
    # Size Score (NEW LOGIC)
    # -----------------------------------
    size = len(unique_match_set)
    ideal_size = max(len(lts1.states), len(lts2.states))

    if ideal_size <= 0:
        raise ValueError("ideal_size must be positive")

    if size <= ideal_size:
        size_score = (size / ideal_size) ** alpha
    else:
        size_score = (1 / (1 + 2 * abs(size - ideal_size) / ideal_size)) ** omega

    # -----------------------------------
    # Final Fitness
    # -----------------------------------
    fitness = local_quality * structural_quality * size_score

    return max(fitness, EPS), similarity_cache

def evaluate_population_v6(population, lts1, lts2, similarity_cache, alpha, beta, omega, gamma, local_sim_threshold):
    fitnesses = []

    for ch in population:
        fitness, similarity_cache = fitness_function_v6(
            lts1,
            lts2,
            ch,
            similarity_cache,
            alpha,
            beta,
            omega,
            gamma,
            local_sim_threshold
        )
        fitnesses.append(fitness)

    return fitnesses
    
def GA_main(
    similarity_cache,
    lts1,
    lts2,
    population_size,
    generations,
    alpha,
    beta,
    omega,
    gamma,
    local_sim_threshold,
    many_to_many_threshold,
    elitism_rate,
    tournament_size,
    mutation_rate,
    crossover_rate
):
    lts1_states = lts1.states
    lts2_states = lts2.states

    population = initialize_pop(
        lts1_state_number=len(lts1_states),
        lts2_state_number=len(lts2_states),
        population_size=population_size,
    )

    best_chromosome = None
    best_fitness = -1.0

    # ---- stagnation tracking (re-triggerable boost windows) ----
    last_improve_gen = 0
    boost_until_gen = -1
    boost_start_gen = None  # track boost start so we can pulse at start too

    for gen in range(generations):

        # -------- Evaluation --------
        fitnesses = evaluate_population_v6(
            population,
            lts1,
            lts2,
            similarity_cache,
            alpha,
            beta,
            omega,
            gamma,
            local_sim_threshold
        )

        # -------- Track Global Best --------
        improved = False
        for i, fitness in enumerate(fitnesses):
            if fitness > best_fitness:
                best_fitness = fitness
                best_chromosome = copy.deepcopy(population[i])
                improved = True

        if improved:
            last_improve_gen = gen
            # optional: cancel any active boost immediately after improvement
            boost_until_gen = -1
            boost_start_gen = None

        # -------- Stagnation / Boost Trigger (re-triggerable) --------
        stagnation = gen - last_improve_gen

        started_boost_now = False
        # Start a NEW boost only if we're not currently in a boost window
        if (stagnation >= STAGNATION_LIMIT) and (gen > boost_until_gen):
            boost_until_gen = gen + BOOST_WINDOW
            boost_start_gen = gen
            started_boost_now = True

        boosted = gen <= boost_until_gen
        current_mutation_rate = BOOST_MUTATION_RATE if boosted else mutation_rate

        # -------- Selection --------
        population = selection(population, fitnesses, elitism_rate, tournament_size)

        # -------- Protect Elites --------
        n = len(population)
        elite_count = max(2, int(elitism_rate * n))

        elites = [copy.deepcopy(population[i]) for i in range(elite_count)]
        non_elites = population[elite_count:]

        # -------- Crossover (non-elites only) --------
        cross_over(non_elites, many_to_many_threshold, crossover_rate)

        # -------- Mutation (non-elites only) --------
        mutation(
            non_elites,
            many_to_many_threshold,
            states_A=list(range(len(lts1_states))),
            states_B=list(range(len(lts2_states))),
            mutation_rate=current_mutation_rate
        )

        # -------- Reassemble Population --------
        population = elites + non_elites

        # -------- Immigrant PULSES (ONLY during BOOST) --------
        do_immigrant_pulse = False
        if boosted:
            # pulse at boost start + every IMM_PULSE_EVERY gens inside boost
            if started_boost_now:
                do_immigrant_pulse = True
            elif IMM_PULSE_EVERY > 0 and boost_start_gen is not None:
                if (gen - boost_start_gen) % IMM_PULSE_EVERY == 0:
                    do_immigrant_pulse = True

        if do_immigrant_pulse:
            immigrant_count = int(round(BOOST_IMMIGRANT_RATE * n))
            if immigrant_count > 0:
                inject_immigrants(
                    population,
                    lts1_n=len(lts1_states),
                    lts2_n=len(lts2_states),
                    immigrant_count=immigrant_count,
                    protected_count=elite_count
                )

        # -------- Logging --------
        if gen == 0 or (gen + 1) % 10 == 0:
            avg_fitness = sum(fitnesses) / len(fitnesses)
            tag = " BOOST" if boosted else ""
            pulse_tag = " IMM_PULSE" if do_immigrant_pulse else ""
            print(
                f"Generation {gen+1}{tag}{pulse_tag}: "
                f"Best fitness = {best_fitness:.4f}, "
                f"Avg fitness = {avg_fitness:.4f}, "
                f"Stag = {stagnation}, "
                f"Mut = {current_mutation_rate:.2f}, "
                f"Sim cache size = {len(similarity_cache)}"
            )

    return best_chromosome, best_fitness