import os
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
import qscripts_config as qsconfig
from qconfig.drives import * # deprecate; use separate import

# ------------------------------------------------------------------------------

SERVER = qsconfig.server
USER = os.environ.get('USER', os.environ.get('USERNAME', 'unknown'))

def refresh():
	pass

# RENDER SETTINGS
framenum_padding = 4
frame_padding = 4
default_manager = 'qube'

# QUBE SETTINGS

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
    'RuntimeError', 'StandardError', 'SyntaxError', 'SystemError', 'SystemExit',
    'TypeError', 'ValueError', 'WindowsError')

errors_anywhere_in_line = {
    'rvio': ['can\'t get rvio or rv license',
             'No plugin found can read', # probably corrupt exr
             'QTNewDataReferenceFromFullPathCFString() failed',
             'No files in sequence',
             'No matching license,',
             'Out of memory',
             'Please install Apple QuickTime'
             ],
    'nuke': ['License server does not support this product'], # sapphire
    'maya': ['The system cannot find the path specified'],
    'arnold': ['No such file or directory',
               'Failed OpenEXR write',
               'render terminating early:  received abort signal',
               'OpenEXR exception: Cannot open image file', # Arnold can't write
               'Error checking out license for arnold',
               'could not connect to license server',
               'Could not connect to RLM server',
               'All licenses in use'
               ],
    #'python': ('ImportError|TypeError|KeyError|IndentationError|OSError|WindowsError|'+
    #          'SyntaxError|AssertionError|NameError')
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
    'arnold': 'qArnold*|qSubmit*|qError*|% done|licensing*',
    'geocache': 'qCache*',
    'mayasw': 'Time For\nTotal Elapsed Time\nFrame triangle count:',
    'rvio': 'writing frame'
}

regex_outputPaths = {
    'ass': 'Write ass (.*)',
    'arnold': 'Start rendering (.*)',
    'geocache': 'Exported cache to (.*)',
    'mayasw': 'Finished Rendering (.*)\.',
    'rvio': r'^Writing (.*mov)$' # fnmatch.translate('writing*.mov')
}

# ------------------------------------------------------------------------------
# DRIVE SETTINGS


# ------------------------------------------------------------------------------
# QUBE DEFAULTS
# This will eventually support project specific overrides
qube_defaults = dict(
    cpus = 5,
    priority = 50,
    retrysubjob = -1,
    retrywork = -1
)
def get_qube_defaults(project, **kwargs):
	return qube_defaults

# ------------------------------------------------------------------------------
# RESERVATIONS
reservations = {
    'rvio':   'host.processors=1+,global.rvio=1',
    'ass':    'host.processors=1+',
    'arnold': 'host.processors=1+,global.arnold=1',
    'nuke':   'host.processors=1+,global.nuke=1'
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

def get_app(application, app_path, app_version, **kwargs):
	# TODO: Project overrides? Version overrides!
	if app_path and '%' not in app_path:
		return app_path

	if application=='maya':
		raise ValueError('Please specify mayabatch or mayarender for the application path')

	if application not in app_paths:
		raise ValueError('No application path has been defined for ' + application)

	exe = app_path or app_paths[application]

	if '%s' in exe:
		version = ''
		if app_version:
			version = app_version.get(application)
		else:
			# NEW BUG HERE! NO NO NO
			app_version = {}
		if not version and 'maya' in application and 'maya' in app_version: # allow using 'maya' rather than mayabatch/mayarender
			version = app_version['maya']
		else:
			version = app_versions.get(application)

		if not version:
			raise ValueError('No application version has been defined for ' + application)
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



# NEW STUFF GOES HERE!


# ------------------------------------------------------------------------------
# PRIORITIES
# Sets default Qube priorities for different job types
# Most of these have not been implemented yet

priorities = {
    'nuke': 40,
    'nuke_denoise': 30,
    'ass': 50,
    'arnold': 50,
    'ass_single_frame': 45,
    'arnold_single_frame': 45,
    'rvio_playblast': 20,
    'rvio_qshot': 30,
    'health_check': 10,
    'python': 1,
    'maya_command': 10,
}

# deprecate this
#qube_groups = {
#    'nuke': {638: 'nuke6.3v8', 701: 'nuke7.0v1'}[qsconfig.nuke_version]
#

if __name__=='__main__':
	import pprint
	print pprint.pformat(locals())
