#!/usr/bin/python
# -*- coding: utf-8-*-

##
##"""
##ANIM bid days genereres fra sekvensens lengde og en output på 4 sekunder pr. dag. Oppgi verdien i dager. (Siden vi ikke tracker BLOCK som et eget steg i Tripletex, hopper vi over den i første omgang her.) All tiden legges inn i ANIM, og det er ANIM som definerer sluttdato.
##
##LIGHT genereres fra (antall shots i sekvensen * 1,6)/ 7,5 for å få tallet i dager
## eks: 10 shots * 1,6 gir 16 timer / 7,5 gir BID DAYS: 2,13
##
##COMP genereres fra (antall shots i sekvensen * 1,2)/ 7,5
## eks 10 shots * 1,2 gir 12 timer / 7,5 gir BID DAYS: 1,6
##"""
##fps = 24
##for shot in shots.records:
##	frames = shot.cut_duration
##	for task in shot.tasks:
##		if task.step == 'anim':
##			frames_per_day = float(4 * 24) # seconds * frames
##			bid_days = shot.cut_duration / frames_per_day # framecount / frames per day
##			print shot.code, 'anim: %i frames, %s days' % (frames, round(bid_days, 2))
##
##		if task.step == 'anim':
##			frames_per_day = float(4 * 24) # seconds * frames
##			bid_days = shot.cut_duration / frames_per_day # framecount / frames per day
##			print shot.code, 'anim: %i frames, %s days' % (frames, round(bid_days, 2))
##
##shots_by_seq = {}
##for s in shots.records:
##	shots_by_seq.setdefault(s.seqname, [])
##	shots_by_seq[s.seqname].append(s)
##
##for seq, shotss in shots_by_seq.items():
##	for t
##s


##import csv
##csv.register_dialect('trupleshit', delimiter=';')
##from qshot import Path
##
##
def read_csv(path):
    """deprecated"""
    pass
##    f = open(path, 'rt')
##    reader = csv.reader(f, dialect='trupleshit')
##    rows = [row for row in reader]
##    data = []
##    headers = rows[0]
##    for row in rows[1:]:
##        if any ([x in row[3] for x in ('anim_q', 'light_q', 'comp_q')]):
##            data.append(dict(zip(headers, row)))
##
##    seqs = {}
##    for row in data:
##        splat = row['Aktivitet'].split(' ')[1]
##        step  = splat.split('_')[0]
##        seq   = splat.split('_')[1]
##
##        full_name  = row['full_name'] = row['Bruker'].partition(' ')[2]
##        username = full_name.split(' ')[0]
##
##        seqs.setdefault(seq, {'total_hours':0})
##        seqs[seq].setdefault(step, {'total_hours':0, 'days':[],
##                                    'text': [], 'users':{}, 'summary':[]})
##        seqs[seq][step]['users'].setdefault(username,
##                                            {'days': [], 'total_hours': 0, 'text':[]})
##        step_entry = seqs[seq][step]
##
##        row['Timer'] = row['Timer'].replace(',','.')
##        hours = float(row['Timer'])
##
##        row_data = {'activity': row['Aktivitet'],
##                 'user':     row['Bruker'],
##                 'date':     row['Dato'],
##                 'hours':    row['Timer'],
##                 'text':     '{Dato} - {full_name}: {Timer} hours'.format(**row)}
##
##        step_entry['users'][username]['days'].append(row_data)
##        step_entry['days'].append(row_data)
##        step_entry['text'].append(row_data['text'])
##        step_entry['users'][username]['total_hours'] += hours
##        #step_entry['users'][username]['text'].append(row_data['text'])
##        step_entry['total_hours'] += hours
##
##    for seq, data in seqs.items():
##        for step, step_entry in data.items():
##            if step == 'total_hours':
##                continue
##            for user,user_data in step_entry['users'].items():
##                summary = {
##                    'user':        user,
##                    'actual_days': len(user_data['days']),
##                    'days':        round(user_data['total_hours']/7.5, 1),
##                    'start':       user_data['days'][0]['date'],
##                    'end':         user_data['days'][-1]['date']
##                    }
##                step_entry['summary'].append(summary)
##                user
##            step_entry['days']    = sorted(step_entry['days'], key=lambda x: x['date'])
##            step_entry['summary'] = sorted(step_entry['summary'], key=lambda x: x['start'])
##
##    return seqs
##
##seqs = read_csv(r"C:\qvisten_pipeline\qshot-dev\qshot\apps\schedule\Timeoversikt.csv")
##
##import qshot.sql.model as m
##shots = m.Shot.find(m.Shot.projectname=='knutsen',
##                    m.Shot.seqname=='q003.0',
##                    joinedload=['tasks'])
##for s in shots:
##    seqhours = seqs.get(s.seqname)
##    if seqhours:
##        tasks = dict((t.step, t) for t in s.tasks)
##        for step, step_entry in seqhours.items():
##            task = tasks.get(step)
##            if task:
##                task.worked = round(step_entry['total_hours']/7.5,1)
##                if task.duration:
##                    task.remaning = round(task.duration - task.worked, 1)
##                metadata = {'days': step_entry['days'], 'summary': step_entry['summary']}
##                task._metadata = str(metadata)
##                print task, task.worked
##                combined_work = []
##
##
##m.Task.commit()