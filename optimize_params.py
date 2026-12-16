import random
from typing import Tuple, Optional, Dict, Any

try:
    from GA_V6_Tournoment_MV2 import GA_main
except ImportError as e:
    raise ImportError("GA_main must be available in your PYTHONPATH.") from e


def evaluate_params(
    lts1,
    lts2,
    alpha: float,
    beta: float,
    omega: float,
    gamma: float,
    tournament_size:int,
    elitism_rate:float,
    local_sim_threshold: float,
    many_to_many_threshold: float,
    mutation_rate: float,
    crossover_rate: float,
    population_size: int = 50,
    generations: int = 40,
) -> Tuple[float, float]:
    """
    Returns: (F1, best_fitness)
    """
    similarity_cache = {}

    best_chromosome, best_fitness = GA_main(
        similarity_cache=similarity_cache,
        lts1=lts1,
        lts2=lts2,
        population_size=population_size,
        generations=generations,
        alpha=alpha,
        beta=beta,
        omega=omega,
        gamma=gamma,
        local_sim_threshold=local_sim_threshold,
        many_to_many_threshold=many_to_many_threshold,
        elitism_rate=elitism_rate,
        tournament_size=tournament_size,
        mutation_rate=mutation_rate,
        crossover_rate=crossover_rate
    )

    # Ground truth: matching states by stripping suffixes
    p1_base = {s.id.replace("_p1", "") for s in lts1.states}
    p2_base = {s.id.replace("_p2", "") for s in lts2.states}
    common_states = p1_base.intersection(p2_base)
    ground_truth = {(f"{s}_p1", f"{s}_p2") for s in common_states}

    predicted_set = {(lts1.states[i1].id, lts2.states[i2].id) for i1, i2 in best_chromosome}

    tp = len(predicted_set & ground_truth)
    fp = len(predicted_set - ground_truth)
    fn = len(ground_truth - predicted_set)

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    return f1, best_fitness


def random_search(
    lts1,
    lts2,
    alpha_range: Tuple[float, float],
    beta_range: Tuple[float, float],
    omega_range: Tuple[float, float],
    gamma_range: Tuple[float, float],
    tournament_size_range: Tuple[int, int],
    elitism_rate_range: Tuple[float, float],
    local_sim_threshold_range: Tuple[float, float],
    many_to_many_threshold_range: Tuple[float, float],
    mutation_rate_range: Tuple[float, float],
    crossover_rate_range: Tuple[float, float],
    n_iter: int = 30,
    population_size: int = 50,
    generations: int = 40,
    seed: Optional[int] = None,
) -> Tuple[Dict[str, float], float]:
    """
    Returns: (best_params_dict, best_f1)
    """
    rng = random.Random(seed)

    best_score: float = -1.0
    best_params: Optional[Dict[str, float]] = None

    for i in range(n_iter):
        alpha = rng.uniform(*alpha_range)
        beta = rng.uniform(*beta_range)
        omega = rng.uniform(*omega_range)
        gamma = rng.uniform(*gamma_range)
        tournament_size = rng.randint(*tournament_size_range)
        elitism_rate = rng.uniform(*elitism_rate_range)
        local_sim_threshold = rng.uniform(*local_sim_threshold_range)
        many_to_many_threshold = rng.uniform(*many_to_many_threshold_range)
        mutation_rate = rng.uniform(*mutation_rate_range)
        crossover_rate = rng.uniform(*crossover_rate_range)

        f1, best_fitness = evaluate_params(
            lts1=lts1,
            lts2=lts2,
            alpha=alpha,
            beta=beta,
            omega=omega,
            gamma=gamma,
            tournament_size=tournament_size,
            elitism_rate=elitism_rate,
            local_sim_threshold=local_sim_threshold,
            many_to_many_threshold=many_to_many_threshold,
            population_size=population_size,
            generations=generations,
            mutation_rate=mutation_rate,
            crossover_rate=crossover_rate
        )

        print(
            f"Iter {i+1}/{n_iter}: "
            f"a={alpha:.3f} b={beta:.3f} o={omega:.3f} g={gamma:.3f} "
            f"local={local_sim_threshold:.3f} m2m={many_to_many_threshold:.3f} "
            f"-> F1={f1:.4f} (GA_fitness={best_fitness:.6f})"
        )

        if f1 > best_score:
            best_score = f1
            best_params = {
                "alpha": alpha,
                "beta": beta,
                "omega": omega,
                "gamma": gamma,
                "tournament_size": tournament_size,
                "elitism_rate": elitism_rate,
                "local_sim_threshold": local_sim_threshold,
                "many_to_many_threshold": many_to_many_threshold,
                "mutation_rate": mutation_rate,
                "crossover_rate": crossover_rate
            }

    if best_params is None:
        raise ValueError("Random search did not evaluate any parameter sets")

    print(
        "Best params (random search): "
        f"a={best_params['alpha']:.3f}, b={best_params['beta']:.3f},o={best_params['omega']:.3f}, g={best_params['gamma']:.3f}, "
        f"local={best_params['local_sim_threshold']:.3f}, m2m={best_params['many_to_many_threshold']:.3f} "
        f"with F1={best_score:.4f}"
    )

    return best_params, best_score