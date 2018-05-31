import os, sys, time
opd = os.path.dirname
#print sys.argv

ROOT = opd(opd(__file__))+'\\'
BETA = 'C:\\qvisten_pipeline\\qshot_testing\\qshot-3\\'

COMMANDS = {
    'gui':     ROOT + r"\qshot_main.pyw",
    '2':       ROOT + r"'\qshot_main.pyw",
    'qshot':   ROOT + r"'\qshot_main.pyw",
    '3':       r"C:\qvisten_pipeline\qshot_testing\qshot-3\qshot_main.pyw",
    #'dev':     r"C:\qvisten_pipeline\qshot_testing\qshot-3\qshot_main.pyw",
    #'loader':  BETA + r"qshot_loader.pyw",
    #'config':  BETA + r"qshot_config.pyw",
    #'status':  ROOT + r"qshot\apps\task_status.pyw",
    #'bug':     ROOT + r"qshot\apps\bug_report\bug_report.py",
    'log':     ROOT + r"\external\logview\logview3.pyw",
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

##	mayas = sorted(maya_versions().keys())
##	print """
##To start Maya, write `qshot maya VERSION` where VERSION
##can be any of the following:
##
##%s
##
##For example: `qshot maya elias`""" % ('    ' + '\n    '.join(mayas))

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

##	if not command_help(arg_error=len(sys.argv)==2):
##		print 'nada bing'
##		return

##	if len(sys.argv)==2:
##		return
##	for k1, k2 in [('launch','launcher'),
##                   ('qshot','gui'),
##                   ('load','loader')]:
##		COMMANDS[k1] = COMMANDS[k2]


	if arg == 'maya':
		run_maya(sys)
	elif arg =='killpython':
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

def maya_versions():
	if not os.path.exists(r'S:\pipeline\qscripts\qscripts_current\qscripts'):
		return {}
	import imp
	x = imp.load_module('qtray_maya_versions',
                    *imp.find_module('qtray_maya_versions',
                                    [r'S:\pipeline\qscripts\qscripts_current\qscripts']))
	MAYA_VERSIONS = {}
	for k,v in x.MAYA_VERSIONS:
		k = k.lower().replace(' ', '_').replace('/', '_')\
	                                   .replace('maya_201', '201')\
	                                   .replace('qscripts_beta', 'beta')
		MAYA_VERSIONS[k] = v
	return MAYA_VERSIONS

def maya_help(versions=None):
	versions = versions or maya_versions()
	print '    ' + '\n    '.join(sorted(versions.keys()))

def run_maya(sys):
	MAYA_VERSIONS = maya_versions()

	if len(sys.argv)==3:
		print 'Available Maya versions:'
		print '    ' + '\n    '.join(sorted(MAYA_VERSIONS.keys()))
	else:
		arg2 = sys.argv[3].lower().replace(' ', '_')
		if arg2 == 'dev':
			os.startfile(r"C:\qvisten_pipeline\maya_dev.bat")
		elif arg2 == 'custom':
			os.startfile(r"S:\pipeline\qscripts\qscripts_current\qscripts\apps\maya\startup\set_maya_env.pyw")
			return

		if arg2 in ('start','current','2016'):
			print(r"START s:\pipeline\programfiles\maya2016_beta.bat")
			os.system(r"s:\pipeline\programfiles\maya2016_beta.bat")
		elif arg2 == 'beta':
			print(r"START s:\pipeline\programfiles\maya2016_beta.bat")
			os.system(r"s:\pipeline\programfiles\maya2016_beta.bat")
		else:

			if arg2 in MAYA_VERSIONS:
				print('START '+MAYA_VERSIONS[arg2])
				os.system(MAYA_VERSIONS[arg2])
			else:
				print "\nERROR: Unknown version '%s'" % arg2
				print 'Available Maya versions:'
				maya_help(MAYA_VERSIONS)

if __name__=='__main__':
	main()
