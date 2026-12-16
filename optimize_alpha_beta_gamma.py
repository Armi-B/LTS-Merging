import itertools
import random
from typing import Iterable, Tuple, Optional

try:
    from GA_V6 import GA_main
except ImportError as e:
    raise ImportError(
        "GA_main and fitness_function_v4 must be available in your PYTHONPATH."
    )

# Example evaluation function
def evaluate_params(
    lts1,
    lts2,
    alpha: float,
    beta: float,
    gamma: float,
    population_size: int = 50,
    generations: int = 40,
) -> Tuple[float, float]:

    similarity_cache = {}
    # Run the GA once
    best_chromosome, best_fitness = GA_main(
        similarity_cache=similarity_cache,
        lts1=lts1,
        lts2=lts2,
        population_size=population_size,
        generations=generations,
        alpha=alpha,
        beta=beta,
        gamma=gamma,
    )
    # Compute the ground truth of matching states: strip suffixes from ids
    p1_base = {s.id.replace("_p1", "") for s in lts1.states}
    p2_base = {s.id.replace("_p2", "") for s in lts2.states}
    common_states = p1_base.intersection(p2_base)
    ground_truth = {(f"{s}_p1", f"{s}_p2") for s in common_states}
    predicted_set = {
        (lts1.states[i1].id, lts2.states[i2].id)
        for i1, i2 in best_chromosome
    }
    
    # Calculate precision, recall and F1
    tp = len(predicted_set & ground_truth)
    fp = len(predicted_set - ground_truth)
    fn = len(ground_truth - predicted_set)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return f1, best_fitness


def grid_search(
    lts1,
    lts2,
    alpha_values: Iterable[float],
    beta_values: Iterable[float],
    gamma_values: Iterable[float],
    population_size: int = 50,
    generations: int = 40,
) -> Tuple[Tuple[float, float, float], float]:
    """Perform an exhaustive search over all combinations of alpha, beta and gamma.

    Returns the combination that yields the highest F1‑score and its score.
    """
    best_score: float = -1.0
    best_params: Optional[Tuple[float, float, float]] = None
    for alpha, beta, gamma in itertools.product(alpha_values, beta_values, gamma_values):
        f1, _ = evaluate_params(lts1, lts2, alpha, beta, gamma, population_size, generations)
        print(f"alpha={alpha:.3f} beta={beta:.3f} gamma={gamma:.3f} -> F1={f1:.4f}")
        if f1 > best_score:
            best_score = f1
            best_params = (alpha, beta, gamma)
    if best_params is None:
        raise ValueError("No parameter combinations were evaluated")
    print(f"Best params (grid search): alpha={best_params[0]}, beta={best_params[1]}, gamma={best_params[2]} with F1={best_score:.4f}")
    return best_params, best_score


def random_search(
    lts1,
    lts2,
    alpha_range: Tuple[float, float],
    beta_range: Tuple[float, float],
    gamma_range: Tuple[float, float],
    n_iter: int = 30,
    population_size: int = 50,
    generations: int = 40,
    seed: Optional[int] = None,
) -> Tuple[Tuple[float, float, float], float]:

    rng = random.Random(seed)
    best_score: float = -1.0
    best_params: Optional[Tuple[float, float, float]] = None
    for i in range(n_iter):
        alpha = rng.uniform(*alpha_range)
        beta = rng.uniform(*beta_range)
        gamma = rng.uniform(*gamma_range)
        f1, _ = evaluate_params(lts1, lts2, alpha, beta, gamma, population_size, generations)
        print(f"Iter {i+1}/{n_iter}: alpha={alpha:.3f} beta={beta:.3f} gamma={gamma:.3f} -> F1={f1:.4f}")
        if f1 > best_score:
            best_score = f1
            best_params = (alpha, beta, gamma)
    if best_params is None:
        raise ValueError("Random search did not evaluate any parameter sets")
    print(f"Best params (random search): alpha={best_params[0]:.3f}, beta={best_params[1]:.3f}, gamma={best_params[2]:.3f} with F1={best_score:.4f}")
    return best_params, best_score