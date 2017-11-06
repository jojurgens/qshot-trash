import config
from qshot.apps.ms_project_sync import app as _app
from qshot.apps.ms_project_sync import sync
# Todo: make the various parts of this work on their own, without needing the app


#ms_task_names =
##ms_tasks = app.ms_tasks
##qs_tasks = app.qs_tasks
##NO_ID = []
##
###all_ms_tasks = app.ms_tasks.values() + app.tasklist.ms_task_orphans.values()

# get ALL Qshot tasks

def fix_qs_task_id(all_qs_tasks):
	qs_taskdict = {}
	for t in all_qs_tasks:
		# do some extra verification on Qs tasks. This should of course not be
		# done here, but just to be on the safe side
		if not t.asset:
			print 'No asset on', t.code

		if t.code != t.asset.code + '_' + t.step:
			print 'fuckdoodle', t

		key = t.asset.code,t.step


		if key in qs_taskdict:
			print 'fitte', key


		qs_taskdict[key] = t

	all_ms_tasks =
	ms_taskdict = {}


	ORPHANS_GALORE = {}
	for mtask in all_ms_tasks:
		key = mtask.Name, mtask.get_step().lower()

		if key not in qs_taskdict:
			print 'FUCK', key
			ORPHANS_GALORE[key] = mtask
			mtask.qs_task_code = 'FUCKFAIL'


		else:
			print key, qs_taskdict[key].code
			ms_taskdict[key] = (mtask, qs_taskdict[key])


	# organize by asset name, step

	for key in sorted(ms_taskdict.keys()):
		(mst, qst) = ms_taskdict[key]
		print mst.Name, mst.get_step(), mst.qs_task_id, qst.id


		mst.qs_task_id = qst.id
		mst.qs_task_code = qst.code


def find_duplicate_tasks():
	pass


if __name__=='__main__':
	app = _app.MsSyncApp()
	app.load('Asset', 'kutoppen', diff=False)
	all_qs_tasks = app.find('Task', projectname='kutoppen', link_type='Asset')
	all_ms_tasks = app.ms_tasks.values() + app.tasklist.ms_task_orphans
	fix_qs_task_id(app)