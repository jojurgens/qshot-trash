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

def run(what, function, **args):
	function(**args)

if __name__=='__main__':
	what = sys.argv[1:]
	tm = time.time()
	#qshot.LoggedInUser.set_user('qclean(%s)' % what[0])

	if 'task_set_thumbnail_asset' in what or what[0]=='all':
		run('task_set_thumbnail_asset', maint.task_set_thumbnail_asset)

	if 'task_set_thumbnail_shot' in what or what[0]=='all':
		run('task_set_thumbnail_shot', maint.task_set_thumbnail_shot)

	if 'note_set_thumbnail' in what or what[0]=='all':
		run('note_set_thumbnail', maint.note_set_thumbnail)

	if 'cleanup_task_users' in what or what[0]=='all': 
		run('cleanup_task_users', maint.cleanup_task_users)
##
	if 'cleanup_projectname' in what or what[0]=='all':
		run('cleanup_projectname', maint.cleanup_projectname)

	if 'task_set_note_count' in what or what[0]=='all':
		run('task_set_note_count', maint.task_set_note_count)

##	if 'solan_puppet_count' in what or what[0]=='all':
##		maint.solan_puppet_count()

	if 'update_sequence_summaries' in what or what[0]=='all':
		run('update_sequence_summaries', maint.update_sequence_summaries)

	if 'note_set_links' in what or what[0]=='all':
		run('note_set_links', maint.note_set_links)

##	if 'cleanup_files' in what or what[0]=='all':
##		maint.cleanup_files('knutsen', events=True)
##
##	if 'set_seq_tasks' in what or what[0]=='all':
##		import qshot.sql._maintenance.set_seq_tasks as set_seq_tasks
##		print 'Imported module',set_seq_tasks
##		set_seq_tasks.run('knutsen')
##		set_seq_tasks.run('solan2')

	if 'sm_set_animator_dop' in what or what[0]=='all':
		run('sm_set_animator_dop', maint.sm_set_animator_dop)

##	if 'set_shoot_dates' in what or what[0]=='all':
##		import qshot.apps.sm_footage.set_shoot_dates as dates
##		dates.main()
##
##	if 'set_main_take' in what or what[0]=='all':
##		import qshot.apps.sm_footage.set_main_take as maintake
##		maintake.set_main_take()
##
##	#if 'solan_set_master' in what or what[0]=='all':
##	#	maint.solan_set_master()

	print 'Ran %s in %s seconds' % (what[0], round(time.time()-tm, 3))

	print '-'*80
	for k, v in maint.TIMING.items():
		print v, k
	print '-'*80