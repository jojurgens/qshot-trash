import os, sys, time, imp
import datetime as dt

# ------------------------------------------------------------------------------
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()

print ' '.join(sys.argv)
print "User: '%s'\n%s" % (os.getenv('USER', os.getenv('USERNAME')), dt.datetime.now().strftime('%A %d %b, %H:%M:%S'))
print ','.join(sys.path)
print '-'*100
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

import qshot
import qshot.sql._maintenance.maintenance as maint
import qshot.sql.helpers as sqh

def LOG(text):
	print '*' * 100
	print 'executing', text
	sys.stdout.flush()

def main():
	print sys.argv
	tm = None
	TM = time.time()
	what = sys.argv[1:] or ['all']
	# cleanup_projectname,version_set_shotseqname,set_shot_thumbnail,set_sm_dop_animator
	PROJECTNAME = what[1].split(',') if len(what)>1 else []
	SKIP_PROJECTS = None if PROJECTNAME else ['solan2','hakkebakke','knutsen']

	qshot.LoggedInUser.set_user('qclean(%s)' % what[0])

	APP = maint.MaintenanceApp(projectnames=PROJECTNAME)
	def replace_sessions():
		if what==['all']:
			sqh.replace_sessions(print_=False)

	if what!=['all']:
		now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
		LOG('\n%s - %s'  % (now, ' '.join(what)))

##	if 'find_dupe_tasks' in what or what==['all']:
##		LOG('find_dupe_tasks')
##		APP.find_dupe_tasks()
##
##	if 'cleanup_projectname' in what or what==['all']:
##		LOG('cleanup_projectname,')
##		APP.cleanup_projectname()
##		replace_sessions()
##
##	if 'task_set_note_count' in what or what==['all']:
##		LOG('task_set_note_count')
##		APP.task_set_note_count()
##		replace_sessions()
##
##	# heavy!
##	if 'cleanup_task_users' in what or what==['all']: # ok
##		LOG('cleanup_task_users')
##		APP.cleanup_task_users()
##
##	if 'update_sequence_summaries' in what or what==['all']:
##		LOG('update_sequence_summaries:')
##		APP.update_sequence_summaries()
##		replace_sessions()
##
##	if 'note_set_thumbnail' in what or what==['all']:
##		LOG('note_set_thumbnail')
##		APP.note_set_thumbnail()
##		replace_sessions()
##
##	if 'note_set_links' in what or what==['all']:
##		LOG('note_set_links')
##		APP.note_set_links()
##		replace_sessions()
##
####	if 'task_set_thumbnail_asset' in what or what==['all']:
####		LOG('task_set_thumbnail_asset')
####		APP.task_set_thumbnail_asset()
####		replace_sessions()
####
####	if 'task_set_thumbnail_shot' in what or what==['all']: # memory error
####		LOG('task_set_thumbnail_asset')
####		APP.task_set_thumbnail_shot()
####		replace_sessions()
##
##	if 'version_set_shotseqname' in what or what==['all']:
##		LOG('version_set_shotseqname')
##		APP.version_set_shotseqname()

	if ('set_seq_tasks' in what or what==['all']):
		LOG('set_seq_tasks')
		APP.set_seq_tasks()

	if ('set_shot_thumbnail' in what or what==['all']):# and PROJECTNAME:
		LOG('set_shot_thumbnail')
		APP.set_shot_thumbnail()

	#if 'cleanup_files' in what or what==['all']:
	#	LOG('cleanup_files')
	#	maint.cleanup_files('knutsen', events=True)

	if 'set_sm_dop_animator' in what or what==['all']:
		LOG('set_sm_dop_animator')
		APP.set_sm_dop_animator()

	#if 'set_sm_shoot_dates' in what or what==['all']:
	#	LOG('set_sm_shoot_dates')
	#	import qshot.sm.footage.set_shoot_dates as setdates
	#	setdates.main()

	#if 'sm_set_hakke_shoot_week' in what or what==['all']:
	#	maint.sm_set_hakke_shoot_'week()

	#if 'set_main_take' in what or what==['all']:
	#	LOG('set_main_take')
	#	import qshot.apps.sm_footage.set_main_take as maintake
	#	maintake.set_main_take()

	#if 'solan_puppet_count' in what or what==['all']:
	#	#LOG('solan_puppet_count')
	#	maint.solan_puppet_count()

	#if 'solan_set_master' in what or what==['all']:
	#	maint.solan_set_master()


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

if __name__=='__main__':
	main()