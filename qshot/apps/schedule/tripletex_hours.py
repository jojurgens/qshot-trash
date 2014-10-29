import csv
from qshot import Path


csv.register_dialect('trupleshit', delimiter=';')


def read_csv(path):
    f = open(path, 'rt')
    reader = csv.reader(f, dialect='trupleshit')
    rows = [row for row in reader]
    data = []
    headers = rows[0]
    for row in rows[1:]:
        if any ([x in row[3] for x in ('anim_q', 'light_q', 'comp_q')]):
            data.append(dict(zip(headers, row)))

    seqs = {}
    for row in data:
        splat = row['Aktivitet'].split(' ')[1]
        step  = splat.split('_')[0]
        seq   = splat.split('_')[1]

        user  = row['Bruker'].split(' ')[1]
        seqs.setdefault(seq, {'total_hours':0})
        seqs[seq].setdefault(step, {'total_hours':0, 'days':[], 'text': []})
        seqs[seq][step].setdefault(user, {'days': [], 'total_hours': 0})
        row['username'] = row['Bruker'].split(' ')[1]
        row['Timer'] = row['Timer'].replace(',','.')

        entry = {'activity': row['Aktivitet'],
                 'user':     row['Bruker'],
                 'date':     row['Dato'],
                 'hours':    row['Timer'],
                 'text':     '{Dato} - {username}: {Timer} hours'.format(**row)}

        seqs[seq][step][user]['days'].append(entry)
        seqs[seq][step]['days'].append(entry)
        seqs[seq][step]['text'].append(entry['text'])
        hours = float(row['Timer'])
        seqs[seq][step][user]['total_hours'] += hours
        seqs[seq][step]['total_hours'] += hours
    return seqs

seqs = read_csv(r"C:\qvisten_pipeline\qshot-dev\qshot\apps\schedule\Timeoversikt.csv")

import qshot.sql.model as m
tasks = Task.find(m.Task.projectname=='knutsen', m.Task.step=='vfx')
for tit in tasks:
    tit.start_date = None
    tit.due_date
shots = m.Shot.find(m.Shot.projectname=='knutsen', joinedload=['tasks'])
for s in shots:
    seqhours = seqs.get(s.seqname)
    if seqhours:
        tasks = dict((t.step, t) for t in s.tasks)
        for step, step_entry in seqhours.items():
            task = tasks.get(step)
            if task:
                task.worked = round(step_entry['total_hours']/7.5,1)
                print task, task.worked

m.Task.commit()