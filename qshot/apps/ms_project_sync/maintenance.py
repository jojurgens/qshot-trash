##import config
##import app as _app
##import sync3 as sync
### Todo: make the various parts of this work on their own, without needing the app
##
##
###ms_task_names =
####ms_tasks = app.ms_tasks
####qs_tasks = app.qs_tasks
####NO_ID = []
####
#####all_ms_tasks = app.ms_tasks.values() + app.tasklist.ms_task_orphans.values()
##
### get ALL Qshot tasks
##
##def fix_qs_task_id(all_ms_tasks, all_qs_tasks):
##	qs_taskdict = {}
##	for t in all_qs_tasks:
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
##			print 'fitte', key
##
##
##		qs_taskdict[key] = t
##
##	ms_taskdict = {}
##	ORPHANS_GALORE = {}
##
##	for mtask in all_ms_tasks:
##		key = mtask.Name, mtask.get_step().lower()
##
##		if key not in qs_taskdict:
##			print 'FUCK', key
##			ORPHANS_GALORE[key] = mtask
##			mtask.qs_task_code = 'FUCKFAIL'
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
##		mst.qs_task_code = qst.code
##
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
####	all_qs_tasks = app.find('Task', projectname='kutoppen', link_type='Asset')
####	##all_ms_tasks = app.ms_tasks.values() + app.tasklist.ms_task_orphans
####	fix_qs_task_id(app.ms.ms_tasks_all, )


