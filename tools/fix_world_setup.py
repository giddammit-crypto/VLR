#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VLR — точечный фикс данных world-setup (CTD «Setting up game / Calculating Checksum»).

FIX-1  history/states (342 файла): строка `owner = WLD` в топ-уровне блока state
       переносится внутрь `history = { }`. Движок (StateHistory) читает владельца
       сценария ТОЛЬКО из history-блока; топ-уровневый owner игнорируется ->
       стейт бесхозен -> тихий краш при загрузке (см. сообщение commit WLD).
       Алгоритм ПОСТРОЧНЫЙ (без индексных вставок), с построчной верификацией.
FIX-2  history/countries: capital = X -> суходольная провинция стейта
       СОБСТВЕННОЙ страны (приоритет — VP-провинция). Море/озеро/чужой стейт =
       нарушение CountryManager/StateHistory (капитул вне территории страны).
       VLD: 6269 (VP стейта 253 — стейт ООБ и цели set_capital; замысел автора).
FIX-3  set_popularities: democratic -> democracy.
FIX-4  ruling_party / bookmark: democratic -> democracy.
FIX-5  ideology = despotism -> neutrality (despotism не токен движка HOI4).
FIX-6  events/vld_player_events.txt: set_capital = 253 -> set_capital = { state = 253 }.
FIX-7  common/ideas/medieval_trade.txt: категория trade_laws -> trade.
FIX-8  ai_strategy steppe_nomads: unit_ratio id = cavalry -> удалено
       (id обязан быть ИМЕНЕМ division_template; battalion-type невалиден).
FIX-9  Удаление BOM из всех .txt (протокол: скрипты = UTF-8 without BOM).
       Локализация .yml НЕ трогается (UTF-8 with BOM обязателен).

Запуск:  python3 tools/fix_world_setup.py   (идемпотентен)
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

def rd(p):
    return open(p, encoding='utf-8-sig').read()

def wr(p, s):
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)

def balanced(s):
    return s.count('{') == s.count('}')

# ---------- terrain provinces ----------
provs = {}
for line in open('tools/definition_1.14_backup.csv', encoding='utf-8'):
    p = [x.strip() for x in line.strip().split(';')]
    if len(p) >= 6:
        provs[int(p[0])] = p[4]

# ================= FIX-1: owner внутрь history =================
fixed1 = skipped1 = failed1 = 0
for fn in sorted(os.listdir('history/states')):
    if not fn.endswith('.txt'): continue
    path = 'history/states/' + fn
    txt = rd(path)
    lines = txt.split('\n')
    top_idx = next((i for i, l in enumerate(lines)
                    if re.match(r'^\towner\s*=\s*"?WLD"?\s*(?:#.*)?\s*$', l)), None)
    hist_idx = next((i for i, l in enumerate(lines)
                     if re.match(r'^\thistory\s*=\s*\{\s*\}\s*$', l)), None)
    if top_idx is None:
        skipped1 += 1
        continue
    if hist_idx is None:
        print(f'  !! {fn}: top-owner есть, но нет одиночной history = {{ }} — ВРУЧНУЮ')
        failed1 += 1
        continue
    # защита: owner должен встречаться ровно один раз (в топ-строке)
    owners = [i for i, l in enumerate(lines) if re.match(r'^\s*owner\s*=', l)]
    if owners != [top_idx]:
        print(f'  !! {fn}: неожиданные owner-строки {owners} — ВРУЧНУЮ')
        failed1 += 1
        continue
    del lines[top_idx]
    if hist_idx > top_idx: hist_idx -= 1
    lines[hist_idx:hist_idx+1] = ['\thistory = {', '\t\towner = WLD', '\t}']
    new = '\n'.join(lines)
    # верификация
    assert balanced(new), f'{fn}: скобки'
    assert len(re.findall(r'owner\s*=\s*WLD', new)) == 1, f'{fn}: owner'
    assert re.search(r'^\t?id\s*=', new, re.M) and 'provinces' in new, f'{fn}: структура'
    wr(path, new)
    fixed1 += 1
print(f'FIX-1: owner перенесён в history: {fixed1} (пропущено {skipped1}, вручную {failed1})')

# ================= FIX-2: capitals =================
states = {}
for fn in os.listdir('history/states'):
    if not fn.endswith('.txt'): continue
    txt = rd('history/states/' + fn)
    sid = int(fn.split('-')[0])
    m = re.search(r'history\s*=\s*\{', txt)
    depth = 0; i = m.end() - 1
    while i < len(txt):
        if txt[i] == '{': depth += 1
        elif txt[i] == '}':
            depth -= 1
            if depth == 0: break
        i += 1
    hb = txt[m.end():i]
    om = re.search(r'owner\s*=\s*"?([A-Z]{3})"?', hb)
    vp = None
    vpm = re.search(r'victory_points\s*=\s*\{([^}]*)\}', hb)  # мультстроковый блок
    if vpm:
        nums = re.findall(r'\d+', vpm.group(1))
        if nums: vp = int(nums[0])
    pm = re.search(r'provinces\s*=\s*\{([^}]*)\}', txt)
    plist = [int(x) for x in re.findall(r'\d+', pm.group(1))] if pm else []
    states[sid] = {'owner': om.group(1) if om else None, 'vp': vp, 'provs': plist}
missing = [s for s, d in states.items() if not d['owner']]
assert not missing, f'стейты без owner: {missing[:10]}'

def pick_capital(tag):
    if tag == 'VLD':
        return 6269  # VP стейта 253 (OOB/capital-стейт по замыслу автора)
    own_sorted = sorted(((sid, d) for sid, d in states.items() if d['owner'] == tag),
                        key=lambda x: x[0])
    for sid, d in own_sorted:          # приоритет: VP-провинция своего стейта
        if d['vp'] is not None and provs.get(d['vp']) == 'land':
            return d['vp']
    for sid, d in own_sorted:          # иначе первая суходольная провинция
        for p in d['provs']:
            if provs.get(p) == 'land':
                return p
    return None

changed2 = []
for fn in sorted(os.listdir('history/countries')):
    tag = fn[:3]
    p = 'history/countries/' + fn
    txt = rd(p)
    cm = re.search(r'^capital\s*=\s*(\d+)\s*$', txt, re.M)
    if not cm:
        print(f'  !! {fn}: нет capital'); continue
    old = int(cm.group(1))
    new = pick_capital(tag)
    if new is None:
        print(f'  !! {tag}: не найден подходящий capital'); continue
    if old != new:
        txt = txt[:cm.start()] + f'capital = {new}' + txt[cm.end():]
        changed2.append((tag, old, new))
    if tag == 'WLD':
        txt = re.sub(r'\noob\s*=\s*""\s*\n', '\n', txt)
    wr(p, txt)
print(f'FIX-2: капитализы исправлены: {len(changed2)} стран')
for t, o, n in changed2:
    print(f'  {t}: {o} -> {n}')

# ================= FIX-3/4/5: токены =================
n3 = 0
for fn in sorted(os.listdir('history/countries')):
    p = 'history/countries/' + fn
    txt = rd(p)
    orig = txt
    m = re.search(r'(set_popularities\s*=\s*\{)(.*?)(\n\})', txt, re.S)
    if m and re.search(r'^\s*democratic\s*=', m.group(2), re.M):
        block = re.sub(r'(\n\s*)democratic\s*=', r'\1democracy =', m.group(2))
        txt = txt[:m.start(2)] + block + txt[m.end(2):]
    if re.search(r'ruling_party\s*=\s*democratic\b', txt):
        txt = re.sub(r'(ruling_party\s*=\s*)democratic\b', r'\1democracy', txt)
    if 'ideology = despotism' in txt:
        txt = txt.replace('ideology = despotism', 'ideology = neutrality')
    if txt != orig:
        wr(p, txt); n3 += 1
p = 'common/characters/VLD.txt'
txt = rd(p)
if 'ideology = despotism' in txt:
    wr(p, txt.replace('ideology = despotism', 'ideology = neutrality'))
    n3 += 1
p = 'common/bookmarks/the_gathering_of_rus_880.txt'
txt = rd(p)
if re.search(r'ideology\s*=\s*democratic\b', txt):
    wr(p, re.sub(r'(ideology\s*=\s*)democratic\b', r'\1democracy', txt))
    n3 += 1
print(f'FIX-3/4/5: файлов с правками токенов: {n3}')

# ================= FIX-6: set_capital =================
p = 'events/vld_player_events.txt'
txt = rd(p)
if re.search(r'set_capital\s*=\s*253\s*\n', txt):
    wr(p, re.sub(r'\t\tset_capital\s*=\s*253\s*\n',
                 '\t\tset_capital = {\n\t\t\tstate = 253\n\t\t}\n', txt))
    print('FIX-6: set_capital -> { state = 253 }')

# ================= FIX-7: idea category =================
p = 'common/ideas/medieval_trade.txt'
txt = rd(p)
if re.search(r'^\s*trade_laws\s*=\s*\{', txt, re.M):
    wr(p, re.sub(r'(\n\t)trade_laws\s*=\s*\{', r'\1trade = {', txt))
    print('FIX-7: trade_laws -> trade')

# ================= FIX-8: ai unit_ratio =================
p = 'common/ai_strategy/steppe_nomads_strategy.txt'
txt = rd(p)
if 'type = unit_ratio' in txt:
    txt = re.sub(r'\n\s*ai_strategy\s*=\s*\{\s*type\s*=\s*unit_ratio[^\n]*\n', '\n', txt)
    wr(p, txt)
    print('FIX-8: невалидный unit_ratio удалён')

# ================= FIX-9: BOM strip =================
nbom = 0
for root, dirs, files in os.walk('.'):
    if '.git' in root: continue
    for f in files:
        if not f.endswith('.txt'): continue
        p = os.path.join(root, f)
        raw = open(p, 'rb').read()
        if raw.startswith(b'\xef\xbb\xbf'):
            open(p, 'wb').write(raw[3:])
            nbom += 1
print(f'FIX-9: BOM удалён из {nbom} .txt файлов')
print('DONE')
