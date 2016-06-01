#print '[qSubmit] config.py: Start import of config'
#print '[qSubmit] config.py: '+__file__

import os, sys
import socket
try:
	from qrender.util import *
except:
	from qrender_util import *

try:
	# if package is qrender
	from _dependencies.qpath import Path
	from _dependencies.dicts import sdict
except:
	# if script is in another package's dependency folder
	from qpath import Path
	try:
		from dicts import sdict
	except:
		# last resort
		from qlib.dicts import sdict

# Import main config
# note: Even if executing from beta version, qsubmit always imports from
# release folder, so do any beta overrides here
try:
	import qscripts_config as qsconfig
except:
	# todo: assert that usersetup has run, and is the right version
	#print '[qSubmit] config.py: Importing qscripts_config failed. Setting sys.path'
	sys.path.append(r'S:\pipeline\qscripts\qscripts_current\qscripts')
	try:
		import qscripts_config as qsconfig
	except:
		import qshot.lib._qscripts_config as qsconfig

SERVER = qsconfig.server

USER = os.environ.get('USER', os.environ.get('USERNAME', 'unknown'))

def refresh():
	pass

# RENDER SETTINGS
framenum_padding = 4
frame_padding = 4
default_manager = 'qube'

# QUBE SETTINGS
#m errors, beginning of string
##'''
##Start of the line, it is not The End
##This is not the start of the line; it's the end
##This is in the middle somewhere
##
##^\b(Start of|middle of|the end)(?# Match from beginning of line, case sensitive)
##^.*\b(start of|middle of|the end)(?# Match anywhere in line, not case sensitive)
##(Start|middle|end)$(?# Match end of line, case sensitive)
##'''
##'''
##^\b(Error: SystemExit: 1|Exception|ImportError|TypeError|KeyError|IndentationError|OSError|RuntimeError|SyntaxError|ERROR: No files in sequence)(?# Match from beginning of line, case sensitive)
##^.*\b(can't get rvio or rv license|No such file or directory|OpenEXR exception: Cannot open image file)(?# Match anywhere in line, not case sensitive)
##'''
# ERROR REGEX
# Add any phrases you want to cause render errors here

'''
Plugin error handling
Error: line 1: RuntimeError: file <maya console> line 1: Plug-in, "shaveNode.mll", was not found on MAYA_PLUG_IN_PATH.
Error: file: N:/pelle2/footage/q999.9_s999.9_pelle1Tests/cache/camera.ma line 8: RuntimeError: file <maya console> line 1: Plug-in, "aiLocatorNode.mll", was not found on MAYA_PLUG_IN_PATH.
'''
'''
job 13720 hang
* Arnold 4.1.2.0 windows icc130 oiio10202 rlm1012 2013/11/25 16:38:51
* CRASHED in RaiseException at 00:00:00
* signal caught: error E06D7363
'''

errors_start_of_line = (
    'Error: SystemExit: 1|'+
    'Error: Exception:|'+
    'Error: RuntimeError:|'+
    'Invalid flag: -' # maya batch
    )#|ERROR: No files in sequence')
'''Regular Expressions used to detect errors at the beginning of a line in the job's output'''

##'ArithmeticError', 'EOFError', 'GeneratorExit', 'KeyboardInterrupt', 'MemoryError',
##'OverflowError', 'ReferenceError', 'StopIteration''UnboundLocalError',
##'UnicodeDecodeError', 'UnicodeEncodeError', 'UnicodeError',\'ZeroDivisionError'
##'UnicodeTranslateError',
_python_errors = (
    'Failed to execute Python script',
    'ArnoldError',
    'AssertionError', 'AttributeError', 'EnvironmentError',
    'FloatingPointError', 'IOError', 'ImportError', 'IndexError',
    'LookupError', 'NameError', 'NotImplementedError', 'OSError',
    'StandardError', 'SyntaxError', 'SystemError', 'SystemExit',
    'TypeError', 'ValueError', 'WindowsError')
# ignore: 'RuntimeError'

errors_anywhere_in_line = {
    'rvio': ['can\'t get rvio or rv license',
             'No plugin found can read', # probably corrupt exr
             'QTNewDataReferenceFromFullPathCFString() failed',
             'No files in sequence',
             'No matching license,',
             'Out of memory',
             'Please install Apple QuickTime'
             ],
    'nuke': ['License server does not support this product', # sapphire
             'A Sapphire internal error has occurred. Please save your work soon and restart'], # those monkeys
    'maya': ['The system cannot find the path specified'],
    'arnold': ['No such file or directory',
               'Failed OpenEXR write',
               'Error: line 1: EOL while scanning string literal',
               'render terminating early:  received abort signal',
               'OpenEXR exception: Cannot open image file', # Arnold can't write
               'Error checking out license for arnold',
               'could not connect to license server',
               'Could not connect to RLM server',
               'All licenses in use',
               'Failed to load MTOA plugin' #Ass
               ],
    'python': '|'.join(_python_errors)
    # Dont die on Exception and RuntimeError in the middle of an output line;
}
'''Regular Expressions used to detect errors anywhere in a line in the job's output'''

def get_regex_errors(type):
	if type=='python':
		errors_anywhere = ''
	else:
		errors_anywhere = '|'.join(errors_anywhere_in_line[type]) + '|'
	return (r'^\b(%s)' % errors_start_of_line + '\n' +
	        r'^.*\b(%s)' % (errors_anywhere + errors_anywhere_in_line['python']))

regex_highlights = {
    'arnold': 'qArnold*|qSubmit*|qError*|% done|licensing*|total peak',
    'geocache': 'qCache*',
    'mayasw': 'Time For\nTotal Elapsed Time\nFrame triangle count:',
    'rvio': 'writing frame'
}

regex_outputPaths = {
    #'ass': 'Write ass (.*)', OLD ASS OUTPUT
    'ass': 'Ass out (.*)',
    'arnold': 'Start rendering (.*)',
    'geocache': 'Exported cache to (.*)',
    'mayasw': 'Finished Rendering (.*)\.',
    'rvio': r'^Writing (.*mov)$' # fnmatch.translate('writing*.mov')
}

# ------------------------------------------------------------------------------
# DRIVE SETTINGS

# the drive containing the scripts folder
drive_s = r'//qfile01/pipeline/'
drive_s = 'S:/'
sysdrive = os.environ.get('SYSTEMDRIVE') + '/'

def path_hack():

	paths = sdict(
        root = sdict(# keep this for backwards compatibility
            feature = 'N:/',
            commercial = 'P:/',
            series = 'Q:/'
            ),
        drives = sdict(
            feature = 'n:',
            commercial = 'n:',
            series = 'n:'
            ),
        drives_unc = sdict(
            feature = r'\\%s\feature' % SERVER,
            commercial = r'\\qfile01\commercial',
            series = r'\\qfile01\series',
            scripts = r'\\qfile01\pipeline',
            ),
        drivemap = sdict(**{
            'n:': r'\\%s\feature' % SERVER,
            #'n' : r'\\rendermanager\feature',
            'p:':r'\\qfile01\commercial',
            #'p:': r'\\qfile01\commercial',
            'q:':r'\\qfile01\series',
            #'q' : r'\\qfile01\series',
            's:':r'\\qfile01\pipeline',
            #'s' : r'\\qfile01\pipeline',
        }),
        seq_files_name = 'seq_files',
        seq_files_flat = False,
        asset = sdict(
            dev_name = 'dev')
        )
	if os.environ['USERDOMAIN'] == 'knut':
		# Just some debugging at home. This will break on any other machine
		# than mine, haha
		# TODO: Move this to site specific override
		paths.update({
	        'drivemap': sdict(**{
	            'n:': r'\\knut\n',
	            #'n' : r'\\knut\n',
	            'p:': r'\\knut\p',
	            #'p:': r'\\knut\p',
	            'q:': r'\\knut\q',
	            #'q' : r'\\knut\q',
	            's:': r'\\knut\s',
	            #'s' : r'\\knut\s',
	        }),
	        'drives_unc': sdict(
	            feature = r'\\%s\feature' % SERVER,
	            commercial = r'\\qfile01\commercial',
	            series = r'\\qfile01\series',
	            scripts = r'\\qfile01\pipeline',
	        )
	    })

	"""
	# ugly unc hack for askim studio - CARLS and RASMUS machines only
	# OH FOR CRYING OUT LOUD, did that ever come back and bite me in the ass!
	if socket.gethostname().lower() in ('stasjon68','stasjon69'):
		paths['drivemap']['n'] = r'\\solanfile\drop'
		paths['drivemap']['s'] = r'\\solanfile\drop\pipeline'
		paths['drives_unc']['feature'] = r'\\solanfile\drop'
		paths['drives_unc']['scripts'] = r'\\solanfile\drop\pipeline'
	"""

	return paths

drivemap = path_hack().drivemap


if os.environ['USERDOMAIN'].lower() == 'knut':
	drive_s = '//knut/s/'
	# Just some debugging at home. This will break on any other machine than mine, haha
	pathMapping = {
	    's:': r'\\knut\s',
	    'p:': r'\\knut\p',
	    'n:': r'\\knut\n',
	    'q:': r'\\knut\q',
	}

# ------------------------------------------------------------------------------
# RENDER TEMP PATHS

render_temp_root= {
	's:':                          qsconfig.tempdrive,# + r'\scripts',
	r'\\%s\pipeline' % SERVER:     qsconfig.tempdrive,# + r'\scripts',
	'n:':                          qsconfig.tempdrive,# + r'\feature',
	r'\\%s\feature' % SERVER:      qsconfig.tempdrive,# + r'\feature',
	'p:':                          qsconfig.tempdrive,# + r'\production',
	r'\\%s\production' % SERVER:   qsconfig.tempdrive,# + r'\production',
	'q:':                          qsconfig.tempdrive,# + r'\series',
	r'\\%s\series' % SERVER:       qsconfig.tempdrive,# + r'\series',

	# testing shit at home
    r'\\knut\s':                  qsconfig.tempdrive,# + r'\scripts',
	r'\\knut\n':                  qsconfig.tempdrive,# + r'\feature',
	r'\\knut\p':                  qsconfig.tempdrive,# + r'\production',
}

# ------------------------------------------------------------------------------
# QUBE DEFAULTS
# This will eventually support project specific overrides
qube_defaults = dict(
    cpus =               -1,
    priority =           50,
    retrysubjob =         3,
    retrywork =           3,
    retrywork_delay =    30,
    timeout =        604800,
    agenda_timeout = 604800,
##    callbacks = [{'code': 'fail-subjob-self',
##                  'language': 'qube',
##                  'triggers': 'timeout-subjob-self-*'},
##                 {'code': 'fail-work-self',
##                  'language': 'qube',
##                  'triggers': 'timeout-work-self-*'}]
)
def get_qube_defaults(project, **kwargs):
	return qube_defaults

# ------------------------------------------------------------------------------
# RESERVATIONS
reservations = {
    'rvio':   'host.processors=1+,global.rvio=1,global.xxx=5',
    'ass':    'host.processors=1+,global.xxx=5',
    'arnold': 'host.processors=1+,license.arnold=1,global.xxx=5',
    'nuke':   'host.processors=1+,license.nuke_r=1,global.xxx=5'
}
prototype = {
    'arnold': 'cmdrange',
    'ass':    'cmdrange',
    'nuke':   'cmdrange'
}

# ------------------------------------------------------------------------------

# ENVIRONMENT VARIABLES
arnold_license_host = qsconfig.arnold_license_host
arnold_rlm_license = qsconfig.arnold_rlm_license

# ------------------------------------------------------------------------------
# PROGRAM/SCRIPT PATHS
# deprecate these?:
maya_version = qsconfig.maya_version
maya_exe = qsconfig.maya_exe
mayabatch_exe = qsconfig.mayabatch_exe
python_64 = qsconfig.python_64

try:
	rv_version = qsconfig.rv_version
	rvio_exe = qsconfig.rvio_exe_server
	rv32 = qsconfig.rv32_server
	rv64 = qsconfig.rv64_server
##	from qsconfig import rv_version
##	from qsconfig import rvio_exe_server as rvio_exe
##	from qsconfig import rv32_server as rv32
##	from qsconfig import rv64_server as rv64
except:
	rv_version = '3.12.15' # ahhhhrggg
	rvio_exe = r'S:\pipeline\programfiles\rv\rv-win32-x86-%s\bin\rvio.exe' % rv_version
	rv32     = r'S:\pipeline\programfiles\rv\rv-win32-x86-%s\bin\rv.exe' % rv_version
	rv64     = r'S:\pipeline\programfiles\rv\rv-win64-x86-%s\bin\rv.exe' % rv_version


def get_qArnold_py():
	import apps.arnold
	qArnold_path = apps.arnold.__submit_script__
	if not Path(qArnold_path).exists():
		raise OSError('Arnold script not found: ' + qArnold_path)
	return qArnold_path

app_paths = {
    'mayabatch': 'C:/Program Files/Autodesk/Maya%s/bin/mayabatch.exe',
    'mayarender': 'C:/Program Files/Autodesk/Maya%s/bin/Render.exe',
    'rvio': rvio_exe.replace('32', '%s'),
    #'arnold_submit_py': arnold_submit_py,
    'python_64': r'c:\Python26_x64\python.exe'
}
app_versions = {
    'maya': maya_version,
    'mayabatch': maya_version,
    'mayarender': maya_version,
    'rvio': rv_version
}

def get_app(app, app_path, app_version, **kwargs):
	# TODO: Project overrides? Version overrides!
	if app_path and '%' not in app_path:
		return app_path

	if app=='maya':
		raise ValueError('Please specify mayabatch or mayarender for the application path')

	if app not in app_paths:
		raise ValueError('No application path has been defined for ' + app)

	exe = app_path or app_paths[app]

	if '%s' in exe:
		version = ''
		if app_version:
			version = app_version.get(app)
		else:
			# NEW BUG HERE! NO NO NO
			app_version = {}
		if not version and 'maya' in app and 'maya' in app_version: # allow using 'maya' rather than mayabatch/mayarender
			version = app_version['maya']
		else:
			version = app_versions.get(app)

		if not version:
			raise ValueError('No application version has been defined for ' + app)
		exe = exe % version
	return exe

# ------------------------------------------------------------------------------
# RENDER TYPES

rendertypes = {
    'maya_sw': {
        'simpleCmdType': 'Maya BatchRender (file)',
        'renderer': ('file', 'sw')
    }
}
rendertypes['renderblast'] = rendertypes['maya_sw']


# ------------------------------------------------------------------------------
# PRIORITIES
# Sets default Qube priorities for different job types
# Most of these have not been implemented yet

priorities = {
    'nuke': 41,
    'nuke_denoise': 31,
    'ass': 51,
    'arnold': 51,
    'ass_single_frame': 45,
    'arnold_single_frame': 45,
    'rvio_playblast': 21,
    'rvio_qshot': 31,
    'health_check': 10,
    'python': 2,
    'maya_command': 11,
}
#print '[qSubmit] ass_export.py: Finished import of config'

if __name__=='__main__':
	import pprint
	print pprint.pformat(locals())
