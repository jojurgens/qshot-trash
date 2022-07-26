""" ::

Options available when launching from the main Nuke executable:
---------------------------------------------------------------

Usage: ./Nuke <switches>


  --version             show the application version

  -h [ --help ]         show help message
  --hiero               run Hiero
  --player              run in HieroPlayer mode
  --usehierolicense     run Nuke using a hiero license
  --nukex               run as NukeX instead of standard Nuke
  --studio              run as NukeStudio instead of standard Nuke
  --nukeassist          run in Nuke Assist mode
  --nc                  run in non-commercial mode (see user guide). Used to be
                        ple
  -q [ --quiet ]        prevents the splash screen and project dialog appearing
                        on startup
  --safe                prevents loading of custom python plugins and export
                        presets on startup. Stops any scripts or plugins in
                        ~/.nuke, $NUKE_PATH being executed as well as stopping
                        any Ofx plugins being loaded (including FurnaceCore)

Options available when launching in NukeStudio mode:
----------------------------------------------------

Usage: ./Nuke --studio <switches> [project] [--script file [argv]]:

  --script arg          runs the specified python script on startup
  --log-file file       file for application log
  --log-level lvl       one of "error, warning, message, verbose"
  --workspace arg       starts the application with the specified workspace.
                        Can be one of Finishing, Conforming, Compositing,
                        Editing, Reviewing, Timeline, or any other custom
                        workspace

All arguments and options after the --script option are passed to the script.
e.g. $ Nuke --studio myproject.hrox --script myscript.py foo bar

The following options also have environment variable alternatives:
  --log-file                   FOUNDRY_LOG_FILE
  --log-level                  FOUNDRY_LOG_LEVEL

Options available when launching in Nuke (or NukeX) mode:
---------------------------------------------------------

Usage: ./Nuke (--nukex) <switches> <script> <argv>

<script>:
  name of a .nk script to create, edit, or execute
  "-" means stdin

<argv>:
  [argv n] expressions to provide changing arguments to the script.

<switches>:

  -a                      formats default to anamorphic
  -b                      start in background (fork)
  -c size                 limit cache memory usage. Size is in bytes, or append k, M, G or T
  --cont                  attempt to render subsequent frames in the range after an error;
                           if not specified, the application will stop on the first error.
  -d                      set X display name
  -f                      render at full size (turns off proxy; use -p to force render at proxy)
  -F range                Frame numbers to execute the script at.
                           A range can be one of:
                           'A'        single frame number A
                           'A-B'      all frames from A through B
                           'A-BxC'    every C'th frame from A to last one less or equal to B
  --gpu ARG               enables GPU usage when in terminal mode with an optional gpu index argument, defaults to 0 if none given. Will override preferences when in interactive mode
  --gpulist               print the selectable gpus and their index
  -h                      print this help and exit
  -i                      with -x or -t use interactive, not render, license
  -l                      apply linear transfer to the file read in
  -m n                    set threads to n
  -n                      don't run postagestamps; don't open windows
  -p                      turn on proxy mode (use -f to force full size)
  -P                      measure performance metrics and show in DAG
  --Pf filename           set filename to write performance profile to after render. This will turn on measurement of performance metrics
  --pause                 initial viewers in script specified on command line should be paused
  --priority p            run the application with a different priority, choose from:
                             high (only available to super user on Linux/OS X)
                             medium
                             low
  -s n                    sets the minimum stack size for each thread in bytes; this defaults
                           to 16777216 (16MB) the smallest allowed value is 1048576 (1MB)
  --sro                   force the application to obey the render order of Write nodes such that Reads can use
                           files created by earlier Write nodes
  -t                      terminal only (no gui); if <script> is a .py file it will be executed
  --tg                    terminal mode,  but instantiates a QApplication instead of a QCoreApplication so PySide/PyQt Widgets can be created. Needs an X session
  -V level                Print more stuff, choose level from:
                             0 (not verbose)
                             1 (output nuke script load and save)
                             2 (output loading plugins, python, tcl, nuke scripts, progress and buffer report)
  -v                      nukev (rest of command line is image files to view)
  --view v                only execute these views (comma-separated list: e.g. 'left,right')
  --version               print version information and exit
  -x                      execute the script (rather than edit it)
  -X nodes                only execute these nodes (comma-separated list)
  --remap r               For terminal mode, sets path remappings from a comma separated list. The remappings will be read as pairs,
                           where the first path in each pair will map to the second path in each pair
                                e.g. -remap "X:/path,B:/,Y:/,Z:/foo"
                                The path X:/path/file.nk will be mapped to B:/file.nk
                                The path Y:/bar/something.nk0
"""
from __future__ import print_function
# s:\pipeline\qscripts\qscripts_current\qscripts\apps\nuke3\qube_menu.py
# import qshot.programs.nuke.submit_qube as sub
# sub.submit_from_nuke(gui=True, submitted_from='nuke_gui')
import qshot
from qshot.qsix import unicode
from qshot.qsix import reload
from qshot.qsix import range2
from qshot.qsix import map2
qshot.RAISE_HELL('qshot.puke deprecated!')

import os, sys
import pprint
import socket

USERNAME = os.getenv('USER', os.getenv('USERNAME')).lower()
IS_NUKE = 'nuke' in sys.executable.lower()

if IS_NUKE:
	import nuke
else:
	# NUKE PACKAGE PLACEHOLDER FOR UNITTESTING
	import qshot.programs.nuke.dummy_nuke as _dummy_nuke
	nuke = _dummy_nuke.DummyNuke()

#-------------------------------------------------------------------------------

NUKE_PATH = os.getenv('NUKE_PATH')
if IS_NUKE and not NUKE_PATH:
	nuke.message('The NUKE_PATH environment variable has not been set.\n'
	             'Usually, this should be set to\n'
	             'S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke3\n')
	raise OSError('NUKE_PATH not set')

#-------------------------------------------------------------------------------
try:
	import qrender
except:
	sys.path.append(r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_3')
	import qrender

try:
	import render_settings as rset
except:
	sys.path.append(r'\\qfile02\pipeline\pipeline\qscripts\studio\studio_1.0\studio')
	import render_settings as rset
reload(rset)

import qshot
import qconfig
import qrender.config as qrender_config1
import qrender.config2 as qrender_config2
from qshot import Path
import qrender.submit.shared as shared
import qshot.projectpaths.resolve_path as resolve_path

IGNORE_MISSING_WRITENODES = True
NO_WRITENODES_WARNING = (
    "No enabled Write nodes found. That's probably okay if you're submitting from "
    "Nuke Assist AND the output folder already exists. Otherwise you might wanna "
    "take a look at your comp before submitting.")

#import qshot.loggers as loggers
#debug = loggers.getLogger('apps.nuke.menus.qube_menu').debug
def debug(x):
	print(': '+x)

#-------------------------------------------------------------------------------

"""
Nuke jobs also submitted from

C:\qvisten_pipeline\qshot\qshot\apps\sm_nuke\submit_qube.py
"""
def submit_from_nuke(nukefile = '',
                     name = '',
                     start = None,
                     end = None,
                     executeNodes = '',
                     selected_only  =  False,
                     sapphire = None,
                     neatvideo = None,
                     submitted_from = '',
                     show_submit_gui = IS_NUKE,
                     show_result_dialog = False,
                     gui_license = False,
                     UNITTEST = False,
                     vray = False,
                     heavy = False,
                     **swallow):
	debug('submitNuke_render (%s)' % __file__)
	debug(str(locals()))
	print(__file__)
	print('submitNuke_render(**%s)' % locals())

	if vray:
		NUKECONF = rset.NukeVray()
	elif heavy:
		NUKECONF = rset.NukeHeavy()
	else:
		NUKECONF = rset.Nuke()

	if not assert_proxy_off():
		return

	if not nukefile:
		if IS_NUKE:
			nukefile = str(nuke.root().name())
			debug('nukefile not set; using file name')
		else:
			raise ValueError("Argument 'nukefile' not specified")
	if nukefile=='Root':
		raise Exception("This file hasn't been saved")

	nuke_exe = get_nuke_version(vray)
	name  = get_jobname(name, nukefile, heavy=heavy, vray=vray)

	framerange = get_framerange(start, end, UNITTEST)
	if framerange[0]==framerange[1]:
		framerange_str = framerange[0]
	else:
		framerange_str = '%s-%s' % (framerange[0],framerange[1])

	writenodes = get_writeNodes(selected_only)
	if selected_only:
		if not writenodes:
			return
		writeNodes_str = ','.join([n.name() for n in writenodes])
	else:
		writeNodes_str = ''

	import qshot
	env = {'NUKE_PATH': os.getenv('NUKE_PATH'),
	       'FOUNDRY_LICENSE': NUKECONF.foundry_license,
	       #'jobtype': 'nuke',
	       'hello': 'dk9dfjdfoeu'}

	if vray:
		env.update({'Path': 'S:/pipeline/plugins/nuke_plugins_10.0/vray/nuke_root;%Path%',
		            'VRAY_FOR_NUKE10_PLUGINS_x64': os.getenv('VRAY_FOR_NUKE10_PLUGINS_x64',''),
		            'VRAY_AUTH_CLIENT_FILE_PATH':  os.getenv('VRAY_AUTH_CLIENT_FILE_PATH',''),
		            'hello': '0w3id9eu99u'})

	logfile = nukefile.replace('.nk','.log')
	license = '-ix' if gui_license else '-x'
	cmdline = [r'"{nuke_exe}" ',
	           '-t ',                    # terminal only (no gui); if <script> is a .py file it will be executed
	           '{license} "{nukefile}"', # execute the script (rather than edit it)
	           '--X "{nukefile}"',
	           #'--Pf "{logfile}"',       # set filename to write performance profile to after render. This will turn on measurement of performance metrics
	           'QB_FRAME_START,QB_FRAME_END,QB_FRAME_STEP']
	cmdline = '  '.join(cmdline).format(**locals())

	qube_args = {
	    'name':         name,
	    'env':          env,
	    'cpus':         NUKECONF.cpus,
	    'max_cpus':     NUKECONF.max_cpus,
	    'prototype':    NUKECONF.prototype,
	    'hostorder':    NUKECONF.hostorder,
	    'priority':     NUKECONF.priority,
	    'groups':       NUKECONF.groups,
	    'hosts':        NUKECONF.hosts,
	    'omithosts':    NUKECONF.omit_hosts,
	    'reservations': NUKECONF.reservations,
	    'notes':       'Submitted from %s\nQshot version %s' % (__file__, qshot.__version__),
	    'retrysubjob':  NUKECONF.retrysubjob,
	    'retrywork':    NUKECONF.retrywork,
	    'timeout':      NUKECONF.timeout,
	    'retrywork_delay': NUKECONF.retrywork_delay,
	    'agenda_timeout':  NUKECONF.agenda_timeout,
	    'package' : {
	        'executable':     nuke_exe,
	        'cmdline':        cmdline,
	        'useAllCores ':   NUKECONF.useAllCores,
	        'simpleCmdType':  NUKECONF.simpleCmdType,
	        'script':         nukefile,
	        'rangeChunkSize': NUKECONF.rangeChunkSize,
	        'rangeExecution': NUKECONF.rangeExecution,
	        'range':          framerange_str,
	        'executeNodes':   writeNodes_str,
	        '-m':             NUKECONF.m,
	        ##'regex_errors': qrender_config2.get_regex_errors('nuke'),
	        ##'regex_highlights': qrender_config2.get_regex_highlights('nuke'),
	        ##'regex_outputPaths': r'Writing (.*) took [0-9.\-]+ seconds'
	    }
	}
	qube_args['package'].update(get_meta(nukefile, submitted_from, NUKECONF, UNITTEST))
	for k, v in qube_args['package'].items():
		if v is None:
			qube_args['package'].pop(k)

	if gui_license:
		qube_args['name'] += ' gui_license'
		qube_args['prototype'] = NUKECONF.gui_prototype
		del(qube_args['package']['simpleCmdType'])

##	if vray:
##		qube_args.update({
##		    'reservations': VRAYCONF.reservations,
##		    'groups': VRAYCONF.groups,
##		    'priority': VRAYCONF.priority,
##		    'hosts':  VRAYCONF.hosts,
##		    'omithosts': VRAYCONF.omit_hosts
##		})
##		qube_args['package']['rangeChunkSize'] = VRAYCONF.rangeChunkSize

	if gui_license:
		qube_args['reservations'] = qube_args['reservations'].replace('nuke_r','nuke_i')

	if 'solan3' in nukefile:
		qube_args['agenda_preflights'] = NUKECONF.solan3_agenda_preflights

	for k,v in qube_args.items():
		if isinstance(v, unicode):
			qube_args[k] = str(v)

	for k,v in qube_args['package'].items():
		if isinstance(v, unicode):
			qube_args['package'][k] = str(v)

	for k, v in qube_args['env'].items():
		# Stupid Qube doesnt support unicode, and `show_submit_gui` submits can
		# only take str, so standardize to that.
		if v in (None, ''):
			raise ValueError("env.%s: environment values can't be empty" % k)
		elif isinstance(v, (unicode,int,float)):
			qube_args['env'][k] = str(v)
		elif isinstance(v, bool):
			qube_args['env'][k] = ['0','1'][v]
		elif not isinstance(v, str):
			raise TypeError('env.%s unsupported type: %s' % (k, type(v)))

	print('Nuke submit:')
	print(pprint.pformat(qube_args))
	print('-'*80)
	print('Command:\n',cmdline)
	print('-'*80)

	if not UNITTEST and writenodes:
		writepaths = [n['file'].value() for n in writenodes]
		for w in writepaths:
			print('mkdir', Path(w).parent.mkdir())

	if show_submit_gui:
		nuke.scriptSave()
		print('Saved',nukefile)
		launchgui(submitDict=qube_args)
		return qube_args
	elif UNITTEST:
		return qube_args
	else:
		nuke.scriptSave()
		print('Saved',nukefile)

		import qshot.entities.render.qube._qb as qb
		if not qb.ENABLE_QUBE:
			nuke.message('Qube is not available. Please run around in panic, or tell IT')
			return
		qube_args['agenda'] = qb.genchunks(10, framerange_str)
		jobs = qb.submit(qube_args)
		if show_result_dialog:
			nuke.message('Submitted job %i' % jobs[0]['id'])
		return jobs

def get_nuke_version(vray=False):
	#if vray:
	#	nuke_exe = 'C:/qvisten_pipeline/programfiles/Nuke10/Nuke10.0.exe'
	#else:
	if 'nuke11.1' in sys.executable.lower():
		return r"S:\pipeline\programfiles\applications\Nuke11Current\Nuke11.1.exe"

	nuke_exe = ''
	for i in range2(7,20):
		name = 'nuke%i' % i
		if name in sys.executable.lower():
			nuke_exe = 'S:/pipeline/programfiles/applications/Nuke%iCurrent/Nuke%i.0.exe' % (i,i)
			break
	if nuke_exe:
		print('[qshot] Using %s' % nuke_exe)
	else:
		print('[qshot] Not sure which Nuke version to use. Trying with Nuke 10')
		nuke_exe = "S:/pipeline/programfiles/applications/Nuke10Current/Nuke10.0.exe"
	return nuke_exe


def assert_proxy_off():
	if nuke.root()['proxy'].value():
		from qshot.qt import QtGui
		reply = QtGui.QMessageBox.question(
		    QtGui.QApplication.activeWindow(), 'Proxy Mode',
		    ("Proxy mode is enabled. That won't work on the farm.\n"
		     "Do you want to turn off proxy mode and submit the job?"),
		    QtGui.QMessageBox.Yes | QtGui.QMessageBox.No)

		if reply==QtGui.QMessageBox.Yes:
			nuke.root()['proxy'].setValue(False)
		else:
			nuke.message('Stubborn, eh? Nothing submitted.')
			return False
	return True



def has_local_paths():
	'''Returns False and shows error message if read or wite nodes have local path, or proxy mode is on'''
	def is_local(f):
		return f[:2].lower() in ('c:', 'd:', 'e:', 'f:')

	def check_nodes(nodetype):
		nodes = [n for n in nuke.allNodes(nodetype) if not n['disable'].value()]
		local_nodes = [n['name'].value() for n in nodes if is_local(n['file'].value())]
		empty_nodes = [n['name'].value() for n in nodes if not n['file'].value()]
		return nodes, local_nodes, empty_nodes

	def message(text):
		nuke.message(text)
		return True

	def local_nodes_warning(nodes):
		have_has = ('has','have')[len(nodes)>1]
		plural = ('','s')[len(nodes)>1]
		nuke.message("Can't submit to the renderfarm. %s %s local output path.\nPlease fix, or disable the node%s" \
		             % (', '.join(nodes), have_has, plural))
		return True

	rnodes,  rlocal_nodes,  rempty_nodes  = check_nodes('Read')
	qrnodes, qrlocal_nodes, qrempty_nodes = check_nodes('qRead')
	wrnodes, wrlocal_nodes, wrempty_nodes = check_nodes('Write')

# probably not check for readNodes at all - comp may not contain footage (if text etc)
##	if not rnodes and not qrnodes:
##		return message("No enabled qRead/Read nodes found")

	if rlocal_nodes or qrlocal_nodes:
		local_nodes = rlocal_nodes + qrlocal_nodes
		return local_nodes_warning(local_nodes)

	if not wrnodes:
		if not IGNORE_MISSING_WRITENODES:
			return False # Maybe NukeAssist

	if wrlocal_nodes:
		return local_nodes_warning(wrlocal_nodes)
	if wrempty_nodes:
		return message("Found Write nodes with no output path: " + ', '.join(wrempty_nodes))

##	readnodes, writenodes = [], []
##	for nodetype in ('qRead', 'Read', 'Write'):
##		nodes = [n for n in nuke.allNodes(nodetype) if not n['disable'].value()]
##		local_nodes = [n['name'].value() for n in nodes if nuke_hacks.is_local_drive(n['file'].value())]
##
##		if not nodes:
##			nuke.message("No enabled %sNodes found" % nodetype)
##			return True
##
##		if local_nodes:
##			have_has = ('has','have')[len(local_nodes)>1]
##			plural = ('','s')[len(local_nodes)>1]
##			nuke.message("Can't submit to the renderfarm. %s %s local output path.\nPlease fix, or disable the node%s" \
##						 % (', '.join(local_nodes), have_has, plural))
##			return True
	return False


def has_neatvideo():
	nodes = [n for n in nuke.allNodes() \
	         if n.Class()=='OFXcom.absoft.neatvideo_v2'\
	         and not n['disable'].value()]
	return len(nodes)>0


def has_sapphire():
	nodes = [n for n in nuke.allNodes() \
	         if '.sapphire.' in n.Class()\
	         and not n['disable'].value()]
	return len(nodes)>0


def get_writeNodes(selected_only=False):
	if not nuke.allNodes('Write'):
		if IGNORE_MISSING_WRITENODES:
			nuke.message(NO_WRITENODES_WARNING)
		else:
			nuke.message('No Write nodes found')
		return

	if selected_only:
		writenodes = nuke.selectedNodes('Write')
		disabled = [n.name() for n in writenodes if n['disable'].value()]
		if disabled:
			nuke.message('%s %s disabled. Please fix.' \
			             % (', '.join(disabled),
			                ['is','are'][len(disabled)>1]))
			return
		elif not writenodes:
			nuke.message('No Write nodes selected')
			return
		return writenodes

	allEnabledWrites  = [n for n in nuke.allNodes('Write') \
	                     if not n['disable'].value()]

	if not allEnabledWrites:
		if IGNORE_MISSING_WRITENODES:
			nuke.message(NO_WRITENODES_WARNING)
		else:
			nuke.message('No enabled Write nodes found')
		return
	return allEnabledWrites


def get_jobname(name, nukefile, projectname='', heavy=False, vray=False):
	if not name:
		name = Path(nukefile).stem
	if not projectname:
		projectname = resolve_path.resolve_path('project', nukefile)
	if vray:
		return '%s: %s (nuke/vray, %s)' % (projectname, name,USERNAME)
	elif heavy:
		return '%s: %s (nuke, %s) - Heavy' % (projectname, name,USERNAME)
	else:
		return '%s: %s (nuke, %s)' % (projectname, name,USERNAME)


def get_framerange(start=None, end=None, UNITTEST=False):
	if (start, end) != (None, None):
		return map2(int, (start, end))

	if IS_NUKE or UNITTEST:
		return map2(int, [nuke.animationStart(), nuke.animationEnd()])
		#range = '%s-%s' % map(int(nuke.animationStart()), int(nuke.animationEnd()))
		#rangeInc = int(nuke.animationIncrement())
		#if rangeInc > 1:
		#	range += 'x%s' % rangeInc
		#return range
	raise Exception('get_framerange')


def get_meta(nukefile, submitted_from, NUKECONF, UNITTEST=False):
	if not submitted_from and UNITTEST:
		submitted_from = 'unittest'
	writenodes = nuke.allNodes('Write')
	write_path = writenodes and writenodes[0]['file'].value() or 'unknown'

	meta = {
	    '# qshot_version': qshot.__version__,
	    '# submitted_with': __file__,
	    '# render_settings': rset.__file__,
	    '# render config class': NUKECONF.__class__.__name__,
	    '# submitted_from': submitted_from,
	    '# hostname': socket.gethostname(),
	    '# SOURCE': nukefile,
	    '# OUTPUT': write_path
	}
	#'qrender': qrender.__package_name__,
	#'qshot': 'qshot %s' % qshot.__version__,
	return meta


#-------------------------------------------------------------------------------


def launchgui(qubeguiPath='', submitDict=None, movieDict=None, guiargs=''):
	'''launch the QubeGUI with the specified parameters'''
	debug('')

	# Construct command for the specific platforms
	def build_command(qubeguiPath, cmdDict):
		debug('build_command: '+str(locals()))

		if sys.platform[:3] == 'win':
			if cmdDict.get('qubeguiPath', '') == '':
				cmdDict['qubeguiPath'] = 'C:/Program Files/pfx/qube/bin/qube.exe'
			if not os.path.exists(cmdDict['qubeguiPath']):
				cmdDict['qubeguiPath'] = 'C:/Program Files (x86)/pfx/qube/bin/qube.exe'
			cmd = r'start "QubeGUI Console" /B "%(qubeguiPath)s" %(qubeguiArgString)s'% cmdDict
		elif sys.platform == 'darwin':
			if cmdDict['qubeguiPath'] == '': cmdDict['qubeguiPath'] = '/Applications/pfx/qube/qube.app'
			cmd = r'%(qubeguiPath)s/Contents/MacOS/qube %(qubeguiArgString)s >/dev/null 2>&1  &'% cmdDict
		elif sys.platform[:5] == 'linux':
			if cmdDict['qubeguiPath'] == '': cmdDict['qubeguiPath'] = '/usr/local/pfx/qube/bin/qube'
			cmd = r'%(qubeguiPath)s %(qubeguiArgString)s >/dev/null 2>&1  &'% cmdDict
		else:
			raise "Unknown platform"
		return cmd


	cmdDict = {
	    'qubeguiPath': qubeguiPath,
	    'qubeguiArgString': '',
	}
	if submitDict:
		cmdDict['qubeguiArgString'] += ' --submitDict "%s"'%submitDict
	if guiargs:
		cmdDict['qubeguiArgString'] += ' '+guiargs

	cmd = build_command(qubeguiPath, cmdDict)

	result = os.system(cmd)
	if result:
		raise Exception('Submit failed')


if __name__=='__main__':
	import qrender.submit._unittest__submit_nuke as test
	test.main()