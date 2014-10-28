import csv
from qshot import Path


csv.register_dialect('trupleshit', delimiter=';')

f = r"C:\qvisten_pipeline\qshot-dev\qshot\apps\schedule\Timeoversikt.csv"
f = open(f, 'rt')
reader = csv.reader(f, dialect='trupleshit')
rows = [row for row in reader]
data = []
headers = rows[0]
for row in rows[1:]:
    if any ([x in row[3] for x in ('anim_q', 'light_q', 'comp_q')]):
        data.append(dict(zip(headers, row)))
data

TRACK_USERS = True
seqs = {}
for row in data:
    splat = row['Aktivitet'].split(' ')[1]
    step  = splat.split('_')[0]
    seq   = splat.split('_')[1]

    if TRACK_USERS:
        user  = row['Bruker'].split(' ')[1]
        seqs.setdefault(seq, {})
        seqs[seq].setdefault(step, {})
        seqs[seq][step].setdefault(user, {'days': [], 'total_hours': 0})
        entry = seqs[seq][step][user]

    else:
        seqs.setdefault(seq, {})
        seqs[seq].setdefault(step, {'days': [], 'total_hours': 0})
        entry = seqs[seq][step]

    entry['days'].append({'Aktivitet': row['Aktivitet'],
                          'Bruker': row['Bruker'],
                          'Dato': row['Dato'],
                          'Timer': row['Timer']})
    entry['total_hours'] += float(row['Timer'].replace(',','.'))

data
#import qshot.sql.model as m
#shots = m.Shot.find(m.Shot.projectname=='knutsen', joinedload.