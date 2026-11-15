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

# 2
class Trie:
	def __init__(self):
		self.root = {}

	def insert(self, word):
		res = False
		return res 
	
	def search(self, word):
		res = False
		return res
	
	def starts_with(self, prefix):
		res = False
		return res

	def suggest(self, prefix):
		pass

unique = sorted({w for text in data for w in tokenize(text)})
trie = Trie()
for w in unique:
	trie.insert(w)

# 3
def phrase_search(query):
	pass

query = "доставка поддержка"
query1 = "быстрая доставка"
query2 = "поиск товаров"

# 4
from math import log as ln

N = len(data)

def tf(t, d):
	return 0

def df(t):
	return 0

def idf(t, N):
	return ln((N + 1) / (df(t) + 1)) + 1

def score(d, q):
	return sum(tf(t, d) * idf(t) for t in q)

query = "быстрая доставка"
