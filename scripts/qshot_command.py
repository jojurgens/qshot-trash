from __future__ import print_function
import os, sys, time
from os.path import dirname, normpath, join as joinpath
print(sys.argv)

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

try:
	import qshot_deploy as qs
except ImportError:
	i = 0
	parentdir = dirname(__file__)
	while 'qshot_deploy.py' not in os.listdir(parentdir) and i < 20:
		parentdir = dirname(parentdir)
		i += 1
	sys.path.insert(0, parentdir)
	import qshot_deploy as qs
	sys.path.pop(0)

ROOT = dirname(dirname(__file__))+'\\'
sys.path.insert(0, ROOT)

COMMANDS = {
    'qshot':   normpath(joinpath(qs.SYS_PATH['qshot'],  "qshot_main.pyw")),
    'status':  ROOT + r"qshot\apps\task_status.pyw",
	'logview': normpath(joinpath(qs.SYS_PATH['logview'],  "/logview.pyw"))
}
for cmd in COMMANDS.values():
	if cmd.endswith('.py') or cmd.endswith('.pyw'):
		if not os.path.exists(cmd):
			print('Missing %s' % cmd)

def command_help(arg_error=False):
	if not arg_error and sys.argv[1] not in ('help','h', '-h','-help','--h','--help', '?'):
		return True

	print('-'*80)
	if arg_error:
		print('\nERROR:\nMissing argument\n\n')
	print('Use the qshot command with any of the following arguments:\n')
	args = sorted([k for k,v in COMMANDS.items()
	               if not v.startswith('http')])
	print('    ' + '\n    '.join(sorted(COMMANDS.keys())))
	print('For example, use `qshot gui` to show the main Qshot window')

	#print '\nTo launch web pages, use: qwiki, qmon, licenses, install'

	if arg_error:
		raw_input('\n\nPress Enter to quit')
		print('-'*80)
	print('-'*80)
	return False


def _bootstrap_qload():
	import _qshot_bootstrap
	if _qshot_bootstrap._PACKAGES_DIR not in sys.path:
		sys.path.append(_qshot_bootstrap._PACKAGES_DIR)
	if qs.SYS_PATH['qpath'] not in sys.path:
		sys.path.append(qs.SYS_PATH['qpath'])

def snapshot():
	_bootstrap_qload()
	import qsnap.snapshot as snapshot
	snapshot.main(sys.argv[2])

def snapshot_history(path=''):
	import _qt_init
	_bootstrap_qload()
	splash = _init_qt._show_splashscreen("snapshot_history.png")
	if _qshot_bootstrap._PACKAGES_DIR not in sys.path:
		sys.path.append(_qshot_bootstrap._PACKAGES_DIR)
	import qload.gui.publishevents_panel as panel
	path = path or sys.argv[2]
	panel.standalone(path, splashscreen=splash[1])

def main():
	print(sys.argv)
	if sys.argv[1] == 'snapshot':
		snapshot()
		return
	if sys.argv[1] == 'snapshot_history':
		snapshot_history()
		return
	if len(sys.argv)==1:
		arg = 'gui'
	elif sys.argv[1] == 'snapshot':
		snapshot()
		return
	else:
		arg = sys.argv[1]

	if arg =='killpython':
		os.system("taskkill /im pythonw.exe /f")
		os.system("taskkill /im python.exe /f")
		time.sleep(0.5)
		os.system("qshot qtray")
	elif arg =='killgit':
		os.system("taskkill /im tortoisegitproc.exe /f")
	elif arg == 'killexplorer':
		os.system("taskkill /im explorer.exe /f")
		time.sleep(0.5)
		os.system('explorer.exe')
	elif arg.startswith('kill'):
		os.system("taskkill /im %s.exe /f" % arg[4:])

	elif arg.startswith('github'):
		import webbrowser
		webbrowser.open_new_tab('https://github.com/qvistenanimation/'+sys.argv[2])

	elif arg.startswith('http'):
		import webbrowser
		webbrowser.open_new_tab(arg)

	elif arg in COMMANDS:
		print("Execute '%s'" % COMMANDS[arg])
		os.startfile(COMMANDS[arg])

	else:
		command_help(True)

if __name__=='__main__':
	main()
