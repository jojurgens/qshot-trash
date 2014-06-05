# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------
if __name__=='__main__':
	from qshot.config_tasks import STEPS
	##steps = ['layout','block','anim','light']
	##Stepss = map(Step, steps)
	##print sorted(Stepss)
	import qshot.lib.helpers as h
	from qconfig.naming import shotnum
	from qshot.api._base import resolve_user
	from qshot.sql.model import Shot, User
	USERS = User.find()
	shots = Shot.find(Shot.projectname=='knutsen',
		              Shot.seqname!='q122222002.5',
		              joinedload=['tasks'])

	# put everything in dict keyed by ('seq', 'step', 'username')
	seqStepUsr_shots = {}
	all_shotnums = {}
	for s in shots:
		all_shotnums.setdefault(s.seqname, [])
		all_shotnums[s.seqname].append(shotnum(s))
		for t in s.tasks:
			key =  (s.seqname, t.step, t.usernames)
			seqStepUsr_shots.setdefault(key, [])
			seqStepUsr_shots[key].append(s)
	tissefanten = sorted(seqStepUsr_shots.keys())

	### fill gaps
	##seq_step = {}
	##for (seqname, step, usernames), shots in seqStepUsr_shots.items():
	##	seq_step.setdefault((seqname, step), [])
	##	seq_step[(seqname, step)].append(shots)


	seq_steps_sorted = {}
	for key in sorted(seqStepUsr_shots.keys()):
		(seqname, step, usernames) = key
		shots = seqStepUsr_shots[key]

		# each seq/step may have multiple artists working on the shots
		# get separate entries for each artist - eg
		#    5003s-q001.0(1-5)_anim > Frank
		#    5003s-q001.0(6-10)_anim > Ollie
		#
		# Some shots may have been retired, so we need to deal with that:
		# If shot 3 is gone, we dont want the text to be 1-2,4-5
		shotnums = map(shotnum, shots)
		full_range = range(shotnums[0], shotnums[-1]+1)

		if len(shotnums) != len(full_range):
			# inject any missing shot numbers in the current range
			for num in full_range:
				if num not in shotnums and num not in all_shotnums[seqname]:
					shotnums.append(num)

		shot_ranges = h.range_str(shotnums).replace(' ','')
		if usernames:
			user = resolve_user(usernames, USERS).name
		else:
			user = ''

		line = '5003s-{seqname}({shot_ranges})_{step}\t{user}'.format(**locals())

		# put this into YET another dict, in order to sort by step
		seq_steps_sorted.setdefault(seqname, {})
		seq_steps_sorted[seqname].setdefault(STEPS[step], {})
		seq_steps_sorted[seqname][STEPS[step]][shotnums[0]] = line

	for seqname in sorted(seq_steps_sorted.keys()):
		for step in sorted(seq_steps_sorted[seqname], key=lambda x: x.weight):
			for num in sorted(seq_steps_sorted[seqname][step]):
				print seq_steps_sorted[seqname][step][num]
	##	for q in seqs:
	##		seqname	= q.code
	##		shots = sorted([s.code for s in q.shots if not s.retired])
	##		if not shots:
	##			shotname = 's000.0'
	##		elif len(shots)==1:
	##			shotname  = shots[0][7:]
	##		else:
	##			a, b = int(shots[0][8:11]), int(shots[-1][8:11])
	##			shotname = '({0}-{1})'.format(a,b)
	##
	##		for step in ('layout','block','anim','light','comp'):
	##			print '5003s_{seqname}_{shotname}_{step}'.format(**locals())
	##from qshot.api.shot import find
	##
	##shots = find(projectname=='knutsen',
	##			 joinedload=['tasks'])
	##
	##for s in shots: