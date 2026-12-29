"""Packs text.md and the files in kit/ into the single guide file ../sole-mark.md"""
import os
here = os.path.dirname(os.path.abspath(__file__)); read = lambda p: open(os.path.join(here, p), encoding='utf-8').read()
t = read('text.md').rstrip() + '\n'
for f, kind in (('sole_mark.py', 'python'), ('page.html', 'html'), ('letters.txt', 'text')):
    b = read('kit/' + f).rstrip('\n'); assert '\n~~~~' not in b; t += f'\n### FILE: {f}\n\n~~~~{kind}\n{b}\n~~~~\n'
open(os.path.join(here, '..', 'sole-mark.md'), 'w', encoding='utf-8').write(t); print(len(t.encode()), 'bytes')
