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
##from qshot import Path
import qshot.sql._maintenance.maintenance as maint

##_LOGFILE = Path(r'S:\pipeline\qscripts\logs\maintenance\log.txt')\
##               .append_date(now=True, format='%Y-%m-%d')

def LOG(text):
	print 'executing', text
##	_LOGFILE.write(text, append=True)

##def write_log(text, tm=None):
##	if tm:
##		#LOG(' - %s sec' % round(time.time()-tm, 3))
##	#LOG('\n%s - %s' % dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
##	return time.time()

##	cleanup_task_users(prj)
##	note_set_thumbnail(projectname=prj)
##	task_set_thumbnail_asset(prj)
##	task_set_thumbnail_shot(prj) # slow
##	update_sequence_summaries(prj)
##	note_set_links('elias') # slow
##	version_set_shotseqname(prj) # fuck slow
##	cleanup_projectname() # fast
##	task_set_note_count() # slow but important

##COMMANDS = [
##    'refresh_takes_in_progress',
##    'find_dupe_tasks',
##    'cleanup_projectname',
##
##    'task_set_thumbnail_asset',
##    'task_set_thumbnail_shot',
##    'cleanup_task_users',
##    'task_set_note_count',
##    ##'solan_puppet_count',
##    'update_sequence_summaries elias',
##    'update_sequence_summaries hakkebakke',
##    'update_sequence_summaries solan3',
##    'cleanup_files',
##    'set_sm_dop_animator',
##    'set_shoot_dates',
##    'set_main_take',
##    ##'solan_set_master',
##    #'note_set_thumbnail',
##    'note_set_thumbnail elias',
##    'note_set_thumbnail hakkebakke',
##    'note_set_thumbnail solan3',
##    'note_set_links',
##    'note_set_links knutsen',
##    'note_set_links solan2',
##    'set_seq_tasks elias',
##    'set_seq_tasks hakkebakke'
##    'set_seq_tasks solan3'
##]



if __name__=='__main__':
	print sys.argv
	tm = None
	TM = time.time()
	what = sys.argv[1:] or ['all']

	PROJECTNAME = what[1] if len(what)>1 else ''
	SKIP_PROJECTS = None if PROJECTNAME else ['solan2','hakkebakke','knutsen']

	qshot.LoggedInUser.set_user('qclean(%s)' % what[0])

	APP = maint.MaintenanceApp()

	if what!=['all']:
		now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
		LOG('\n%s - %s'  % (now, ' '.join(what)))

	if 'find_dupe_tasks' in what or what==['all']:
		LOG('find_dupe_tasks')
		APP.find_dupe_tasks()

	if 'cleanup_projectname' in what or what==['all']:
		LOG('cleanup_projectname')
		APP.cleanup_projectname()

	if 'task_set_note_count' in what or what==['all']:
		LOG('task_set_note_count')
		APP.task_set_note_count()

	# heavy!
	if 'cleanup_task_users' in what or what==['all']: # ok
		LOG('cleanup_task_users')
		APP.cleanup_task_users(projectname=PROJECTNAME)

	if 'update_sequence_summaries' in what:# or what==['all']:
		LOG('update_sequence_summaries: '+PROJECTNAME)
		APP.update_sequence_summaries(projectname=PROJECTNAME)

	# one project at a time motafuckas
	if 'note_set_thumbnail' in what:# or what==['all']:
		LOG('note_set_thumbnail')
		APP.note_set_thumbnail(projectname=PROJECTNAME, skip_projects=SKIP_PROJECTS)

	if 'note_set_links' in what or what==['all']:
		LOG('note_set_links')
		APP.note_set_links(projectname=PROJECTNAME, skip_projects=SKIP_PROJECTS)

	if 'task_set_thumbnail_asset' in what or what==['all']:
		LOG('task_set_thumbnail_asset')
		APP.task_set_thumbnail_asset(projectname=PROJECTNAME)

	if 'task_set_thumbnail_shot' in what or what==['all']:
		LOG('task_set_thumbnail_asset')
		APP.task_set_thumbnail_shot(projectname=PROJECTNAME)

	if 'version_set_shotseqname' in what or what==['all']:
		LOG('version_set_shotseqname')
		APP.version_set_shotseqname(projectname=PROJECTNAME)

	if ('set_seq_tasks' in what or what==['all']) and PROJECTNAME:
		LOG('set_seq_tasks')
		APP.set_seq_tasks(PROJECTNAME)

	if ('set_shot_thumbnail' in what or what==['all']):# and PROJECTNAME:
		LOG('set_shot_thumbnail')
		import maintenance_files
		maintenance_files.set_shot_thumbnail('elias')

	#if 'cleanup_files' in what or what==['all']:
	#	LOG('cleanup_files')
	#	maint.cleanup_files('knutsen', events=True)

	if 'set_sm_dop_animator' in what or what==['all']:
		LOG('set_sm_dop_animator')
		APP.set_sm_dop_animator(PROJECTNAME)

	if 'set_sm_shoot_dates' in what or what==['all']:
		LOG('set_sm_shoot_dates')
		import qshot.sm.footage.set_shoot_dates as setdates
		setdates.main()

	#if 'sm_set_hakke_shoot_week' in what or what==['all']:
	#	maint.sm_set_hakke_shoot_'week()

	#if 'set_main_take' in what or what==['all']:
	#	LOG('set_main_take')
	#	import qshot.apps.sm_footage.set_main_take as maintake
	#	maintake.set_main_take()

##	if 'solan_puppet_count' in what or what==['all']:
##		#LOG('solan_puppet_count')
##		maint.solan_puppet_count()

##	if 'solan_set_master' in what or what==['all']:
##		maint.solan_set_master()



	if 'refresh_takes_in_progress' in what or what==['all']:
		import qshot.sm.footage.refresh_take_data as refresh
		refresh.refresh_takes('solan3', ignore_task_status=False);

	if 'refresh_all_takes' in what or what==['all']:
		import qshot.sm.footage.refresh_take_data as refresh
		refresh.refresh_takes('solan3', ignore_task_status=True);

##		import qshot.programs.dragon.scan_scene as scan
##		errors = []
##		results = []
##		for t in self.selected:
##			if 1:
##				result = scan.scan_takedir(t.sourcedata,
##				                           return_refactor = True,
##				                           force = force,
##				                           refresh_thumbnail=['maybe',True][force])

	if what!=['all']:
		LOG(' - %s' % round(time.time()-TM, 3))

	print 'Ran %s in %s seconds' % (what[0], round(time.time()-TM, 3))

##	print '-'*80
##	for k, v in TIMING.items():
##		print v, k
##	print '-'*80
