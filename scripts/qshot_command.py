import os, sys, time
opd = os.path.dirname
#print sys.argv

ROOT = opd(opd(__file__))+'\\'
BETA = 'C:\\qvisten_pipeline\\qshot_testing\\qshot-3\\'

COMMANDS = {
    'gui':     ROOT + r"\qshot_main.pyw",
    'qshot2':  ROOT + r"'\qshot_main.pyw",
    'qshot':   ROOT + r"'\qshot_main.pyw",
    'qshot3':  BETA + "\qshot_main.pyw",
    #'dev':     r"C:\qvisten_pipeline\qshot_testing\qshot-3\qshot_main.pyw",
    #'loader':  BETA + r"qshot_loader.pyw",
    #'config':  BETA + r"qshot_config.pyw",
    #'status':  ROOT + r"qshot\apps\task_status.pyw",
    #'bug':     ROOT + r"qshot\apps\bug_report\bug_report.py",
    'log':     BETA + r"\external\logview\MAIN.pyw",
    'launcher':ROOT + r"\qshot\apps\qtray\launcher.pyw",
    'launch':  ROOT + r"qshot\apps\qtray\launcher.pyw",
    'qtray':   ROOT + r"qshot\apps\qtray\qtray.pyw",
    'status':  r'c:\qvisten_pipeline\qshot_testing\qshot-2.7\qshot\apps\taskstatus\taskstatus.pyw',
    #'qtake':   ROOT + r"qshot\programs\dragon\create_take_gui.pyw",
    #'qsend':   r"S:\pipeline\qscripts\qscripts_current\qscripts\packages\qsend\QSend.exe",

    #'create_project': 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qproject/qproject_current/qproject/qproject_gui.pyw',


    #'qwiki':      'http://qwiki',
    #'qmon':       'http://qmon.qvisten.no/zabbix/',
    #'spiceworks': 'http://helpdesk:9675/dashboard',
    #'licenses':   'http://leechers/index.php',
    #'install':    'http://install/',
    'shotgun':    'https://electricputty.shotgunstudio.com'
}

# kill specific processes
"""
import wmi
c = wmi.WMI ()
for process in c.Win32_Process ():
	cmd = process.CommandLine
	if 'qvisten_pipeline' in str(cmd):
		print cmd
"""

def command_help(arg_error=False):
	if not arg_error and sys.argv[1] not in ('help','h', '-h','-help','--h','--help', '?'):
		return True

	print '-'*80
	if arg_error:
		print '\nERROR:\nMissing argument\n\n'
	print 'Use the qshot command with any of the following arguments:\n'
	args = sorted([k for k,v in COMMANDS.items()
	               if not v.startswith('http')])
	print '    ' + '\n    '.join(sorted(COMMANDS.keys()))
	print 'For example, use `qshot gui` to show the main Qshot window'

	#print '\nTo launch web pages, use: qwiki, qmon, spiceworks, licenses, install'

	if arg_error:
		raw_input('\n\nPress Enter to quit')
		print '-'*80
	print '-'*80
	return False

def snapshot():
	sys.path.insert(0, r'C:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2')
	import qshot.apps.snapshot.snapshot as snapshot
	snapshot.main(sys.argv[2])

def snapshot_history(path):
	sys.path.insert(0, r'C:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2')
	import _qshot_bootstrap
	splash = _qshot_bootstrap._show_splashscreen(r"C:\qvisten_pipeline\qshot\splashscreens\qload_snapshot.jpg")
	import qshot.apps.published.publishevents_panel as panel
	path = path or sys.argv[2]
	panel.standalone(path, splashscreen=splash[1])

def main():
	print sys.argv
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

	if arg in ('swedish_it', 'swedish'):
		print '\nOh, no!'
		return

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

	elif arg.startswith('http'):
		import webbrowser
		webbrowser.open_new_tab(arg)

	elif arg in COMMANDS:
		print "Execute '%s'" % COMMANDS[arg]
		os.startfile(COMMANDS[arg])

	else:
		command_help(True)

if __name__=='__main__':
	main()
