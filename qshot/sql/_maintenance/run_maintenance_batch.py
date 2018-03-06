import subprocess, os, time
import datetime as dt
import run_maintenance
import qshot

if __name__=='__main__':
	while 1:
		for cmd in (#'find_dupe_tasks',
		            'cleanup_projectname',
		            'task_set_note_count',
		            'cleanup_task_users',
		            'update_sequence_summaries',
		            'note_set_thumbnail',
		            'note_set_links',
		            'task_set_thumbnail_asset',
		            'task_set_thumbnail_shot',
		            'version_set_shotseqname',
		            'set_seq_tasks',
		            'set_shot_thumbnail'):
			cmd = (r'c:\python27\python.exe {root}\sql\_maintenance\run_maintenance.py {cmd}'\
			       .format(root=qshot.ROOT, cmd=cmd))
			print cmd
			process = subprocess.Popen(cmd, stdout=subprocess.PIPE)
			i = 1
			while i==1:
				stdout = process.stdout.readline().strip()
				if stdout:
					print stdout
				else:
					i = 0

			out = process.stdout.readlines()
			for ln in process.stdout:
				print ln
			print process.communicate()
		print dt.datetime.now(), 'Done, sleeping'
		time.sleep(300)
