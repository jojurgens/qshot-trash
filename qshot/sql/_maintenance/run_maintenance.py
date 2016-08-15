import sys, time
import datetime as dt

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
from qshot import Path
import qshot.sql._maintenance.maintenance as maint

LOG = Path(r'S:\pipeline\qscripts\logs\maintenance\log.txt')\
    .append_date(now=True, format='%Y-%m-%d')

##def write_log(text, tm=None):
##	if tm:
##		#LOG.write(' - %s sec' % round(time.time()-tm, 3))
##	#LOG.write('\n%s - %s' % dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
##	return time.time()

COMMANDS = [
    #'refresh_takes_in_progress',
    'task_set_thumbnail_asset',
    'task_set_thumbnail_shot',
    'cleanup_task_users',
    'cleanup_projectname',
    'task_set_note_count',
    'solan_puppet_count',
    'update_sequence_summaries knutsen',
    'update_sequence_summaries solan2',
    'cleanup_files',
    'set_solan_animator_dop',
    'set_shoot_dates',
    'set_main_take',
##    'solan_set_master',
    'note_set_thumbnail',
    'note_set_thumbnail knutsen',
    'note_set_thumbnail solan2',
    'note_set_links',
    'note_set_links knutsen',
    'note_set_links solan2',
    'set_seq_tasks knutsen',
    'set_seq_tasks solan2']



if __name__=='__main__':
	print sys.argv
	tm = None
	what = sys.argv[1:]
	qshot.LoggedInUser.set_user('qclean(%s)' % what[0])

	if what!=['all']:
		now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
		LOG.write('\n%s - %s'  % (now, ' '.join(what)), append=True)

	TM = time.time()
##	if 'task_set_thumbnail_asset' in what or what==['all']:
##		#LOG.write('task_set_thumbnail_asset')
##		maint.task_set_thumbnail_asset(events=False)
##
##	if 'task_set_thumbnail_shot' in what or what==['all']: # q092.0_s005.5
##		#LOG.write('task_set_thumbnail_shot')
##		projectname = ''
##		if len(what)==2:
##			projectname = what[1]
##		maint.task_set_thumbnail_shot(projectname, events=False, printt=True)#['rulletrappen', 'solan2', 'hakkebakke_pilot']

	# heavy!
##	if 'cleanup_task_users' in what or what==['all']: # ok
##		#LOG.write('cleanup_task_users')
##		maint.cleanup_task_users(events=True, print_=True)

	if 'cleanup_projectname' in what or what==['all']:
		#LOG.write('cleanup_projectname')
		maint.cleanup_projectname(events=True)

	if 'task_set_note_count' in what or what==['all']:
		#LOG.write('task_set_note_count')
		maint.task_set_note_count(events=True)

##	if 'solan_puppet_count' in what or what==['all']:
##		#LOG.write('solan_puppet_count')
##		maint.solan_puppet_count()

	if 'update_sequence_summaries' in what:# or what==['all']:
		projectname = what[1]
		#LOG.write('update_sequence_summaries: '+projectname)
		maint.update_sequence_summaries(projectname, events=True)

	if 'cleanup_files' in what or what==['all']:
		#LOG.write('cleanup_files')
		maint.cleanup_files('knutsen', events=True)

	if 'set_solan_animator_dop' in what or what==['all']:
		#LOG.write('set_solan_animator_dop')
		maint.set_solan_animator_dop()

	if 'set_shoot_dates' in what or what==['all']:
		#LOG.write('set_shoot_dates')
		import qshot.apps.sm_footage.set_shoot_dates as dates
		dates.main()

	if 'sm_set_hakke_shoot_week' in what or what==['all']:
		maint.sm_set_hakke_shoot_week()

	if 'set_main_take' in what or what==['all']:
		#LOG.write('set_main_take')
		import qshot.apps.sm_footage.set_main_take as maintake
		maintake.set_main_take()

##	if 'solan_set_master' in what or what==['all']:
##		maint.solan_set_master()


	# one project at a time motafuckas
	if 'note_set_thumbnail' in what:# or what==['all']:
		#LOG.write('note_set_thumbnail')
		projectname = what[1] if len(what)>1 else None
		if projectname:
			maint.note_set_thumbnail(projectname=projectname, events=False)
		else:
			maint.note_set_thumbnail(skip_projects=['solan2','knutsen'], events=False)

	if 'note_set_links' in what or what==['all']:
		#LOG.write('note_set_links')
		projectname = what[1] if len(what)>1 else None
		if projectname:
			maint.note_set_links(projectname=projectname, events=False)
		else:
			maint.note_set_links(skip_projects=['solan2','knutsen'], events=False)

##	if 'set_seq_tasks' in what:# or what==['all']:
##		import qshot.sql._maintenance.set_seq_tasks as set_seq_tasks
##		projectname = what[1]
##		#LOG.write('set_seq_tasks: '+projectname)
##		set_seq_tasks.run(projectname)

##	if 'refresh_takes_in_progress' in what:
##		import qshot.apps.sm_footage.refresh_take_data as refresh
##		refresh.refresh_takes_in_progress(True);

	if what!=['all']:
		LOG.write(' - %s' % round(time.time()-TM, 3), append=True)

	print 'Ran %s in %s seconds' % (what[0], round(time.time()-TM, 3))

##	print '-'*80
##	for k, v in TIMING.items():
##		print v, k
##	print '-'*80