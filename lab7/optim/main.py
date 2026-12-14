import os
import matplotlib.pyplot as plt 

LAST_HISTORY = {}

ASSETS = "../assets"
os.makedirs(ASSETS, exist_ok=True)

def save_fig(fig, name):
	path = os.path.join(ASSETS, f"{name}.jpg")
	fig.savefig(path, format="jpg", dpi=150, bbox_inches="tight")
	print(f"saved: {path}")

# 1
from random import randint, sample, random, seed as randseed, choices
from itertools import permutations
from math import hypot, isinf, isnan, exp
from time import perf_counter

MAX_CNT = 4000

cities_8 = [
	(5, 90), (35, 95), (80, 90), (95, 55),
	(80, 10), (30, 5), (5, 40), (50, 50)
]
cities_20 = [
	(5, 90), (35, 95), (70, 90), (95, 80),
	(85, 60), (98, 35), (85, 5), (60, 2),
	(35, 15), (8, 5), (2, 40), (18, 60),
	(46, 70), (62, 40), (40, 35), (18, 25),
	(60, 18), (75, 72), (30, 82), (50, 53)
]

def build_distance_matrix(cities):
	n = len(cities)
	d = [[-1.0] * n for _ in range(n)]
	for i in range(n):
		d[i][i] = 0.0
	for i in range(n):
		ci = cities[i]
		if ci is None:
			continue
		xi, yi = ci
		for j in range(i + 1, n):
			cj = cities[j]
			if cj is None:
				continue
			xj, yj = cj
			dist = hypot(xi - xj, yi - yj)
			d[i][j] = d[j][i] = dist
	return d 

def route_length(route, distances):
	n = len(route)
	total = 0.0
	for i in range(n):
		d = distances[route[i]][route[(i + 1) % n]]
		if d < 0:
			return float('inf')
		total += d
	return total 

def generate_route(n):
	return sample(range(n), n) 

def validate_route(route, n):
	return len(route) == n and set(route) == set(range(n)) 

def brute_force(cities, seed=None):
	n = len(cities)
	distances = build_distance_matrix(cities)
	best_route = None
	best_len = float('inf')
	count = 0
	for perm in permutations(range(1, n)):
		if perm[0] > perm[-1]:
			continue
		route = (0,) + perm
		L = route_length(route, distances)
		count += 1
		if L < best_len:
			best_route = route
			best_len = L
	return list(best_route), count

d8 = build_distance_matrix(cities_8)
d20 = build_distance_matrix(cities_20)

# L = 360.770468
print("cities_8: Lopt={:.6f}".format(
	route_length([0, 1, 2, 3, 4, 5, 6, 7], d8)
))
best_path, count = brute_force(cities_8) 
# Lmin = 352.307534, cnt=2520
Lopt8 = route_length(best_path, d8)
print("cities_8: Popt={} Lopt={:.6f}, count={}".format(
	best_path,
	Lopt8,
	count
))

# 2
def order_crossover(p1, p2):
	n = len(p1)
	a, b = sorted(sample(range(n), 2))
	child = [None] * n
	child[a:b+1] = p1[a:b+1]
	filled = set(child[a:b+1])
	idx, pos = (b + 1) % n, (b + 1) % n
	for _ in range(n):
		city = p2[idx]
		if city not in filled:
			while child[pos] is not None:
				pos = (pos + 1) % n
			child[pos] = city
			filled.add(city)
		idx = (idx + 1) % n
	return child

def swap_mutation(route):
	r = route.copy()
	i, j = sample(range(len(r)), 2)
	r[i], r[j] = r[j], r[i]
	return r

def tournament(population, fitness, k=3):
	idxs = sample(range(len(population)), k)
	return population[min(idxs, key=lambda i: fitness[i])]

def two_opt_candidate(route):
	n = len(route)
	while True:
		a, b = sorted(sample(range(n), 2))
		if b - a == n - 1:
			continue
		if a == 0 and b == n - 1:
			continue
		break
	cand = route.copy()
	cand[a:b+1] = reversed(cand[a:b+1])
	return cand

def genetic_alorithm(cities, P=40, G=99, p_c=0.9, p_m=0.2, k=3, e=2, seed=None):
	if seed is not None:
		randseed(seed)
	n = len(cities)
	distances = build_distance_matrix(cities)

	population = [generate_route(n) for _ in range(P)]
	fitness = [route_length(r, distances) for r in population]

	best_idx = min(range(P), key=lambda i: fitness[i])
	best_len = fitness[best_idx]
	best_route = population[best_idx].copy()

	hist_best, hist_avg = [best_len], [sum(fitness) / P]

	for _ in range(G):
		order = sorted(range(P), key=lambda i: fitness[i])
		new_pop = [population[order[i]].copy() for i in range(e)]

		while len(new_pop) < P:
			p1 = tournament(population, fitness, k)
			p2 = tournament(population, fitness, k)
			child = order_crossover(p1, p2) if random() < p_c else p1.copy()
			if random() < p_m:
				child = swap_mutation(child)
			new_pop.append(child)

		population = new_pop
		fitness = [route_length(r, distances) for r in population]

		idx = min(range(P), key=lambda i: fitness[i])
		if fitness[idx] < best_len:
			best_len = fitness[idx]
			best_route = population[idx].copy()

		hist_best.append(best_len)
		hist_avg.append(sum(fitness) / P)

	LAST_HISTORY["GA"] = (hist_best, hist_avg)

	return best_route, P * (G + 1)

best_path, count = genetic_alorithm(cities_8)
print("genetic: Popt={} Lopt={}, count={}".format(
	best_path,
	route_length(best_path, d8),
	count
))

fig, axes = plt.subplots(1, 2, figsize=(14, 4.5))
for ax, tag, cities in zip(axes, ("cities_8", "cities_20"), (cities_8, cities_20)):
    genetic_alorithm(cities, seed=0)
    hb, ha = LAST_HISTORY["GA"]
    ax.plot(hb, color="tab:blue", label="best")
    ax.plot(ha, color="tab:orange", label="mean")
    ax.set_xlabel("generation")
    ax.set_ylabel("tour len")
    ax.set_title("ga - {}".format(tag))
    ax.grid(True, alpha=0.3)
    ax.legend()
plt.tight_layout()
save_fig(fig, "graph2")
plt.close(fig)

# 3
def ant_alorithm(cities, M=20, K=200, alpha=1, beta=2, rho=0.3, Q=100, seed=None):
	if seed is not None:
		randseed(seed)
	n = len(cities)
	distances = build_distance_matrix(cities)

	hist_best = []

	pheromone = [[1.0] * n for _ in range(n)]
	for i in range(n):
		pheromone[i][i] = 0.0

	best_route, best_len = None, float('inf')

	for _ in range(K):
		routes, lengths = [], []
		for _ in range(M):
			start = randint(0, n - 1)
			route = [start]
			visited = {start}
			stuck = False

			while len(route) < n:
				i = route[-1]
				candidates = [j for j in range(n) if j not in visited and distances[i][j] >= 0]
				if not candidates:
					stuck = True
					break
				weights = [pheromone[i][j] ** alpha / distances[i][j] ** beta for j in candidates]
				nxt = choices(candidates, weights=weights)[0]
				route.append(nxt)
				visited.add(nxt)

			if stuck:
				routes.append(None)
				lengths.append(float('inf'))
			else:
				routes.append(route)
				lengths.append(route_length(route, distances))

		for r, L in zip(routes, lengths):
			if r is not None and L < best_len:
				best_len, best_route = L, r.copy()

		for i in range(n):
			for j in range(n):
				if i != j:
					pheromone[i][j] *= (1 - rho)

		for r, L in zip(routes, lengths):
			if r is None or isinf(L):
				continue
			dep = Q / L
			for k_ in range(n):
				a_, b_ = r[k_], r[(k_ + 1) % n]
				pheromone[a_][b_] += dep
				pheromone[b_][a_] += dep

		hist_best.append(best_len)

	LAST_HISTORY["ACO"] = (hist_best,)
	
	return best_route, M * K

best_path, count = ant_alorithm(cities_8)
print("ant: Popt={} Lopt={:.6f}, count={}".format(
	best_path,
	route_length(best_path, d8),
	count
))

fig, axes = plt.subplots(1, 2, figsize=(14, 4.5))
for ax, tag, cities in zip(axes, ("cities_8", "cities_20"), (cities_8, cities_20)):
    ant_alorithm(cities, seed=0)
    (hb,) = LAST_HISTORY["ACO"]
    ax.plot(hb, color="tab:green")
    ax.set_xlabel("iteration")
    ax.set_ylabel("record")
    ax.set_title("aco - {}".format(tag))
    ax.grid(True, alpha=0.3)
    ax.legend()
plt.tight_layout()
save_fig(fig, "graph3")
plt.close(fig)

# 4
def simulated_annealing_algorithm(cities, T0=50, alpha=0.998, K=3999, seed=None):
	if seed is not None:
		randseed(seed)
	n = len(cities)
	distances = build_distance_matrix(cities)

	route = generate_route(n)
	cur_len = route_length(route, distances)
	best_route, best_len = route.copy(), cur_len

	hist_cur, hist_best = [cur_len], [best_len]

	T = T0
	for _ in range(K):
		cand = two_opt_candidate(route)
		cand_len = route_length(cand, distances)
		dE = cand_len - cur_len

		if isnan(dE):
			accept = True
		elif dE <= 0 or random() < exp(-dE / T):
			accept = True
		else:
			accept = False

		if accept:
			route, cur_len = cand, cand_len
			if cur_len < best_len:
				best_len, best_route = cur_len, route.copy()
		T *= alpha

		hist_cur.append(cur_len)
		hist_best.append(best_len)

	LAST_HISTORY["SA"] = (hist_cur, hist_best)

	return best_route, 1 + K

best_path, count = simulated_annealing_algorithm(cities_8)
print("simulated_annealing: Popt={} Lopt={:.6f}, count={}".format(
	best_path,
	route_length(best_path, d8),
	count
))

fig, axes = plt.subplots(1, 2, figsize=(14, 4.5))
for ax, tag, cities in zip(axes, ("cities_8", "cities_20"), (cities_8, cities_20)):
    simulated_annealing_algorithm(cities, seed=0)
    hb, ha = LAST_HISTORY["SA"]
    ax.plot(hb, color="tab:red", alpha=0.5, label="current")
    ax.plot(ha, color="tab:red", label="best")
    ax.set_xlabel("step")
    ax.set_ylabel("length")
    ax.set_title("sa - {}".format(tag))
    ax.grid(True, alpha=0.3)
    ax.legend()
plt.tight_layout()
save_fig(fig, "graph4")
plt.close(fig)

# 5
N = 10
SEEDS = list(range(10))
algos = [
	brute_force, 
	genetic_alorithm, 
	ant_alorithm, 
	simulated_annealing_algorithm
]

def measure_build_time(cities, K=5):
    t0 = perf_counter()
    for _ in range(K):
        build_distance_matrix(cities)
    return (perf_counter() - t0) / K

def get_time(func, seeds, cities, matr, Lopt, K=10):
	per_call = []
	results = []
	paths = []
	mt = measure_build_time(cities)

	for seed in seeds:
		st = perf_counter()
		path, cnt = func(cities, seed=seed)
		fn = perf_counter()
		per_call.append(fn - st - mt) # sec
		paths.append(path)
		results.append(route_length(path, matr))

	eps = None
	if Lopt is not None and Lopt > 0:
		eps = sum((L - Lopt) / Lopt for L in results) / len(results) * 100.0
	return {
		"avg": sum(per_call) / len(per_call),
		"best": min(results),
		"mean": sum(results) / len(results),
		"worst": max(results),
		"eps": eps,
		"results": results,
		"paths": paths
	}

print()
for i in range(len(algos)):
	res = get_time(algos[i], SEEDS, cities_8, d8, Lopt8)
	print("{:.6f} & {:.6f} & {:.6f} & {:.6f} & {:.6f} \\\\\\hline".format(
		res["best"],
		res["mean"],
		res["worst"],
		res["avg"],
		res["eps"]
	))

print()
stats20 = []
for i in range(1, len(algos)):
	res = get_time(algos[i], SEEDS, cities_20, d20, 0)
	stats20.append((algos[i].__name__, res))
	print("{:.6f} & {:.6f} & {:.6f} & {:.6f} \\\\\\hline".format(
		res["best"],
		res["mean"],
		res["worst"],
		res["avg"]
	))

def plot_route(ax, cities, path, title, color="tab:blue"):
	xs = [cities[i][0] for i in path] + [cities[path[0]][0]]
	ys = [cities[i][1] for i in path] + [cities[path[0]][1]]
	ax.plot(xs, ys, "-o", color=color, markersize=5)
	for i, (x, y) in enumerate(cities):
		ax.annotate(str(i), (x, y), fontsize=8, ha="right")
	ax.set_aspect("equal")
	ax.grid(True, alpha=0.3)
	ax.set_title(title)

fig, axes = plt.subplots(1, 3, figsize=(18, 6))
for ax, (name, res) in zip(axes, stats20):
	best_idx = res["results"].index(res["best"])
	best_path = res["paths"][best_idx]
	plot_route(ax, cities_20, best_path,"{}: L={:.4f}".format(name, res["best"]))
plt.tight_layout()
save_fig(fig, "map5")
plt.close(fig)
