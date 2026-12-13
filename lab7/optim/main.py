import os
import matplotlib.pyplot as plt 

ASSETS = "../assets"
os.makedirs(ASSETS, exist_ok=True)

def save_fig(fig, name):
    path = os.path.join(ASSETS, f"{name}.jpg")
    fig.savefig(path, format="jpg", dpi=150, bbox_inches="tight")
    print(f"saved: {path}")

# 1

from random import randint, sample
from itertools import permutations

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
	pass 

def route_length(route, distances):
	pass 

def generate_route(n):
	pass 

def validate_route(route, n):
	pass 

# random.sample()
# itertools.permutations

L = 0 # 360.770468
Lopt = 0 # 352.307534

# 2

def genetic_alorithm(cities, P=40, G=99, p_c=0.9, p_m=0.2, k=3, e=2):
	pass

# 3
def ant_alorithm(cities, M=20, K=200, alpha=1, beta=2, rho=0.3, Q=100):
	pass

# 4
def spark_alorithm(cities, T0=50, alpha=0.998, K=3999):
	pass

# 5
N = 10
seed = randint(0, 9)

print('ok')
