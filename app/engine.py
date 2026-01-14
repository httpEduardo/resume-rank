import math
import re
from collections import Counter

TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return TOKEN_RE.findall(text.lower())


class BM25:
    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.doc_freq = Counter()
        self.doc_lens = []
        self.avgdl = 0
        self.docs = []

    def fit(self, docs):
        self.docs = docs
        self.doc_lens = []
        self.doc_freq = Counter()
        for doc in docs:
            tokens = set(tokenize(doc))
            self.doc_freq.update(tokens)
            self.doc_lens.append(len(tokenize(doc)))
        self.avgdl = sum(self.doc_lens) / len(self.doc_lens) if self.doc_lens else 0

    def score(self, query, doc_idx):
        tokens = tokenize(query)
        doc_tokens = Counter(tokenize(self.docs[doc_idx]))
        score = 0.0
        doc_len = self.doc_lens[doc_idx]
        for term in tokens:
            if term not in self.doc_freq:
                continue
            idf = math.log(1 + (len(self.docs) - self.doc_freq[term] + 0.5) / (self.doc_freq[term] + 0.5))
            freq = doc_tokens[term]
            denom = freq + self.k1 * (1 - self.b + self.b * doc_len / self.avgdl)
            score += idf * (freq * (self.k1 + 1)) / denom if denom else 0
        return score
