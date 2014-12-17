import sys, time

# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
import qshot.sql._maintenance.maintenance as maint


if __name__=='__main__':
	what = sys.argv[1:]
	tm = time.time()
	qshot.LoggedInUser.set_user('qclean(%s)' % what[0])

	if 'task_set_thumbnail_asset' in what:
		maint.task_set_thumbnail_asset(events=False)

	if 'task_set_thumbnail_shot' in what:
		maint.task_set_thumbnail_shot(events=False)#['rulletrappen', 'solan2', 'hakkebakke_pilot']

	if 'note_set_thumbnail' in what:
		maint.note_set_thumbnail(events=False)

	if 'cleanup_task_users' in what: # ok
		maint.cleanup_task_users(events=True)

	if 'cleanup_projectname' in what:
		maint.cleanup_projectname(events=True)

	if 'task_set_note_count' in what:
		maint.task_set_note_count(events=True)

	if 'solan_puppet_count' in what:
		maint.solan_puppet_count()

	if 'update_sequence_summaries' in what:
		for prj in ('solan2', 'knutsen',
		            'solan2_animatic35', 'solan2_animatic4'): #, 'solan2_animatic3',   'pelle2', 'solan', 'big_buck_bunny', 'knerten2', 'knerten3'
			maint.update_sequence_summaries(prj, events=True)

	if 'note_set_links' in what:
		maint.note_set_links(events=True)

	if 'cleanup_files' in what:
		maint.cleanup_files('knutsen', events=True)

	if 'set_seq_tasks' in what:
		import qshot.sql._maintenance.set_seq_tasks as set_seq_tasks
		print 'Imported module',set_seq_tasks
		set_seq_tasks.run('knutsen')
		set_seq_tasks.run('solan2')

	if 'set_solan_animator_dop' in what:
		maint.set_solan_animator_dop()

	if 'set_shoot_dates' in what:
		import qshot.apps.sm_footage.set_shoot_dates as dates
		dates.main()

	if 'set_main_take' in what:
		import qshot.apps.sm_footage.set_main_take as maintake
		maintake.set_main_take_all()

	#if 'solan_set_master' in what:
	#	maint.solan_set_master()

	print 'Ran %s in %s seconds' % (what[0], round(time.time()-tm, 3))

##	print '-'*80
##	for k, v in TIMING.items():
##		print v, k
##	print '-'*80