class HashTable:
	def __init__(self, bn=0):
		self.bucket_num = bn
		if bn > 0:
			self.empty_array_list = [[] for _ in range(bn)]
		else:
			self.empty_array_list = []
		self.elem_counter = 0

	def set(self, key, value):
		if self.bucket_num == 0:
			return
		idx = hash(key) % self.bucket_num
		chain = self.empty_array_list[idx]
		for i, (k, v) in enumerate(chain):
			if k == key:
				chain[i] = (key, value)
				return
		chain.append((key, value))
		self.elem_counter += 1

	def get(self, key):
		if self.bucket_num == 0:
			return None
		idx = hash(key) % self.bucket_num
		for k, v in self.empty_array_list[idx]:
			if k == key:
				return v
		return None

	def remove(self, key):
		if self.bucket_num == 0:
			return False
		idx = hash(key) % self.bucket_num
		chain = self.empty_array_list[idx]
		for i, (k, v) in enumerate(chain):
			if k == key:
				del chain[i]
				self.elem_counter -= 1
				return True
		return False

	def load_factor(self):
		if self.bucket_num > 0:
			return self.elem_counter / self.bucket_num
		return 0

	def collision_count(self):
		total = 0
		for chain in self.empty_array_list:
			if len(chain) > 1:
				total += len(chain) - 1
		return total

	def max_chain_length(self):
		if not self.empty_array_list:
			return 0
		return max(len(chain) for chain in self.empty_array_list)

	def bucket(self, key):
		return hash(key) % self.bucket_num
