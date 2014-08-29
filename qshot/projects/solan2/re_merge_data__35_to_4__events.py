from qshot.sql.helpers import execute

events = """SELECT entity_name, created_at, description
FROM eventlog WHERE USER='hugo' AND created_at > '2014-08-01'/* 00:00:00'*/
 ORDER BY entity_name"""
events = execute(events)

s4_seqs = execute('SELECT code from sequence where projectname = "solan2_animatic4"')
s4_seqs = [e['code'] for e in s4_seqs]

events
HUUUUGO = []
for e in events:
	seq = e['entity_name'].split('_')[0]
	if seq in s4_seqs:
		HUUUUGO.append(e)
for h in HUUUUGO:
	print '{created_at} - {entity_name}: {description}'.format(**h)
	print '*'*80
