def cfg_parser(file):
    file = open(file, encoding='utf-8').read().split('\n')
    res = {}
    for x in file:
        if x.startswith('###'):
            continue
        if x in ['\n', '', ' ']:
            continue
        xx = x.split(': ')
        if len(xx) > 1:
            if xx[1] == 'True':
                res[xx[0]] = True
            elif xx[1] == 'False':
                res[xx[0]] = False
            else:
                res[xx[0]] = xx[1]
    return res


ids12 = cfg_parser('1.12/items.cfg')
bkt12 = cfg_parser('1.12/items-bukkit.cfg')

ids16 = cfg_parser('1.16/items.cfg')
bkt16 = cfg_parser('1.16/items-bukkit.cfg')

chd = []

for x in ids12:
    if x not in chd:
        chd.append(x)
        if x in bkt12: b12 = '+'
        else: b12 = '-'
        if x in ids16: i16 = '+'
        else: i16 = '-'
        if x in bkt16: b16 = '+'
        else: b16 = '-'
        s = f'+|{b12}|{i16}|{b16}'
        if s != '+|+|+|+': print(x.ljust(50) + s)

for x in bkt12:
    if x not in chd:
        chd.append(x)
        if x in ids12: i12 = '+'
        else: i12 = '-'
        if x in ids16: i16 = '+'
        else: i16 = '-'
        if x in bkt16: b16 = '+'
        else: b16 = '-'
        s = f'{i12}|+|{i16}|{b16}'
        if s != '+|+|+|+': print(x.ljust(50) + s)

for x in ids16:
    if x not in chd:
        chd.append(x)
        if x in ids12: i12 = '+'
        else: i12 = '-'
        if x in bkt12: b12 = '+'
        else: b12 = '-'
        if x in bkt16: b16 = '+'
        else: b16 = '-'
        s = f'{i12}|{b12}|+|{b16}'
        if s not in ['+|+|+|+', '-|-|+|+']: print(x.ljust(50) + s)

for x in bkt16:
    if x not in chd:
        chd.append(x)
        if x in ids12: i12 = '+'
        else: i12 = '-'
        if x in bkt12: b12 = '+'
        else: b12 = '-'
        if x in ids16: i16 = '+'
        else: i16 = '-'
        s = f'{i12}|{b12}|{i16}|+'
        if s not in ['+|+|+|+', '-|-|+|+']: print(x.ljust(50) + s)