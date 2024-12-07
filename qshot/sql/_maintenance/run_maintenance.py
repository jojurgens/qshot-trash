from __future__ import print_function
import os, sys, time, imp
import datetime as dt

# ------------------------------------------------------------------------------
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()


def PRINT(text, separator=True):
	if separator:
		print('*' * 100)
	print(text)
	sys.stdout.flush()

print(PRINT(' '.join(sys.argv), separator=False))
print(PRINT("User: '%s'\n%s"
            % (os.getenv('USER', os.getenv('USERNAME')),
               dt.datetime.now().strftime('%A %d %b, %H:%M:%S')),
            separator=False))
print(PRINT(','.join(sys.path), separator=False))
print(PRINT('-'*100, separator=False))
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

COMMANDS = (
	'cleanup_projectname',
	'sequence_bid_days',
	'sequence_task_status',
	'sequence_summaries',
	'sequence_set_thumbnail',
	'note_set_links',
	'task_set_notecount',
	'sequence_set_notecount',
	'cleanup_task_users',
	'note_set_thumbnail',
	'task_set_thumbnail_asset',
	'task_set_thumbnail_shot',
	'version_set_shotseqname',
	'version_set_sizes',
	'set_taskwork_groupname',
	'set_entity_counts',
	'fix_version_names',
	'sequence_task_status',
	'set_version_wh',
	'fix_versions'
)
def main():
	print(sys.argv)
	TM = time.time()
	what = sys.argv[1:] or ['all']
	# cleanup_projectname,version_set_shotseqname,set_shot_thumbnail,set_sm_dop_animator
	PROJECTNAME = what[1].split(',') if len(what)>1 else ['sabeltann']

	# this is too buggy
	qshot.LoggedInUser.set_user('qshot')

	APP = maint.MaintenanceApp(projectnames=PROJECTNAME)
	def replace_sessions():
		if what==['all']:
			sqh.replace_sessions()
			qshot.LoggedInUser.set_user('qshot')

	if what!=['all']:
		now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
		PRINT('\n%s - %s'  % (now, ' '.join(what)))

	if 'find_dupe_tasks' in what:# or what==['all']:
		PRINT('find_dupe_tasks')
		APP.find_dupe_tasks()

	if 'cleanup_projectname' in what: ## or what==['all']: # 2
		# Maybe deprecate this...
		PRINT('cleanup_projectname,')
		APP.cleanup_projectname()
		replace_sessions()

	if 'sequence_bid_days' in what or what==['all']:
		PRINT('sequence_bid_days')
		APP.sequence_bid_days()

	# sequence
	if 'sequence_task_status' in what or what==['all']:
		PRINT('sequence_task_status')
		APP.sequence_task_status()

	if 'sequence_summaries' in what or what==['all']:
		PRINT('sequence_summaries')
		APP.sequence_summaries()

	if 'sequence_set_thumbnail' in what or what==['all']:
		PRINT('sequence_set_thumbnail')
		APP.sequence_set_thumbnail()

	if 'note_set_links' in what or what==['all']:
		PRINT('note_set_links')
		APP.note_set_links()
		replace_sessions()

	if 'task_set_notecount' in what or what==['all']:
		if 0:
			from qshot.sql._maintenance.set_notecount import set_task_notecount, set_notecount # type: ignore
		# Must run note_set_links first!
		PRINT('task_set_notecount')
		APP.task_set_notecount()
		replace_sessions()

	if 'sequence_set_notecount' in what or what==['all']:
		if 0:
			from qshot.sql._maintenance.set_notecount import set_sequence_notecount, set_notecount # type: ignore
		# Must run note_set_links first!
		PRINT('sequence_set_notecount')
		APP.sequence_set_notecount()
		replace_sessions()

	# heavy!
	if 'cleanup_task_users' in what or what==['all']:
		if 0:
			from qshot.sql._maintenance.cleanup_task_users import cleanup_task_users # type: ignore
		PRINT('cleanup_task_users')
		APP.cleanup_task_users()

	if 'note_set_thumbnail' in what or what==['all']:
		PRINT('note_set_thumbnail')
		APP.note_set_thumbnail()
		replace_sessions()

	#if 'set_shot_thumbnail' in what or what==['all']:# and PROJECTNAME:
	#	PRINT('set_shot_thumbnail')
	#	APP.set_shot_thumbnail()

	if 'task_set_thumbnail_asset' in what or what==['all']:
		PRINT('task_set_thumbnail_asset')
		APP.task_set_thumbnail_asset()
		replace_sessions()

	if 'task_set_thumbnail_shot' in what or what==['all']: # memory error
		PRINT('task_set_thumbnail_shot')
		if 0:
			maint.task_set_thumbnail_shot
		APP.task_set_thumbnail_shot()
		replace_sessions()

	if 'version_set_shotseqname' in what or what==['all']:
		PRINT('version_set_shotseqname')
		if 0:
			maint.version_set_shotseqname
		APP.version_set_shotseqname()

	if 'version_set_sizes' in what or what==['all']:
		PRINT('version_set_sizes')
		if 0:
			from qshot.entities.version.mediainfo import basj
		APP.version_set_sizes()

##	if 'set_taskwork_groupname' in what or what==['all']:
##		from qshot.apps.qproject.qore_sync.qore_sync_hell import set_taskwork_groupname
##		set_taskwork_groupname.main()

	if 'set_entity_counts' in what or what==['all']:
		import qshot.sql.maintenance.set_project_entity_counts as counts
		counts.set_taskwork_count()
		counts.set_taskgroup_count()
		counts.set_entity_count()

	if 'set_version_wh' in what or what==['all']:
		from qshot.sql._maintenance.maintenance import set_version_wh
		set_version_wh()

	if 'fix_versions' in what or what==['all']:
		from qshot.sql._maintenance import version_fixes
		version_fixes.fix_stupid_versionnames()
		version_fixes.fix_version_length()


	#if 'hello':
	#	qshot.report_message('hello from maintenance')
##
	if what!=['all']:
		PRINT(' - %s' % round(time.time()-TM, 3))

	PRINT('Ran %s in %s seconds' % (what[0], round(time.time()-TM, 3)))


##	print '-'*80
##	for k, v in TIMING.items():
##		print v, k
##	print '-'*80

if __name__=='__main__':
	main()