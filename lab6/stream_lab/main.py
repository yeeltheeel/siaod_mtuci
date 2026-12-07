from data import *
from random import Random

events = generate_events()

# 1
class BloomFilter:
	def __init__(self, m, k):
		self.m = m
		self.k = k
		self.bits = bytearray((m + 7) // 8)

	def add(self, key): 
		pass

	def contains(self, key):
		pass

# 2
from collections import Counter
exact = Counter(e["user_id"] for e in events)

class CountSketch:
	def __init__(self, d, w, seed=2026):
		self.d = d
		self.w = w
		self.table = [[0] * self.w for _ in range(self.d)]

	def add(self, key, delta=1): 
		pass

	def estimate(self, key):
		pass

# 3
class HyperLogLog:
	def __init__(self, p):
		self.p = p

	def add(self, key): 
		pass

	def count(self):
		pass

# 4
class KLLSketch:
	def __init__(self, k, seed=2026):
		self.k = k
		self.rng = Random(seed)
		self.levels = []

	def add(self, value): 
		pass

	def quantile(self, q):
		pass

	def stored_count(self):
		pass

# 5
class SkipList:
	def __init__(self):
		self.level = 1
		self.size = 0

	def insert(self, key, value): 
		pass

	def search(self, key): 
		pass

	def delete(self, key): 
		pass

	def items(self):
		pass

print('ok')
