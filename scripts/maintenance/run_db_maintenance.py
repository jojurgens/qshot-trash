from __future__ import print_function
import subprocess, os, time
import datetime as dt


if __name__=='__main__':
	import _init
	_init.init(print_=True, called_from=__file__)


def run():
	import qshot
	import qshot.sql._maintenance.run_maintenance as run_maintenance
	for cmd in (#'find_dupe_tasks',
                'cleanup_projectname',
                'sequence_task_status',
                'sequence_summaries',
                'sequence_bid_days',
                'sequence_set_thumbnail',
                'note_set_links',
                'task_set_notecount',
                'sequence_set_notecount',
                'cleanup_task_users',
                'note_set_thumbnail',
                #'set_shot_thumbnail',
                'task_set_thumbnail_asset',
                'task_set_thumbnail_shot',
                'version_set_shotseqname',
                'version_set_sizes',
                'sequence_task_status',
                'taskwork_metadata'
                ):
		cmd = (r'c:\python27\python.exe {root}\sql\_maintenance\run_maintenance.py {cmd}'\
	           .format(root=qshot.ROOT, cmd=cmd))
		print('Execute command: ' + cmd)
		#process = subprocess.Popen(cmd, stdout=subprocess.PIPE)
		#i = 1
		#while i==1:
		#	stdout = process.stdout.readline().strip()
		#	if stdout:
		#		print(stdout)
		#	else:
		#		i = 0
		#
		#out = process.stdout.readlines()
		#for ln in process.stdout:
		#	print(ln)
		#print(process.communicate())
		os.system(cmd)

if __name__=='__main__':
	while 1:
		print(dt.datetime.now(), 'Done, sleeping')
		time.sleep(300)
