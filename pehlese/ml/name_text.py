"""Turns names into letter codes. No PyTorch here, so the live server can stay small."""
import re, unicodedata
CH = "abcdefghijklmnopqrstuvwxyz " + "".join(chr(c) for c in range(0x0900, 0x0970))
IX = {c: i+1 for i, c in enumerate(CH)}; VOCAB = len(CH)+1; MAX = 32
def norm(s): return re.sub(r'\s+', ' ', re.sub(r'[^a-z\u0900-\u096f ]', ' ', unicodedata.normalize('NFC', s).lower())).strip()
def one(s): v = [IX[c] for c in norm(s)][:MAX]; return v+[0]*(MAX-len(v))
def encode(a, b): return one(a), one(b)
