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
def qshot_2_ms():
	from qshot.config_tasks import STEPS3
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
			key =  (s.seqname, t.step)
			seqStepUsr_shots.setdefault(key, {})
			seqStepUsr_shots[key].setdefault(t.usernames, [])
			seqStepUsr_shots[key][t.usernames].append(s)
	tissefanten = sorted(seqStepUsr_shots.keys())

	## fill gaps
	##seq_step = {}
	##for (seqname, step, usernames), shots in seqStepUsr_shots.items():
	##	seq_step.setdefault((seqname, step), [])
	##	seq_step[(seqname, step)].append(shots)


	seq_steps_sorted = {}
	for key in sorted(seqStepUsr_shots.keys()):
		(seqname, step) = key
		if step in ('vfx','fx','render'):
			continue
		if len(seqStepUsr_shots[key])==1:
			# single entry for this seq
			user = seqStepUsr_shots[key].keys()[0]

			summed_status, all_statuses = _get_summed_status(shots, step)
			if summed_status=='rdy':
				summed_status, all_statuses = _get_summed_status(shots, step)
			line = '5003s-{seqname}_{step}\t{user}\t{seqname}\t{step}\t{summed_status}\t{all_statuses}'.format(**locals())
		else:
			# separate entries per assigned user
			for usernames, shots in seqStepUsr_shots[key].items():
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
				summed_status, all_statuses = _get_summed_status(shots, step)

				line = '5003s-{seqname}({shot_ranges})_{step}\t{user}\t{seqname}\t{step}\t{summed_status}\t{all_statuses}'.format(**locals())
				#print line

		# put this into YET another dict, in order to sort by step
		seq_steps_sorted.setdefault(seqname, {})
		if not STEPS3['Shot'].get(step):
			print 'Skip', step
			continue
		seq_steps_sorted[seqname].setdefault(STEPS3['Shot'][step], {})
		if len(seqStepUsr_shots[key])==1:
			seq_steps_sorted[seqname][STEPS3['Shot'][step]][seqname] = line
		else:
			seq_steps_sorted[seqname][STEPS3['Shot'][step]][shotnums[0]] = line

	lines = ['Name\tResource_Names\tSequence\tStep\Status\tAll Statuses']
	for seqname in sorted(seq_steps_sorted.keys()):
		for step in sorted(seq_steps_sorted[seqname], key=lambda x: x.weight):
			for num in sorted(seq_steps_sorted[seqname][step]):
				print seq_steps_sorted[seqname][step][num]
				lines.append(seq_steps_sorted[seqname][step][num])
	from qshot import Path
	Path(__file__.replace('.py','.csv')).append_date(now=True).write('\n'.join(lines))


def _get_summed_status(shots, step):
	step_tasks = []
	all_statuses = ''
	for s in shots:
		step_task = [t for t in s.tasks if t.step==step]
		if step_task:
			step_tasks.append(step_task[0].status)
	summed_status = list(set(step_tasks))
	if not summed_status:
		summed_status = 'n/a'
	elif len(summed_status)==1:
		summed_status = summed_status[0]
	else:
		summed_status = 'ip'
		all_statuses = ' '.join(step_tasks)
	return summed_status, all_statuses


if __name__=='__main__':
	qshot_2_ms()

"""
5003s-q002.0(1-12)_anim	Vibeke Cleaverley	q002.0
5003s-q002.0(13-25)_anim	Morten Overlie	q002.0
                   5003s-q002.0(13-25)_block	Morten Overlie	q002.0
				   5003s-q002.0(1-12)_block	Vibeke Cleaverley	q002.0

5003s-q002.5(1-23)_anim	Yaprak Morali	q002.5
5003s-q002.5(24-37)_anim	Vibeke Cleaverley	q002.5

5003s-q002.5(24-37)_block	Vibeke Cleaverley	q002.5
5003s-q002.5(1-23)_block	Yaprak Morali	q002.5
5003s-q002.5(5-6)_layout	Liliana Swirska	q002.5
5003s-q002.5(1-4,7-37)_layout	Marius Vibe	q002.5
5003s-q002.5(1)_render		q002.5
5003s-q002.5(2-37)_render	Raymond Kreppene	q002.5
5003s-q015.0(1-2)_render		q015.0
5003s-q015.0(3-7)_render	Raymond Kreppene	q015.0
5003s-q015.5(2-3)_render		q015.5
5003s-q015.5(4-20)_render	Raymond Kreppene	q015.5
5003s-q029.5(1-11)_render		q029.5
5003s-q029.5(12-16)_render	Borja Veganzones	q029.5
5003s-q001.0_layout	Marius	q001.0
5003s-q001.0_block	Olve	q001.0
5003s-q001.0_anim	Olve	q001.0
5003s-q001.0_light		q001.0
5003s-q001.0_render	Raymond	q001.0
5003s-q001.0_vfx	Frode	q001.0
5003s-q001.0_comp		q001.0
5003s-q002.0_layout	Marius	q002.0
5003s-q002.0(1-12)_block	Vibeke Cleaverley	q002.0  ip/apr   ip(4)/apr(10)
5003s-q002.0(1-12)_anim	Vibeke Cleaverley	q002.0
5003s-q002.0_light	None	q002.0
5003s-q002.0_render	Borja	q002.0
5003s-q002.5(1-4,7-37)_layout	Marius Vibe	q002.5
5003s-q002.5(1-23)_block	Yaprak Morali	q002.5
5003s-q002.5(1-23)_block	Yaprak Morali	q002.5
5003s-q002.5(1-23)_anim	Yaprak Morali	q002.5
5003s-q002.5_light	Raymond	q002.5
5003s-q002.5(2-37)_render	Raymond Kreppene	q002.5
5003s-q002.5_vfx		q002.5  omt
5003s-q002.5_comp		q002.5 wtg
5003s-q003.0_layout	Marius	q003.0
5003s-q003.0_block	David	q003.0
5003s-q003.0_anim	David	q003.0
5003s-q003.0_light		q003.0
5003s-q003.0_render		q003.0
5003s-q003.0_vfx		q003.0
5003s-q003.0_comp		q003.0
5003s-q004.0_layout	Marius	q004.0
5003s-q004.0_block	Olve	q004.0
5003s-q004.0_anim	Olve	q004.0
5003s-q004.0_light		q004.0
5003s-q004.0_render		q004.0
5003s-q004.0_vfx		q004.0
5003s-q004.0_comp		q004.0
5003s-q005.0_layout	Marius	q005.0
5003s-q005.0_block	Morten	q005.0
5003s-q005.0_anim	Morten	q005.0
5003s-q005.0_light	Raymond	q005.0
5003s-q005.0_render	Raymond	q005.0
5003s-q005.0_vfx		q005.0
5003s-q005.0_comp		q005.0
5003s-q006.0_layout	Marius	q006.0
5003s-q006.0_block	David	q006.0
5003s-q006.0_anim	David	q006.0
5003s-q006.0_light		q006.0
5003s-q006.0_render	Raymond	q006.0
5003s-q006.0_vfx		q006.0
5003s-q006.0_comp		q006.0
5003s-q008.0_layout	Marius	q008.0
5003s-q008.0_block	Olve	q008.0
5003s-q008.0_anim	Olve	q008.0
5003s-q008.0_light		q008.0
5003s-q008.0_render	Borja	q008.0
5003s-q008.0_vfx		q008.0
5003s-q008.0_comp		q008.0
5003s-q008.4_layout	Marius	q008.4
5003s-q008.4_block	Dani	q008.4
5003s-q008.4_anim	Dani	q008.4
5003s-q008.4_light		q008.4
5003s-q008.4_render	Borja	q008.4
5003s-q008.4_vfx		q008.4
5003s-q008.4_comp		q008.4
5003s-q008.7_layout	Marius	q008.7
5003s-q008.7_block	Olve	q008.7
5003s-q008.7_anim	Olve	q008.7
5003s-q008.7_light		q008.7
5003s-q008.7_render	Borja	q008.7
5003s-q008.7_vfx		q008.7
5003s-q008.7_comp		q008.7
5003s-q010.0_layout	Marius	q010.0
5003s-q010.0_block	Dani	q010.0
5003s-q010.0_anim	Dani	q010.0
5003s-q010.0_light		q010.0
5003s-q010.0_render		q010.0
5003s-q010.0_vfx		q010.0
5003s-q010.0_comp		q010.0
5003s-q011.0_layout	Marius	q011.0
5003s-q011.0_block	Vibeke	q011.0
5003s-q011.0_anim	Vibeke	q011.0
5003s-q011.0_render	Borja	q011.0
5003s-q012.0_layout	Marius	q012.0
5003s-q012.0_block	David	q012.0
5003s-q012.0_anim	David	q012.0
5003s-q012.0_light		q012.0
5003s-q012.0_render	Borja	q012.0
5003s-q012.0_vfx		q012.0
5003s-q012.0_comp		q012.0
5003s-q015.0_layout	Marius	q015.0
5003s-q015.0_block	Yaprak	q015.0
5003s-q015.0_anim	Yaprak	q015.0
5003s-q015.0_light		q015.0
5003s-q015.0(3-7)_render	Raymond Kreppene	q015.0
5003s-q015.0_vfx		q015.0
5003s-q015.0_comp		q015.0
5003s-q015.5_layout	Marius	q015.5
5003s-q015.5_block	Yaprak	q015.5
5003s-q015.5_anim	Yaprak	q015.5
5003s-q015.5_light		q015.5
5003s-q015.5(4-20)_render	Raymond Kreppene	q015.5
5003s-q015.5_vfx		q015.5
5003s-q015.5_comp		q015.5
5003s-q016.0_layout	Marius	q016.0
5003s-q016.0_block	Dani	q016.0
5003s-q016.0_anim	Dani	q016.0
5003s-q016.0_light		q016.0
5003s-q016.0_render	Raymond	q016.0
5003s-q016.0_vfx		q016.0
5003s-q016.0_comp		q016.0
5003s-q016.5_layout	Marius	q016.5
5003s-q016.5_block	Dani	q016.5
5003s-q016.5_anim	Dani	q016.5
5003s-q016.5_light		q016.5
5003s-q016.5_render	Raymond	q016.5
5003s-q016.5_vfx		q016.5
5003s-q016.5_comp		q016.5
5003s-q019.0_layout	Marius	q019.0
5003s-q029.0_layout	Marius	q029.0
5003s-q029.0_block	Dani	q029.0
5003s-q029.0_anim	Dani	q029.0
5003s-q029.0_light		q029.0
5003s-q029.0_render		q029.0
5003s-q029.0_vfx		q029.0
5003s-q029.0_comp		q029.0
5003s-q029.5_layout	Marius	q029.5
5003s-q029.5_block	Oyvind	q029.5
5003s-q029.5_anim	Oyvind	q029.5
5003s-q029.5_light		q029.5
5003s-q029.5(12-16)_render	Borja Veganzones	q029.5
5003s-q029.5_vfx		q029.5
5003s-q029.5_comp		q029.5
5003s-q052.0_layout	Marius	q052.0
5003s-q052.0_block	Dani	q052.0
5003s-q052.0_anim	Dani	q052.0
5003s-q052.3_layout	Marius	q052.3
5003s-q052.3_block	Olve	q052.3
5003s-q052.3_anim	Olve	q052.3
5003s-q052.7_layout	Marius	q052.7
5003s-q052.7_block	Yaprak	q052.7
5003s-q052.7_anim	Yaprak	q052.7
5003s-q053.0_layout	Marius	q053.0
5003s-q053.0_block	Oyvind	q053.0
5003s-q053.0_anim	Oyvind	q053.0
5003s-q059.0_layout	Marius	q059.0
5003s-q059.0_block	Morten	q059.0
5003s-q059.0_anim	Morten	q059.0
5003s-q059.0_light		q059.0
5003s-q059.0_render		q059.0
5003s-q059.0_vfx		q059.0
5003s-q059.0_comp		q059.0
5003s-q071.0_layout	Marius	q071.0
5003s-q071.0_block	Yaprak	q071.0
5003s-q071.0_anim	Yaprak	q071.0
5003s-q086.0_layout	Marius	q086.0
5003s-q086.0_block		q086.0
5003s-q086.0_anim		q086.0
5003s-q086.0_light		q086.0
5003s-q086.0_render		q086.0
5003s-q086.0_vfx		q086.0
5003s-q086.0_comp		q086.0

"""