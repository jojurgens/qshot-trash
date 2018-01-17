import subprocess, os, time
import run_maintenance

if __name__=='__main__':
	while 1:
		prcess = os.system(r'c:\python27\python.exe c:\qvisten_pipeline\qshot-dev\qshot\sql\_maintenance\run_maintenance.py')
		print 'Done, sleeping'
		for i in range(10):
			print 'sleep',i+1
			time.sleep(1)


"""
import os, sys, time, datetime

maintenace.py:

cleanup_task_users
cleanup_projectname
task_set_note_count
task_set_thumbnail_asset
task_set_thumbnail_shot
note_set_thumbnail
note_set_links
update_sequence_summaries
version_set_shotseqname
__find_dupe_tasks



COMMANDS = [
    #'refresh_takes_in_progress',
    'set_shot_thumbnail',
    'find_dupe_tasks',
    'cleanup_projectname', # fast
    'task_set_note_count', # slow but important
]

# Stop motion specific:
SM_COMMANDS = [
    'set_sm_dop_animator',
    'set_sm_shoot_dates'
]

PROJECT_COMMANDS = [
    'cleanup_task_users',
    'task_set_thumbnail_asset',
    'task_set_thumbnail_shot',
    'note_set_thumbnail',
    'note_set_links', # slow
    'update_sequence_summaries',
    'version_set_shotseqname',# fuck slow
    'set_seq_tasks',
]



##COMMANDS2 = [
##        'task_set_thumbnail_asset',
##        'task_set_thumbnail_shot',
##        'cleanup_task_users',
##        'cleanup_files',
##        'task_set_note_count',
##        ##'solan_puppet_count',
##        'update_sequence_summaries elias',
##        'update_sequence_summaries hakkebakke',
##        'update_sequence_summaries solan3',
##        'set_main_take',
##        ##'solan_set_master',
##        #'note_set_thumbnail',
##        'note_set_thumbnail elias',
##        'note_set_thumbnail hakkebakke',
##        'note_set_thumbnail solan3',
##        'note_set_links',
##        'note_set_links knutsen',
##        'note_set_links solan2',
##        'set_seq_tasks elias',
##        'set_seq_tasks hakkebakke'
##        'set_seq_tasks solan3'
##]



##if __name__=='__main__':
##	#for prj in ('elias','hakkebakke'):
##	#	cleanup_task_users(prj)
##	#	note_set_thumbnail(projectname=prj)
##	#	task_set_thumbnail_asset(prj)
##	#	task_set_thumbnail_shot(prj) # slow
##	#	update_sequence_summaries(prj)
##	#	note_set_links('elias') # slow
##	#	version_set_shotseqname(prj) # fuck slow
##
##	cleanup_projectname() # fast
##	#task_set_note_count() # slow but important
##	##	#cleanup_files() # skip this

if __name__=='__main__':
	run_maintenance = r'c:\python27\python.exe ' + os.path.dirname(__file__) + '\\run_maintenance.py '
	for cmd in COMMANDS:
		now = datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
		pycmd = '{run_maintenance} "{cmd}"'.format(**locals())
		print ('-' * 80), '\n', now, '\n', cmd.upper(), '\n', pycmd
		os.system(pycmd)

	for prj in ('elias','solan3'):
		for cmd in PROJECT_COMMANDS:
			now = datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
			pycmd = '{run_maintenance} "{cmd}" "{prj}"'.format(**locals())
			print ('-' * 80), '\n', now, '\n',cmd.upper(), prj, '\n', pycmd
			os.system(pycmd)

	prj = 'solan3'
	for cmd in SM_COMMANDS:
		now = datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
		pycmd = '{run_maintenance} "{cmd}" "{prj}"'.format(**locals())
		print ('-' * 80), '\n', now, '\n',cmd.upper(), prj, '\n', pycmd
		os.system(pycmd)

	sys.exit(0)

"""