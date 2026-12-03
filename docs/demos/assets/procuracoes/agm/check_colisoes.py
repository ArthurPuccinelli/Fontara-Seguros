"""Confere que o manifest só ADICIONA itens: nenhuma key/nome de tipo ou campo pode já existir no catálogo da conta.

Uso: python3 -I check_colisoes.py <custom-catalog.json> [<standard-catalog.json>] [manifest.json]
Sai com código 1 se houver colisão.
"""
import json
import os
import sys


def nomes(obj, acc):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ('key', 'displayName', 'label', 'name', 'id') and isinstance(v, str):
                acc.add(v.strip().casefold())
            nomes(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            nomes(v, acc)
    return acc


here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
manifest_path = next((a for a in args if a.endswith('manifest.json')), os.path.join(here, 'agreement-manager-manifest.json'))
catalogos = [a for a in args if a != manifest_path]
existentes = set()
for c in catalogos:
    nomes(json.load(open(c, encoding='utf-8')), existentes)
m = json.load(open(manifest_path, encoding='utf-8'))
novos = [(t['key'], t['displayName']) for t in m['customAgreementTypes']] + [(f['key'], f['displayName']) for f in m['fields']]
colisoes = [(k, n) for k, n in novos if k.casefold() in existentes or n.casefold() in existentes]
print(f'{len(existentes)} nomes no catálogo; {len(novos)} itens novos no manifest')
for k, n in colisoes:
    print(f'  COLISÃO: {k} / {n}')
print('OK: somente adições' if not colisoes else 'PARE: renomeie os itens acima')
sys.exit(1 if colisoes else 0)
