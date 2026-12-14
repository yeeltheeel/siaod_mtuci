from data import *
from random import Random
from math import log, exp, ceil

events = generate_events()
SEED = 1

# 1
class BloomFilter:
	def __init__(self, m, k):
		self.m = m
		self.k = k
		self.bits = bytearray((m + 7) // 8)

	def _positions(self, key):
		h1 = hash64("bf1|" + str(key))
		h2 = hash64("bf2|" + str(key)) | 1
		for i in range(self.k):
			yield (h1 + i * h2) % self.m

	def _set(self, idx):
		self.bits[idx >> 3] |= 1 << (idx & 7)

	def _get(self, idx):
		return (self.bits[idx >> 3] >> (idx & 7)) & 1

	def add(self, key): 
		for idx in self._positions(key):
			self._set(idx)

	def contains(self, key):
		return all(self._get(idx) for idx in self._positions(key))

n_add = 8000
for m in (32768, 65536, 131072):
	bf = BloomFilter(m, 5)
	for e in events[:n_add]:
		bf.add(e["event_id"])
	fn = sum(not bf.contains(e["event_id"]) for e in events[:n_add])
	fp = sum(bf.contains(e["event_id"]) for e in events[n_add:])
	theory = (1 - exp(-5 * n_add / m)) ** 5
	print("bloom_filter: m={}, bytes={}, fn={}, fp_rate={}, theory={:.4f}".format(
		m, 
		len(bf.bits), 
		fn, 
		fp / (len(events) - n_add),
		(1 - exp(-5 * n_add / m)) ** 5
	))

# 2
from collections import Counter
exact = Counter(e["user_id"] for e in events)

class CountSketch:
	def __init__(self, d, w, seed=SEED):
		self.depth = d
		self.width = w
		self.seed = seed
		self.table = [[0] * self.width for _ in range(self.depth)]

	def _bucket_sign(self, key, row):
		bucket = hash64(f"cs_b|{self.seed}|{row}|{key}") % self.width
		sign = 1 if hash64(f"cs_s|{self.seed}|{row}|{key}") & 1 == 0 else -1
		return bucket, sign

	def add(self, key, delta=1): 
		for row in range(self.depth):
			bucket, sign = self._bucket_sign(key, row)
			self.table[row][bucket] += sign * delta

	def estimate(self, key):
		vals = []
		for row in range(self.depth):
			bucket, sign = self._bucket_sign(key, row)
			vals.append(sign * self.table[row][bucket])
		vals.sort()
		mid = len(vals) // 2
		if len(vals) % 2 == 1:
			return vals[mid]
		return (vals[mid - 1] + vals[mid]) // 2

d = 5
for width in (64, 256, 1024):
	cs = CountSketch(d, width)
	for e in events:
		cs.add(e["user_id"])
	errors = [abs(cs.estimate(u) - exact[u]) for u in exact]
	print("count_sketch(d={}): w={}, mae={}".format(
		d, width,
		sum(errors) / len(errors)
	))

# 3
class HyperLogLog:
	def __init__(self, p):
		self.p = p
		self.m = 1 << p
		self.registers = [0] * self.m

	def add(self, key): 
		h = hash64(key)
		index = h >> (64 - self.p) if self.p else 0
		L = 64 - self.p
		rest = h & ((1 << L) - 1)
		if rest == 0:
			rho = L + 1
		else:
			rho = L - rest.bit_length() + 1
		if rho > self.registers[index]:
			self.registers[index] = rho

	def count(self):
		m = self.m
		alpha = 0.7213 / (1 + 1.079 / m)
		Z = sum(2.0 ** (-r) for r in self.registers)
		E = alpha * m * m / Z
		V = self.registers.count(0)
		if E <= 2.5 * m and V > 0:
			E = m * log(m / V)
		return E

exact_unique = len(set(e["user_id"] for e in events))
for p in (6, 8, 10):
	hll = HyperLogLog(p)
	for e in events:
		hll.add(e["user_id"])
	est = hll.count()
	before = est
	for e in events:
		hll.add(e["user_id"])
	after = hll.count()
	print("hyper_log_log: p={}, m={}, estimate={:.2f}, exact={}, err={:.4f}, rep_unchanged={:.4f}".format(
		p, 1 << p,
		est, exact_unique,
		abs(est - exact_unique) / exact_unique,
		abs(after - before) < 1e-9
	))

# 4
class KLLSketch:
	def __init__(self, k, seed=SEED):
		self.k = k
		self.rng = Random(seed)
		self.levels = []

	def _capacity(self, i):
		H = len(self.levels) - 1
		return max(8, int(self.k * (2 / 3) ** (H - i)))

	def _compact(self, i):
		arr = sorted(self.levels[i])
		n = len(arr)

		if n % 2 == 0:
			off = self.rng.randint(0, 1)
			promoted = arr[off::2]
			remaining = []
		else:
			if self.rng.randint(0, 1) == 0:
				left = arr[0]
				rest = arr[1:]
			else:
				left = arr[-1]
				rest = arr[:-1]
			off = self.rng.randint(0, 1)
			promoted = rest[off::2]
			remaining = [left]

		self.levels[i] = remaining
		if promoted:
			while len(self.levels) <= i + 1:
				self.levels.append([])
			self.levels[i + 1].extend(promoted)

	def add(self, value): 
		if not self.levels:
			self.levels.append([])
		self.levels[0].append(value)

		while True:
			overflow = None
			for i in range(len(self.levels)):
				if len(self.levels[i]) > self._capacity(i):
					overflow = i
					break
			if overflow is None:
				break
			self._compact(overflow)

	def quantile(self, q):
		pairs = []
		for i, level in enumerate(self.levels):
			weight = 1 << i
			for value in level:
				pairs.append((value, weight))
		if not pairs:
			return None
		pairs.sort(key=lambda x: x[0])
		total = sum(w for _, w in pairs)
		if q <= 0:
			return pairs[0][0]
		if q >= 1:
			return pairs[-1][0]
		target = q * total
		cum = 0
		for value, weight in pairs:
			cum += weight
			if cum >= target:
				return value
		return pairs[-1][0]

	def stored_count(self):
		return sum(len(level) for level in self.levels)

durations = [e["duration_ms"] for e in events]
sorted_d = sorted(durations)
N = len(sorted_d)

def exact_q(q):
	idx = max(0, min(N - 1, ceil(q * N) - 1))
	return sorted_d[idx]

for k in (64, 128, 256):
	kll = KLLSketch(k)
	for v in durations:
		kll.add(v)
	mass = sum(len(l) * (1 << i) for i, l in enumerate(kll.levels))
	p50, p90, p95 = kll.quantile(0.50), kll.quantile(0.90), kll.quantile(0.95)
	print("kll_sketch: k={}, stored={}, mass={}\n\tp({})={}, exact={}\n\tp({})={}, exact={}\n\tp({})={}, exact={}".format(
		k, 
		kll.stored_count(),
		mass, 
		50, p50, exact_q(0.50),
		90, p90, exact_q(0.90), 
		95, p95, exact_q(0.95)
	))

# 5
class SkipList:
	def __init__(self):
		self.level = 1
		self.size = 0
		self.max_level = 12
		self.p = 0.5
		self.rng = Random(SEED)
		self.head = [None, None, [None] * self.max_level]

	def _random_level(self):
		lvl = 1
		while lvl < self.max_level and self.rng.random() < self.p:
			lvl += 1
		return lvl

	def insert(self, key, value): 
		update = [None] * self.max_level
		cur = self.head
		for i in range(self.level - 1, -1, -1):
			while cur[2][i] is not None and cur[2][i][0] < key:
				cur = cur[2][i]
			update[i] = cur
		nxt = cur[2][0]
		if nxt is not None and nxt[0] == key:
			nxt[1] = value
			return
		lvl = self._random_level()
		if lvl > self.level:
			for i in range(self.level, lvl):
				update[i] = self.head
			self.level = lvl
		node = [key, value, [None] * lvl]
		for i in range(lvl):
			node[2][i] = update[i][2][i]
			update[i][2][i] = node
		self.size += 1


	def search(self, key): 
		cur = self.head
		for i in range(self.level - 1, -1, -1):
			while cur[2][i] is not None and cur[2][i][0] < key:
				cur = cur[2][i]
		cur = cur[2][0]
		if cur is not None and cur[0] == key:
			return cur[1]
		return None

	def delete(self, key): 
		update = [None] * self.max_level
		cur = self.head
		for i in range(self.level - 1, -1, -1):
			while cur[2][i] is not None and cur[2][i][0] < key:
				cur = cur[2][i]
			update[i] = cur
		node = cur[2][0]
		if node is None or node[0] != key:
			return False
		for i in range(len(node[2])):
			update[i][2][i] = node[2][i]
		while self.level > 1 and self.head[2][self.level - 1] is None:
			self.level -= 1
		self.size -= 1
		return True

	def items(self):
		res = []
		cur = self.head[2][0]
		while cur is not None:
			res.append((cur[0], cur[1]))
			cur = cur[2][0]
		return res

rng = Random(2027)
first = events[:2000].copy()
rng.shuffle(first)
sl = SkipList()
for e in first:
	sl.insert(e["timestamp"], e["duration_ms"])

print("skip_list: search(0)={}, search(999)={}, search(1999)={}".format(
	sl.search(0),
	sl.search(999),
	sl.search(1999)
))
print("skip_list: search(5000)={} [missing]".format(
	sl.search(5000)
))
print("skip_list: delete(999)={}, search(999)={}".format(
	sl.delete(999), 
	sl.search(999)
))
keys = [k for k, _ in sl.items()]
print("skip_list: items_sorted={}, size={}".format(
	keys == sorted(keys),
	sl.size
))

# 6
print()

sl_ok = (
	sl.search(0) == events[0]["duration_ms"]
	and sl.search(1999) == events[1999]["duration_ms"]
	and sl.search(999) is None
	and keys == sorted(keys)
	and sl.size == 1999
)

m, k = 131072, 5
bf = BloomFilter(m, k)
n_add = 8000
for e in events[:n_add]:
	bf.add(e["event_id"])
fn = sum(not bf.contains(e["event_id"]) for e in events[:n_add])
fp = sum(bf.contains(e["event_id"]) for e in events[n_add:])
fp_pct = fp / (len(events) - n_add) * 100
print("bf : m={}, k={} & false={} & fp={:.2f}".format(
	m, k, 
	fn, 
	fp_pct
))

w, d = 1024, 5
cs = CountSketch(d, w)
for e in events:
	cs.add(e["user_id"])
errors = [abs(cs.estimate(u) - exact[u]) for u in exact]
mae = sum(errors) / len(errors)
print("cs : w={}, d={} & mae={:.4f}".format(
	w, d,
	mae
))

p = 10
hll = HyperLogLog(p)
for e in events:
	hll.add(e["user_id"])
est = hll.count()
exact_unique = len(set(e["user_id"] for e in events))
err_pct = abs(est - exact_unique) / exact_unique * 100
print("hll: p={} & est={:.2f} & err={:.4f}".format(
	p,
	est,
	err_pct
))

kk = 256
kll = KLLSketch(kk)
durations = [e["duration_ms"] for e in events]
for v in durations:
	kll.add(v)
p95 = kll.quantile(0.95)
stored = kll.stored_count()
sd = sorted(durations)
# exact_p95 = sd[ceil(0.95 * len(sd)) - 1]
print("kll: k={} & p95={} & saved={}".format(
	kk, 
	p95,
	stored
))

rng = Random(2027)
first = events[:2000].copy()
rng.shuffle(first)
sl = SkipList()
for e in first:
	sl.insert(e["timestamp"], e["duration_ms"])
ok = True
ok = ok and sl.search(0) == events[0]["duration_ms"]
ok = ok and sl.search(999) == events[999]["duration_ms"]
ok = ok and sl.search(1999) == events[1999]["duration_ms"]
ok = ok and sl.search(5000) is None
ok = ok and sl.delete(999) is True
ok = ok and sl.search(999) is None
ok = ok and sl.search(0) == events[0]["duration_ms"]
ok = ok and sl.search(1999) == events[1999]["duration_ms"]
keys = [key for key, _ in sl.items()]
ok = ok and keys == sorted(keys)
print("sl : p={}, max_level={} & check={}".format(
	0.5, 12, 
	ok
))
