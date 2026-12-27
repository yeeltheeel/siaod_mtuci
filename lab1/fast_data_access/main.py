import timeit as tmt
from time import perf_counter
from random import randint
import heapq as hp
from hash_table import HashTable
from binary_heap import MinHeap

BIG_NUM = int(1e5)
N = int(1e3)
A = int(1e2)

def get_time(stmt, setup="pass", n=BIG_NUM):
	return tmt.timeit(stmt, setup=setup, number=n)

# 2
def linear_search(numbers, target):
	for i in range(len(numbers)):
		if numbers[i] == target:
			return i
	return -1

array_int = [randint(-A, A) for i in range(BIG_NUM)]

t0 = perf_counter()
for i in range(1000):
	i = array_int[0]
	i = array_int[BIG_NUM // 2]
	i = array_int[-1]
t_index = perf_counter() - t0
print("index_access(x1000)={:.6f}".format(t_index))

targets = [array_int[0], array_int[BIG_NUM // 2], array_int[-1], 10 ** 9]
for tgt in targets:
	st = perf_counter()
	idx = linear_search(array_int, tgt)
	dt = perf_counter() - st
	print("linear_search: target={} index={} elapsed={:.6f}s".format(
		tgt, idx, dt
	))

# 3
def id_search(values, target):
	for val in values:
		if val[0] == target:
			return val[1]
	return -1

array_dict = [(i, randint(-A, A)) for i in range(BIG_NUM)]
st = 0
md = BIG_NUM // 2
fn = BIG_NUM - 1
id_search(array_dict, st)
id_search(array_dict, md)
id_search(array_dict, fn)

new_dict = dict(array_dict)

for tgt in (st, md, fn):
	t0 = perf_counter()
	r1 = id_search(array_dict, tgt)
	t_list = perf_counter() - t0

	t0 = perf_counter()
	r2 = new_dict.get(tgt)
	t_dict = perf_counter() - t0
	print("id={}: list={} ({:.6f}s) dict={} ({:.6f}s)".format(
		tgt,
		r1, t_list,
		r2, t_dict
	))

q = N
ids = [randint(0, N - 1) for _ in range(q)]

t0 = perf_counter()
for i in ids:
	id_search(array_dict, i)
t_list_total = perf_counter() - t0

t0 = perf_counter()
for i in ids:
	new_dict.get(i)
t_dict_total = perf_counter() - t0

print("query_count={}: list={:.6f}s dict={:.6f}s".format(
	q, t_list_total, t_dict_total
))

# 4
print('hash({}) = {}\nhash({}) = {}\nhash({}) = {}\nhash({}) = {}\nhash({}) = {}'.format(
	0, hash(0), 
	5, hash(5), 
	-5, hash(-5), 
	'aaaaaa', hash('aaaaaa'),
	'uwu', hash('uwu')
))

def bucket_index(key, table_size):
	return hash(key) % table_size

table_size = 10
sample_keys = list(range(30)) + [f"key_{i}" for i in range(30)]
print("indexes:")
buckets = {}
for k in sample_keys:
	b = bucket_index(k, table_size)
	buckets.setdefault(b, []).append(k)
	print("{} -> {}".format(k, b))

print("collisions:")
for b, ks in buckets.items():
	if len(ks) > 1:
		print("bucket{}: {}".format(b, ks))

# 5
ht = HashTable(10)
vals = ["a", "b", "c"]
for i in range(3):
	ht.set(vals[i], 10 * (i + 1))

target_bucket = ht.bucket("a")
colliding = []
for i in range(N):
	k = "k({})".format(i)
	if ht.bucket(k) == target_bucket and k not in vals:
		colliding.append(k)
		if len(colliding) >= 2:
			break
for k in colliding:
	ht.set(k, randint(1, 100))

for i, chain in enumerate(ht.empty_array_list):
	if chain:
		print("bucket[{}]={}".format(i, chain))

print("get({})={}\nget({})={}\nget({})={}".format(
	vals[0], ht.get(vals[0]),
	vals[1], ht.get(vals[1]),
	'missing', ht.get('missing')
))
print("remove({})={}\nget({})={} (after remove)".format(
	vals[1], ht.remove(vals[1]),
	vals[1], ht.get(vals[1]),
))
		 
# 6
n_keys = 500
keys = [randint(0, 10 ** 9) for _ in range(n_keys)]
for size in (10, 100, 1000):
	ht = HashTable(size)
	for k in keys:
		ht.set(k, 1)
	print("m={}: n={} load_factor={:.3f} collision_count={} max_chain={}".format(
		size, ht.elem_counter, 
		ht.load_factor(), ht.collision_count(),
		ht.max_chain_length()
	))

# 7
array = [2, 5, 7, 9, 11, 10, 15] 
heap = MinHeap(array)
for i, v in enumerate(heap.data):
	p = heap.get_parent(i)
	l = heap.get_left(i)
	r = heap.get_right(i)
	parent_val = heap.data[p] if i > 0 else None
	left_val = heap.data[l] if l < len(heap.data) else None
	right_val = heap.data[r] if r < len(heap.data) else None
	print("i={}: value={} parent={} left={} right={}".format(
		i, v, parent_val, left_val, right_val
	))

# 8
heap = MinHeap()
for v in (10, 4, 7, 1, 9, 3):
	heap.push(v)
	print("push({}) -> data={}, root={}".format(
		v, heap.data, heap.data[0]
	))

# 9
heap = MinHeap([10, 4, 7, 1, 9, 3])
out = []
while heap.data:
	out.append(heap.pop())
print("out_order: {}".format(out))

# 10
heap = []
hp.heapify(heap)
tasks = [
	(2, "task_1"),
	(1, "task_2"),
	(3, "task_3"),
	(1, "task_4"),
	(2, "task_5"),
	(4, "task_6"),
	(3, "task_7"),
	(1, "task_8"),
]
for p, t in tasks:
	hp.heappush(heap, (p, t))

print("all tasks:")
while heap:
	p, t = hp.heappop(heap)
	print("priority={}: {}".format(p, t))

heap2 = []
vals = [(1, "b"), (1, "a"), (1, "v")]
for p, t in vals:
	hp.heappush(heap2, (p, t))
print("order: {}".format(
	[hp.heappop(heap2) for _ in range(3)]
))

counter = 0
heap3 = []
for p, t in vals:
	hp.heappush(heap3, (p, counter, t))
	counter += 1
print("counter_order: {}".format(
	[hp.heappop(heap3) for _ in range(3)]
))

# 11
array_int = [randint(-A, A) for i in range(BIG_NUM)]
for K in [10, 100, 1000]:
	t0 = perf_counter()
	top_k = sorted(array_int, reverse=True)[:K]
	dt = perf_counter() - t0
	print("k={}: elapsed={:.6f}s, top-5={}".format(
		K, dt, top_k[:5]
	))

# 12
def top_k_heap(data, k):
	heap = []
	for value in data:
		if len(heap) < k:
			hp.heappush(heap, value)
		elif value > heap[0]:
			hp.heapreplace(heap, value)
	return sorted(heap, reverse=True)

array_int = [randint(-A, A) for _ in range(BIG_NUM)]
for K in (10, 100, 1000):
	t0 = perf_counter()
	res_heap = top_k_heap(array_int, K)
	t_heap = perf_counter() - t0

	t0 = perf_counter()
	res_sort = sorted(array_int, reverse=True)[:K]
	t_sort = perf_counter() - t0

	print("k={}: heap={:.6f} sort={:.6f}".format(
		K, t_heap, t_sort
	))

# 13
contestants = {}
review_queue = []
counter = 0

def add_contestant(cid, name, result):
	contestants[cid] = (name, result)
	print("add: contestant id={} name={} result={}".format(cid, name, result))

def update_contestant(cid, name=None, result=None):
	if cid not in contestants:
		print("error: contestant id={} not found".format(cid))
		return
	old_name, old_res = contestants[cid]
	contestants[cid] = (name if name is not None else old_name, result if result is not None else old_res)
	print("update: id={} -> value={}".format(cid, contestants[cid]))

def get_contestant(cid):
	val = contestants.get(cid)
	print("search: id={} -> value={}".format(cid, val))
	return val

def enqueue_review(priority, cid):
	global counter
	hp.heappush(review_queue, (priority, counter, cid))
	counter += 1
	print("queue: priority={} id={}".format(priority, cid))

def process_review():
	if not review_queue:
		print("queue is empty")
		return None
	priority, _, cid = hp.heappop(review_queue)
	print("check: priority={} id={}".format(priority, cid))
	return cid

def top_k_contestants(k):
	heap = []
	for cid, (name, result) in contestants.items():
		item = (result, cid, name)
		if len(heap) < k:
			hp.heappush(heap, item)
		elif result > heap[0][0]:
			hp.heapreplace(heap, item)
	return sorted(heap, reverse=True)

add_contestant(1, "Jane", 88.5)
add_contestant(2, "Jonathan", 92.0)
add_contestant(3, "Jonah", 95.5)
add_contestant(4, "Cecil ", 79.0)
add_contestant(5, "Spencer", 91.2)

update_contestant(4, result=81.5)
get_contestant(3)
get_contestant(99)

enqueue_review(2, 1)
enqueue_review(1, 2)
enqueue_review(3, 3)
enqueue_review(1, 4)

print("process queue:")
while review_queue:
	process_review()

print("top-3:")
i = 1
for result, cid, name in top_k_contestants(3):
	print("{}: contestant id={} name={} result={}".format(i, cid, name, result))
	i += 1
