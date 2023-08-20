"""
:: The C:/qvisten_pipeline/qshot folder is on PATH on all machines.
:: When the user runs a `qshot` command, this laucnhes `qshot.bat`, which then calls
:: `C:/qvisten_pipeline/qshot/scripts/qshot_command.py`. THAT script finally
:: calls C:\qvisten_pipeline\qshot\qshot-master\scripts\qshot_command.py,
:: which does all the heavy lifting. Confused yet?
"""

from __future__ import print_function
import os, sys, time
from os.path import dirname
import datetime as dt

##print('[qshot_command.py] sys.argv: ' + ' '.join(sys.argv))

def _import_hacks():
	if '/' not in __file__ and '\\' not in __file__ and os.curdir=='.':
		here = os.path.abspath('.')
	else:
		here = os.path.dirname(__file__)

	qshot_root = os.path.dirname(here)
	deploy_root = os.path.dirname(qshot_root)
	sys.path.insert(1, deploy_root)
	sys.path.insert(2, qshot_root)
	return  qshot_root

_qshotpath = _import_hacks()

import qshot_deploy as qs # type: ignore
from qshot.qsix import unicode, basestring, raw_input

def _hello(*x):
	print('HELLO from '+ __file__)
	print(u'ARGS: %s' % unicode(sys.argv[1:]))
	print('sys.path:')
	print('\t' + '\n\t'.join(sys.path))

COMMANDS = {
	'hello':          _hello,
	'logview':        qs.SYS_PATH['logview'] +  '/__main__.pyw',
    'gui':            _qshotpath + '/qshot_main.pyw',
    'status':         _qshotpath + '/qshot/apps/taskstatus/taskstatus.pyw',
	'submit_version': _qshotpath + '/qshot/apps/export_versions_to_mov/submit_version.py',
	'export_tasks':   _qshotpath + '/qshot/apps/export_data/export_tasks/export_tasks.py',
	'killdb':         _qshotpath + '/scripts/kill_database_connections.py',
	'create_user':    _qshotpath + '/scripts/create_user.py',
	'qore_dupes':     _qshotpath + '/scripts/qore_dupes.py',
}
for _k, _v in COMMANDS.items():
	if isinstance(_v, basestring):
		COMMANDS[_k] = os.path.normpath(_v)
		if _v.endswith('.py') or _v.endswith('.pyw'):
			if not os.path.exists(_v):
				print('Missing %s' % _v)


def command_help(arg_error=False):
	if not arg_error and sys.argv[1] not in (
		'help', 'h', '-h', '-help', '--h','--help', '?'
		):
		return True

	print('-'*80)
	if arg_error:
		print('\nERROR:\nMissing argument\n\n')
	print('Use the qshot command with any of the following arguments:\n')
	commands = [k for k, v in COMMANDS.items() if not str(v).startswith('http')]
	commands.extend([
		'maintenance', 'activities', 'snapshot', 'snapshot_history',
		'resolve_path', 'save_hostinfo'
	])
	print('    ' + '\n    '.join(sorted(commands)))
	print('For example, use `qshot gui` to show the main Qshot window')
	print('Use -h for additional help info about each command')

	if arg_error:
		raw_input('\n\nPress Enter to quit')
		print('-'*80)
	print('-'*80)
	return False

def _bootstrap_qload():
	try:
		import _qshot_bootstrap
	except ImportError:
		sys.path.append(qs.SYS_PATH['qshot'])
		import _qshot_bootstrap

	if _qshot_bootstrap._PACKAGES_DIR not in sys.path:
		sys.path.append(_qshot_bootstrap._PACKAGES_DIR)
	if qs.SYS_PATH['qpath'] not in sys.path:
		sys.path.append(qs.SYS_PATH['qpath'])
	if r'C:\qvisten_pipeline\qshot\qshot-3.5-alpha' not in sys.path:
		sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-3.5-alpha')

def snapshot():
	if r'S:\pipeline\qscripts\qsnap\qsnap-dev' not in sys.path:
		sys.path.append(r'S:\pipeline\qscripts\qsnap\qsnap-dev')
	from qsnap import snapshot # type: ignore
	if len(sys.argv)==1:
		print('No file path provided')
		sys.exit(1)
	snapshot.main(sys.argv[2], dialog=True)

def snapshot_history(path=''):
	import _init_qt, _qshot_bootstrap
	splash = _init_qt._show_splashscreen("snapshot_history.png")
	import qshot
	import qload.gui.publishevents_panel as panel # type: ignore
	path = path or sys.argv[2]
	panel.standalone(path, splashscreen=splash[1])

def run_maintenance():
	import qshot
	import qshot.sql._maintenance.run_maintenance as run_maintenance
	for cmd in ('cleanup_projectname',
                'sequence_task_status',
                'sequence_summaries',
                'sequence_bid_days',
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
                'sequence_task_status',
				#'sequence_set_thumbnail',
				'set_taskwork_groupname',
				'set_entity_counts'
                ):
		cmd = (r'c:\python27\python.exe {root}\sql\_maintenance\run_maintenance.py {cmd}'\
	           .format(root=qshot.ROOT, cmd=cmd))
		print('%s - Execute command: %s' % (dt.datetime.now(), cmd))
		os.system(cmd)

def update_activities():
	import qshot
	import qshot.apps.activity.batch_update as upd
	for cmd in ('task_status',
                'shot_created',
                'version_created',
                'version_updated',
                'asset_published',
                'shot_renamed',
                'shot_length_changed'
                ):
		cmd = (r'c:\python27\python.exe {root}\apps\activity\batch_update.py {cmd}'\
	           .format(root=qshot.ROOT, cmd=cmd))
		print('%s - Execute command: %s' % (dt.datetime.now(), cmd))
		os.system(cmd)

def args_to_string(script, args):
	import string
	_ASCII = list(string.ascii_letters + string.digits + '_.-/')

	cmd = [script]
	for arg in args:
		if arg and (arg.startswith('-') or all([x.isdigit() for x in arg])):
			cmd.append(arg)
		else:
			if any([x not in _ASCII for x in arg]):
				cmd.append('"%s"' % arg)
			else:
				cmd.append(arg)

	cmd = ' '.join(cmd)
	return cmd

def main():
	if sys.argv[1] == 'maintenance':
		sys.path.insert(0, dirname(__file__))

		while 1:
			run_maintenance()
			update_activities()
			print(dt.datetime.now(), 'Done, sleeping')
			time.sleep(300)

	if sys.argv[1] == 'activities':
		sys.path.insert(0, dirname(__file__))

		while 1:
			run_maintenance()
			update_activities()
			print(dt.datetime.now(), 'Done, sleeping')
			time.sleep(800)

	if sys.argv[1] == 'snapshot':
		snapshot()
		return

	elif sys.argv[1] == 'snapshot_history':
		snapshot_history()
		return

	#elif sys.argv[1] == 'resolve_path':
	#	from qshot.filesys.projectpaths.resolve import cmd
	#	cmd.main(*sys.argv[2:])
	#	return

	if len(sys.argv)==1:
		arg = 'gui'
	elif sys.argv[1] == 'snapshot':
		snapshot()
		return
	else:
		arg = sys.argv[1]

	if arg =='killgit':
		os.system("taskkill /im tortoisegitproc.exe /f")

	if arg=='save_hostinfo':
		os.system(r'C:/python27/python.exe C:/qvisten_pipeline/qshot/scripts/save_hostinfo.py')

	elif arg in COMMANDS:
		if callable(COMMANDS[arg]):
			COMMANDS[arg](*sys.argv[2:])
		else:
			cmd = 'python ' + args_to_string(COMMANDS[arg], sys.argv[2:])
			print('\nExecuting command:\n%s\n' % cmd)
			os.system(cmd)

	else:
		command_help(True)

if __name__=='__main__':
	# python qshot_command.py hello
	# python qshot_command.py submit_version -project kardemommeby -run_local
	# python qshot_command.py create_user --firstname bobby --lastname bang --email "bobby.bang@qvisten.no" --description "Junior animator and CEO" --fm 123
	main()
