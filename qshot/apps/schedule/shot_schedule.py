import qshot.lib.helpers as h
from qconfig.naming import shotnum
from qshot.sql.model import Shot
shots = Shot.find(Shot.projectname=='knutsen',
                  joinedload=['tasks'])
shots_by_seqs_n_task = {}# dict((s.seqname, []) for s in shots)
for s in shots:
	for t in s.shots_by_seqs_n_task:
		key =  (s.seqname, t.step, t.usernames)
		shots_by_seqs_n_task.setdefault(key, [])
		shots_by_seqs_n_task[key].append(s)

for (s.seqname, t.step, t.usernames), shots in shots_by_seqs_n_task.items():
	shotnums = map(shotnum, shots)
	shot_ranges = h.range_str(shotnums)
	name = '5003s-{seqname}({shot_ranges})'.format(**locals())

	print name, s.seqname, t.step, t.usernames,

for q in seqs:
	for q in seqs:
		seqname	= q.code
		shots = sorted([s.code for s in q.shots if not s.retired])
		if not shots:
			shotname = 's000.0'
		elif len(shots)==1:
			shotname  = shots[0][7:]
		else:
			a, b = int(shots[0][8:11]), int(shots[-1][8:11])
			shotname = '({0}-{1})'.format(a,b)

		for step in ('layout','block','anim','light','comp'):
			print '5003s_{seqname}_{shotname}_{step}'.format(**locals())
##from qshot.api.shot import find
##
##shots = find(projectname=='knutsen',
##			 joinedload=['tasks'])
##
##for s in shots: