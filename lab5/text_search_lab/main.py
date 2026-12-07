import re

def tokenize(text):
	return re.findall(r"[а-яёa-z0-9]+", text.lower())

data = [
	"Быстрая доставка и удобное приложение. Доставка без задержек.",
	"Доставка задержалась, но поддержка помогла.",
	"Удобное приложение и быстрый поиск товаров.",
	"Плохая поддержка и медленная доставка.",
	"Отличное качество товара, быстрая доставка.",
	"Удобный интерфейс, но поиск работает медленно.",
	"Быстрая доставка, хороший сервис и поддержка.",
	"Поиск товаров удобный, качество отличное.",
	"Поддержка быстро решила проблему с заказом.",
	"Доставка быстрая, но качество упаковки плохое."
]

# 1
def  naive_search(text, pattern):
	positions = []
	n, m = len(text), len(pattern)
	if m == 0 or m > n:
		return positions
	for i in range(n - m + 1):
		j = 0
		while j < m and text[i + j] == pattern[j]:
			j += 1
		if j == m:
			positions.append(i)
	return positions


def prefix_function(pattern):
	m = len(pattern)
	pi = [0] * m
	j = 0
	for i in range(1, m):
		while j > 0 and pattern[i] != pattern[j]:
			j = pi[j - 1]
		if pattern[i] == pattern[j]:
			j += 1
		pi[i] = j
	return pi

def kmp_search(text, pattern):
	positions = []
	n, m = len(text), len(pattern)
	if m == 0 or m > n:
		return positions
	pi = prefix_function(pattern)
	j = 0
	for i in range(n):
		while j > 0 and text[i] != pattern[j]:
			j = pi[j - 1]
		if text[i] == pattern[j]:
			j += 1
		if j == m:
			positions.append(i - m + 1)
			j = pi[j - 1]
	return positions

main_str = "абабаба"  
sub_str = "аба"  
print("naive: {}\nkmp: {}".format(
	naive_search(main_str, sub_str),
	kmp_search(main_str, sub_str)
))

query = "доставка"
for i, review in enumerate(data):
	text = review.lower()
	naive_positions = naive_search(text, query)
	kmp_positions = kmp_search(text, query)
	print("comment_id={}: naive={}, kmp={}".format(
		i, 
		naive_positions, 
		kmp_positions
	))
	# assert naive_positions == kmp_positions 

# 2
class Trie:
	def __init__(self):
		self.root = {}
		self.END = "$"

	def insert(self, word):
		node = self.root
		for ch in word:
			node = node.setdefault(ch, {})
		if self.END in node:
			return False
		node[self.END] = True
		return True 

	def search(self, word):
		node = self.root
		for ch in word:
			if ch not in node:
				return False
			node = node[ch]
		return self.END in node

	def starts_with(self, prefix):
		node = self.root
		for ch in prefix:
			if ch not in node:
				return False
			node = node[ch]
		return True

	def suggest(self, prefix):
		node = self.root
		for ch in prefix:
			if ch not in node:
				return []
			node = node[ch]	
		result = []

		def dfs(current, path):
			if self.END in current:
				result.append(prefix + path)	
			for ch, child in current.items():
				if ch == self.END:
					continue
				dfs(child, path + ch)

		dfs(node, "")
		return sorted(result)[:5]

unique = sorted({w for text in data for w in tokenize(text)})
trie = Trie()
for w in unique:
	trie.insert(w)

print("search: 'доставка'={}, 'достав'={}".format(
	trie.search("доставка"),
	trie.search("достав")
))

print("starts_with 'дост'={}\nsuggest 'дост'={}".format(
	trie.starts_with("дост"),
	trie.suggest("дост")
))

# 3
def phrase_search(query):
	query_tokens = tokenize(query)
	if not query_tokens:
		return []
	result = []
	for doc_id, doc in enumerate(data):
		doc_tokens = tokenize(doc)
		phrase_length = len(query_tokens)
		for start in range(len(doc_tokens) - phrase_length + 1):
			if doc_tokens[start:start + phrase_length] == query_tokens:
				result.append(doc_id)
				break
	return result

query = "доставка поддержка"
query1 = "быстрая доставка"
query2 = "поиск товаров"

print("phrase_search: '{}'={}, '{}'={}, '{}'={}".format(
	query, phrase_search(query),
	query1, phrase_search(query1),
	query2, phrase_search(query2)
))

# 4
from math import log as ln

N = len(data)

def tf(t, d):
	return tokenize(data[d]).count(t)

def df(t):
	return sum(1 for comm in data if t in tokenize(comm))

def idf(t, N):
	return ln((N + 1) / (df(t) + 1)) + 1

def score(d, q):
	q_tokens = tokenize(q) if isinstance(q, str) else list(q)
	return sum(tf(t, d) * idf(t, N) for t in q_tokens)

query = "быстрая доставка"
ranked = sorted(
	((score(doc_id, query), doc_id) for doc_id in range(N)),
	key=lambda item: (-item[0], item[1])
)

# print("TF-IDF ranking for query: {}".format(query))
for relevance, doc_id in ranked[:3]:
	print("id={} score={} comment={}".format(
		doc_id,
		round(relevance, 4),
		data[doc_id]
	))
