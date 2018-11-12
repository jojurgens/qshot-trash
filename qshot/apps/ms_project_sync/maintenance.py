import config
import app as _app
#import sync
### Todo: make the various parts of this work on their own, without needing the app
##
##
###ms_task_names =
####ms_tasks = app.ms_tasks
####qs_tasks = app.qs_tasks
####NO_ID = []
####
#####ms_tasks = app.ms_tasks.values() + app.tasklist.ms_task_orphans.values()
##
### get ALL Qshot tasks
##
##	# do some extra verification on Qs tasks. This should of course not be done
##	# here, but just to be on the safe side
##	for t in qs_tasks:
##		if not t.asset:
##			print 'No asset on', t.code
##		if t.code != t.asset.code + '_' + t.step:
##			print 'fuckdoodle', t
##		key = t.asset.code,t.step
##		if key in qs_taskdict:
##			print 'fitte', key
##		qs_taskdict[key] = t

def _get_stuff(projectname='', link_type='', ms_tasks=None, qs_tasks=None):
	if ms_tasks is None and qs_tasks is None:
		app = _app.MsSyncApp()
		app.load('Asset', projectname, diff=False,
			     active_only=False, visible_only=True)
		from qshot import api
		qs_tasks = api.find('Task', projectname=projectname, link_type=link_type)
		ms_tasks = app.ms.ms_tasks_all
	return ms_tasks, qs_tasks

def add_qs_task_id(projectname='', link_type='', ms_tasks=None, qs_tasks=None):
	"""Match tasks by name and assign Qshot id where missing"""
	ms_tasks, qs_tasks = _get_stuff(projectname, link_type, ms_tasks, qs_tasks)
	qs_taskdict = dict((t.code.lower(), t) for t in qs_tasks)

	mst_id   = [x for x in ms_tasks if x.qs_id]
	mst_none = [x for x in ms_tasks if not x.qs_id]

	for t in mst_none: # t = mst_none[0]
		#code = '%s_%s' % (t.Name.lower(), t.get_step().lower())
		code = t.get_code()
		qs_task = qs_taskdict.get(code)
		if not qs_task:
			print 'No match', code
		else:
			t.qs_id = t.id
	return mst_none

def validate_qs_id(projectname='', link_type='', ms_tasks=None, qs_tasks=None):
	"""
	Find MsTasks that have no tasks with matching code ({Name}_{step} in Ms),
	or whose id doesn not match the Qshot id for task with same code
	"""
	ms_tasks, qs_tasks = _get_stuff(projectname, link_type, ms_tasks, qs_tasks)
	qs_taskdict = dict((t.code.lower(), t) for t in qs_tasks)
	ms_orphans = []
	ms_id_mismatch = []
	qs_orphans = []
	for t in ms_tasks:
		code = t.get_code()
		qs_task = qs_taskdict.get(code)
		if not qs_task:
			print 'MS ORPHAN', code
			ms_orphans.append((code, t))
		elif t.qs_id != qs_task.id:
			print 'MS ID MISMATCH: %s - ms: %s, qs: %s' % (code, t.qs_id, qs_task.id)
			ms_id_mismatch.append((code, t.qs_id, t))
			t.qs_id = qs_task.id
	return ([x[1] for x in sorted(ms_orphans)],
	        [x[2] for x in sorted(ms_id_mismatch)])

def find_duplicates():
	ms_tasks, qs_tasks = _get_stuff('kutoppen', 'Asset')
	ms_tasks_dict = {}
	for t in ms_tasks:
		qs_id = t.qs_id
		ms_tasks_dict.setdefault(qs_id, [])
		ms_tasks_dict[qs_id].append(t)
	dupes = [x for x in ms_tasks_dict.values() if len(x)>1]
	for dupe_set in dupes:
		for d in dupe_set:
			d.Text5='dupe'
	dupes

if __name__=='__main__':
	#find_duplicates()
	ms_tasks, qs_tasks = _get_stuff('kutoppen', 'Asset')

	#no_task = add_qs_task_id('kutoppen', 'Asset', ms_tasks, qs_tasks)
	orphans, mismatch = validate_qs_id('kutoppen', 'Asset', ms_tasks, qs_tasks)
	for orph in orphans:
		orph.Text5='orphan'
	mismatch
"""
.\footage\*\shots\*\plate
.\footage\*\shots\*\plate_5k
.\footage\*\shots\*\output_comp
.\footage\*\shots\*\take\*.dgn\*\*backup
.\footage\*\shots\*\take\*.dgn\*\*feed
.\footage\*\shots\*\take\*.dgn\Tests
"""

##	for t in qs_tasks:
##		# do some extra verification on Qs tasks. This should of course not be
##		# done here, but just to be on the safe side
##		if not t.asset:
##			print 'No asset on', t.code
##
##		if t.code != t.asset.code + '_' + t.step:
##			print 'fuckdoodle', t
##
##		key = t.asset.code,t.step
##
##
##		if key in qs_taskdict:
##			print 'dcwfwfw', key
##
##
##		qs_taskdict[key] = t
##
##	ms_taskdict = {}
##	ORPHANS_GALORE = {}
##
##	for mtask in ms_tasks:
##		key = mtask.Name, mtask.get_step().lower()
##
##		if key not in qs_taskdict:
##			print 'FUCK', key
##			ORPHANS_GALORE[key] = mtask
##			mtask.qs_code = 'FUCKFAIL'
##
##
##		else:
##			print key, qs_taskdict[key].code
##			ms_taskdict[key] = (mtask, qs_taskdict[key])
##
##
##	# organize by asset name, step
##
##	for key in sorted(ms_taskdict.keys()):
##		(mst, qst) = ms_taskdict[key]
##		print mst.Name, mst.get_step(), mst.qs_task_id, qst.id
##
##
##		mst.qs_task_id = qst.id
##		mst.qs_code = qst.code
##



##def find_duplicate_tasks():
##	pass
##
##
##if __name__=='__main__':
##	app = _app.MsSyncApp()
##	app.load('Asset', 'kutoppen', diff=False,
##	         active_only=False, visible_only=True)
##	tasks_w_id = {}
##	tasks_dupe_no_id = {}
##	tasks_w_id_dupes = {}
##	task_orphans = {}
##	task_orphans_dupes = {}
##
##	for t in app.ms.ms_tasks_all:
##		name = t.Name + '_' + t.get_step()
##		if t.qs_id:
##			if name in tasks_w_id:
##				tasks_w_id_dupes[name] = t
##			else:
##				tasks_w_id[name] = t
##		else:
##			if name in tasks_w_id:
##				tasks_dupe_no_id[name] = t
##			elif name in task_orphans:
##				task_orphans_dupes[name] = t
##			else:
##				task_orphans[name] = t
##print """
##{ok:<3} tasks with Qshot id
##{dupe_no_id:<3} tasks with duplicate name/step and no Qshot id
##{ok_dupe:<3} duplicate tasks with Qshot id
##{nix:<3} tasks without Qshot id
##{nix_dupe:<3} duplicate tasks without Qshot id""".format(ok=len(tasks_w_id),
##                                                         dupe_no_id=len(tasks_dupe_no_id),
##                                                         ok_dupe=len(tasks_w_id_dupes),
##                                                         nix=len(task_orphans),
##                                                         nix_dupe=len(task_orphans_dupes))
##task_orphans
####	entity_names = [
####	qs_tasks = app.find('Task', projectname='kutoppen', link_type='Asset')
####	##ms_tasks = app.ms_tasks.values() + app.tasklist.ms_task_orphans
####	add_qs_task_id(app.ms.ms_tasks_all, )


