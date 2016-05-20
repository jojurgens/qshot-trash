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

'''
import qshot.programs.nuke.submit_qube as sub
reload(sub)
sub.submit_from_nuke(gui=True, submitted_from='nuke_gui')
'''

import os, sys
import pprint

USERNAME = os.getenv('USER', os.getenv('USERNAME')).lower()
IS_NUKE = 'nuke' in sys.executable.lower()

if IS_NUKE:
	import nuke
else:
	# Nuke package placeholder for unittesting
	import qshot.programs.nuke.dummy_nuke as _dummy_nuke
	nuke = _dummy_nuke.DummyNuke()

#-------------------------------------------------------------------------------

NUKE_PATH = os.getenv('NUKE_PATH')
if IS_NUKE and not NUKE_PATH:
	nuke.message('The NUKE_PATH environment variable has not been set.\n'
		         'Usually, this should be set to\n'
		         'S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke\n'
		         'or\n'
		         'S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke2\n')
	raise OSError('NUKE_PATH not set')
elif 'qscripts' not in NUKE_PATH:
	# hakke only fix haha
	NUKE_PATH = 'S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke2'

#-------------------------------------------------------------------------------
try:
	import qrender
except:
	sys.path.append(r'S:\pipeline\qscripts\qScripts_beta\qscripts\packages\qrender\qrender_2_2')
	import qrender

import qshot
import qconfig
import qrender.config as qrender_config1
import qrender.config2 as qrender_config2
from qshot import Path
##from qshot.programs.nuke.main import get_nuke_version
##import qshot.programs.nuke as qnuke
##import qshot.programs.nuke.hacks as nuke_hacks
import qrender.submit.shared as shared
import qshot._shameful_hacks as shame
import qshot.projectpaths.resolve_path as resolve_path


### Add our version of Qube's api.
### The default Qube install only includes the api for one version of Python.
### This one works with Python 2.6 and 2.7 - 32 *and* 64 bit
##if r'C:\qvisten_pipeline\python\qube_api' not in sys.path:
##	sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
try:
	import apps.qube as qb
except:
	sys.path.append(r'S:\pipeline\qscripts\qscripts_current\qscripts')
	import apps.qube as qb
#import qshot.loggers as loggers
#debug = loggers.register_logger('apps.nuke.menus.qube_menu').debug
def debug(x):
	print ': '+x

#-------------------------------------------------------------------------------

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
                     qshot_resubmit = False,
                     env = None,
                     UNITTEST = False):
	if not submitted_from and UNITTEST:
		submitted_from = 'unittest'

	debug('submitNuke_render (%s)' % __file__)
	debug(str(locals()))
	print __file__
	print ('submitNuke_render(**%s)' % locals())

	if not assert_proxy_off():
		return
##	if neatvideo is None:
##		neatvideo = has_neatvideo()
##	if sapphire is None:
##		sapphire = has_sapphire()

	if not nukefile:
		if IS_NUKE:
			nukefile = str(nuke.root().name())
			debug('nukefile not set; using file name')
		else:
			raise ValueError("Argument 'nukefile' not specified")

##	if has_local_paths():
##		return


	nuke_exe   = get_nuke_executable()
	name       = get_jobname(name, nukefile)
	if qshot_resubmit:
		name += ' exr resubmit'

##	jobtype    = qrender_config2.get_jobtype('nuke', sapphire=sapphire, neatvideo=neatvideo)
	jobtype    = 'nuke'
	framerange = get_framerange(start, end, UNITTEST)
	if framerange[0]==framerange[1]:
		framerange_str = framerange[0]
	else:
		framerange_str = '%s-%s' % (framerange[0],framerange[1])

	if qshot_resubmit and not IS_NUKE:
		writeNodes_str = 'qWrite_master,qWrite_jpeg'
	else:
		writenodes = get_writeNodes(selected_only)
		if selected_only:
			if not writenodes:
				return
			writeNodes_str = ','.join([n.name() for n in writenodes])
		else:
			writeNodes_str = ''

	foundry_license = qconfig.getenv('FOUNDRY_LICENSE_FILE')#os.getenv('FOUNDRY_LICENSE',

	# Sometimes backslashes fail in Qube when we have \f in the string:
	foundry_license = foundry_license.replace('\\','/')

	import qshot

	env = env or {}
	default_env = {'NUKE_PATH': NUKE_PATH,
	               'FOUNDRY_LICENSE': "\\\\QLICENSE\\license\\foundry_client.lic",
	               #'stupid_var': os.getenv('STUPID_VAR'),
	               'goddamnit_1_qconfig': foundry_license,
	               'goddamnit_2_raw': r"\\QLICENSE\license\foundry_client.lic",
	               'jobtype': jobtype,
	               'show_submit_gui': show_submit_gui,
	               'qshot_version': qshot.__detailed_version__,
	               'submitted_from': __file__.replace('.pyc','.py'),
	               'qrender_version': '%s (%s)' % (qrender.__version__, qrender.__file__.replace('.pyc','.py'))}
	#'QSHOT_RESUBMIT_EXR': ['0','1'][qshot_resubmit]}
	default_env.update(get_meta(submitted_from))
##	import pprint
##	pprint.pprint(env)

	for k, v in default_env.items():
		if k not in env:
			env[k] = v

##	#"%(writeNodes_str)s -X "
	# "S:/pipeline/programfiles/applications/Nuke9Current/Nuke9.0.exe" -t -x -m 1 -- QB_CONVERT_PATH(G:/hakkebakke/footage/q022.0/shots/q022.0_s012.0/comp/q022.0_s012.0_comp_v003_alv.nk)  QB_FRAME_START,QB_FRAME_END,QB_FRAME_STEP
	logfile = nukefile.replace('.nk','.log')
	pyscript = 's:/pipeline/qscripts/deploy/qshot_2_6_0/qshot/programs/nuke/called_on_render_start.py'
	cmdline = [r'"{nuke_exe}" ',
	           '-t ',                   # terminal only (no gui); if <script> is a .py file it will be executed
	           '-x "{nukefile}"',       # execute the script (rather than edit it)
	           '--Pf "{logfile}"',      # set filename to write performance profile to after render. This will turn on measurement of performance metrics
	           '--script "{pyscript}"', # runs the specified python script on startup
	           'QB_FRAME_START,QB_FRAME_END,QB_FRAME_STEP']
	cmdline = '  '.join(cmdline).format(**locals())
	#'--X "{writeNodes_str}"',# only execute these nodes (comma-separated list)

	qube_args = {
		'cpus':      qrender_config2.get_setting('nuke', 'cpus'), # todo: config license count
	    'max_cpus':  -1, #If this is the only job, use all available licenses. SwedishComment
		'name':      name,
		'prototype': 'cmdrange',
		'env':       env,
##	    'regex_highlights': '\n'.join(['SKROT_TRYNE',
##	                                  r'^Nuke \d+\.\d+.*',
##	                                  r'^Nuke thread count: \d+',
##	                                  r'^Licence expires on.*',
##	                                  r'^[qshot]*',
##	                                  r'^[nuke*']),
		'package' : {
		    'executable':     nuke_exe,
		    'cmdline':        cmdline,
		    'simpleCmdType':  'Nuke (cmdline)',
		    'script':         nukefile,
		    'rangeChunkSize': 10,
		    'rangeExecution': 'chunks:10',
		    'range':          framerange_str,
		    'executeNodes':    writeNodes_str, # whats this?
		    #'frameCount': 	  (framerange[1]-framerange[0]+1),
		    #'regex_errors': qrender_config2.get_regex_errors('nuke'),
		    #'regex_highlights': qrender_config2.get_regex_highlights('nuke'),
		    #'regex_outputPaths': r'Writing (.*) took [0-9.\-]+ seconds'
	        'regex_maxLines': 100,
	        'regex_highlights': '\n'.join([r'^Nuke \d+\.\d+.*',
	                                       r'^Nuke thread count: \d+',
	                                       r'^Licence expires on.*',
	                                       r'^QSHOT*']),
		}
	}
	for k, v in qrender_config1.qube_defaults.items():
		if k not in qube_args:
			qube_args[k] = qrender_config1.qube_defaults[k]


	_omitgroups = ('hq' if ('solan2' in nukefile or 'hakkebakke' in nukefile)
	               else 'sm')
	for i in (1,2): # why running this twice?
		qube_args.update({'priority':     qrender_config2.get_setting(jobtype, 'priority', **qube_args)})
		qube_args.update({'groups':       'nuke'}) # qrender_config2.get_setting(jobtype, 'groups', **qube_args)
		qube_args.update({'omitgroups':   _omitgroups})
		qube_args.update({'reservations': qrender_config2.get_setting(jobtype, 'reservations', **qube_args)})

	for k,v in qube_args.items():
		if isinstance(v, unicode):
			qube_args[k] = str(v)

	for k,v in qube_args['package'].items():
		if isinstance(v, unicode):
			qube_args['package'][k] = str(v)

	for k,v in qube_args['env'].items():
		# show_submit_gui submits can only take str, so standardise to that
		# also, stupid Qube doesnt support unicode
		if v in (None, ''):
			raise ValueError("env['%s']: environment values can't be empty" % k)
		elif isinstance(v, (unicode,int,float)):
			qube_args['env'][k] = str(v)
		elif isinstance(v, bool):
			qube_args['env'][k] = ['0','1'][v]
		elif not isinstance(v, str):
			raise TypeError('env.%s unsupported type: %s' % (k, type(v)))

	print 'Nuke submit:'
	print pprint.pformat(qube_args)
	print '-'*80
	print 'Command:\n',cmdline
	print '-'*80

	if not UNITTEST and not qshot_resubmit:
		writepaths = [n['file'].value() for n in writenodes]
		for w in writepaths:
			print 'mkdir', Path(w).parent.mkdir()

	if qshot_resubmit:
		import qb
		qube_args['agenda'] = qb.genchunks(10, framerange_str)
		jobs = qb.submit(qube_args)
		return jobs

	elif show_submit_gui:
		nuke.scriptSave()
		print 'Saved',nukefile
		launchgui(submitDict=qube_args)
		jobs = None

	elif UNITTEST:
		return qube_args

	else:
		nuke.scriptSave()
		print 'Saved',nukefile
		# Add our version of Qube's api.
		# The default Qube install only includes the api for one version of Python.
		# This one works with Python 2.6 and 2.7 - 32 *and* 64 bit
		if r'C:\qvisten_pipeline\python\qube_api' not in sys.path:
			sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
		import qb
		qube_args['agenda'] = qb.genchunks(10, framerange_str)
		jobs = qb.submit(qube_args)
		if show_result_dialog:
			nuke.message('Submitted job %i' % jobs[0]['id'])
		return jobs


def get_nuke_executable():
	if 'nuke8' in sys.executable.lower():
		nuke_exe = 'S:/pipeline/programfiles/applications/Nuke8Current/Nuke8.0.exe'
	elif 'nuke9' in sys.executable.lower():
		nuke_exe = "S:/pipeline/programfiles/applications/Nuke9Current/Nuke9.0.exe"
	elif 'nuke10' in sys.executable.lower():
		nuke_exe = "S:/pipeline/programfiles/applications/Nuke10Current/Nuke10.0.exe"
	else:
		print '[qshot] Not sure which Nuke version to use. Trying with Nuke 10'
		nuke_exe = "S:/pipeline/programfiles/applications/Nuke10Current/Nuke10.0.exe"
	return nuke_exe


def assert_proxy_off():
	if nuke.root()['proxy'].value():
		from qshot.qt import QtGui
		reply = QtGui.QMessageBox.question(QtGui.QApplication.activeWindow(),
		                'Proxy Mode',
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
	def check_nodes(nodetype):
		nodes = [n for n in nuke.allNodes(nodetype) if not n['disable'].value()]
		local_nodes = [n['name'].value() for n in nodes if shame.is_local(n['file'].value())]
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
		return message("No enabled Write nodes found")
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

		if not writenodes:
			nuke.message('No Write nodes selected')
			return
		return writenodes

	allEnabledWrites  = [n for n in nuke.allNodes('Write') \
	                     if not n['disable'].value()]

	if not allEnabledWrites:
		nuke.message('No enabled Write nodes found')
		return
	return allEnabledWrites


def get_jobname(name, nukefile, projectname=''): # hackety hop
	if not name:
		name = Path(nukefile).stem
	if not projectname:
		projectname = resolve_path.resolve_path('project', nukefile)
	return 'hakke: %s (nuke, %s)' % (name,USERNAME)
	#return get_jobname(name, projectname=projectname, jobtype='nuke')


def get_framerange(start=None, end=None, UNITTEST=False):
	if (start, end) != (None, None):
		return map(int, (start, end))

	if IS_NUKE or UNITTEST:
		return map(int, [nuke.animationStart(), nuke.animationEnd()])
		#range = '%s-%s' % map(int(nuke.animationStart()), int(nuke.animationEnd()))
		#rangeInc = int(nuke.animationIncrement())
		#if rangeInc > 1:
		#	range += 'x%s' % rangeInc
		#return range
	raise Exception('get_framerange')


def get_meta(submitted_from):
	import socket
	if IS_NUKE:
		writenodes = nuke.allNodes('Write')
		write_path = writenodes and writenodes[0]['file'].value() or ''
	else:
		write_path = 'unknown'



	meta = {
		'submitted_from': submitted_from,
	    'submit_script': __file__.replace('.pyc','.py'),
		'hostname': socket.gethostname(),
	    'qshot_version': getattr(qshot, '__detailed_version__', qshot.__version__),
		'output': write_path,
	    'qshot_version': qshot.__detailed_version__,
	    'qrender_version': '%s (%s)' % (qrender.__version__, qrender.__file__.replace('.pyc','.py')),
	    'qrender_script': qrender.__file__.replace('.pyc','.py'),
	}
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

	print '-'*80
	print cmd
	print '-'*80


	result = os.system(cmd)
	if result:
		raise Exception('Submit failed')
	return result


if __name__=='__main__':
	import qrender.submit._unittest__submit_nuke as test
	test.main()