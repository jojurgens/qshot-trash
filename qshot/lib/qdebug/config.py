import os, sys
try:
try:
	import studio.config2
	ROLLBAR             = studio.config2.rollbar_enabled
	ROLLBAR_MAX_REPORTS = studio.config2.rollbar_max_reports
	ROLLBAR_TOKENS      = studio.config2.rollbar_tokens
except:
	ROLLBAR = True
	ROLLBAR_MAX_REPORTS = 10
	ROLLBAR_TOKENS = {
		'qshot':    '2a29e69d5e0a41259a9d2ca1743011c6',
		'studio':   '490d57ced429454780c9695cd4613c66',
		'qscripts': '57547325d92f43138478382a6d17a6de',
		'qdebug':   '772748c688f84c0d8a745af5a21ef518',
		'mayatest': '079386c2d3f84cbea9c107067d66d4cf',
		'test':     '83869637e8fd452bbf791ab26cfaeaae',
		'deadline': '11d3b5e0eaf2466ca78b85de2b7be0b6',
		'qclock':   '1350f328be4649fdbf8133092f5d6c74',
		'qpublish': 'e13142cad87742648d5dc5d92f5ee156',
		'qudini':   '8bfed6a4af7349d0aa2e9056ae5ed474',
		'qapi':     '27fc3401d03f4b84b6e1f6d15afff40e',
		'qsync':    '63b68e3bbdab4333a7ff3ac803306139'
	}

RAISE_CAUGHT_EXCEPTIONS = (
	'dev' in __file__.lower() and os.getenv('RAISE_CAUGHT_EXCEPTIONS') != '0'
) or os.getenv('RAISE_CAUGHT_EXCEPTIONS') == '1'
"""
 Always raise caught exceptions if running with qdebug dev or env var is 1
 """

REPORT_CAUGHT_EXCEPTIONS = True
PRINT_CAUGHT_EXCEPTIONS  = True

DIE_ON_RAISE_HELL = 'dev' in __file__.lower()
REPORT_RAISED_HELL = False

# Set the default RollBar project
if os.getenv('ROLLBAR_PROJECT'):
	ROLLBAR_PROJECT = os.getenv('ROLLBAR_PROJECT')
elif 'maya' in sys.executable.lower():
	ROLLBAR_PROJECT = 'qscripts'
elif 'houdini' in sys.executable.lower():
	ROLLBAR_PROJECT = 'qudini'
elif 'qshot' in __file__:
	# Running the version of QDebug that ships with Qshot
	ROLLBAR_PROJECT = os.getenv('ROLLBAR_PROJECT', 'qshot')
else:
	ROLLBAR_PROJECT = os.getenv('ROLLBAR_PROJECT', 'qdebug')


def get_environment(project=ROLLBAR_PROJECT):
	"""Get the project version - for example MyProject 1.0""",
	if os.getenv('ROLLBAR_PROJECT'):
		return os.getenv('ROLLBAR_PROJECT_VERSION')
	project = project.lower()
	if project=='qscripts':
		from qscripts import __version__ as version
	elif project=='qshot':
		try:
			from qshot import __major_version__ as version
		except:
			from qshot import __version__ as version
	elif project=='qtray':
		from qtray import __version__ as version
	elif project=='studio':
		from studio import __version__ as version
	elif project=='qdebug':
		from qdebug import __version__ as version
	else:
		version = '0.1'
	if not version[-1].isdigit() and version[-2].isdigit():
		version = version[:-1] # strip 3.0.1a etc
	return version

def get_project():
	return os.getenv('ROLLBAR_PROJECT', ROLLBAR_PROJECT).lower()


ERROR_LEVEL = None
def set_error_levels(force=False, caller=''):
	# Work in progress...
	global ERROR_LEVEL, RAISE_CAUGHT_EXCEPTIONS, DIE_ON_RAISE_HELL
	if ERROR_LEVEL is None or force:
		if os.getenv('ERROR_LEVEL'):
			ERROR_LEVEL = int(os.getenv('ERROR_LEVEL'))
		elif os.getenv('DEV')=='1':
			ERROR_LEVEL = 1 # raise all caught exceptions
		elif os.getenv('DEV')=='2':
			ERROR_LEVEL = 2 # raise bloody EVERYTHING - including qshot.raise_hell() etc
		elif 'dev' in caller:
			ERROR_LEVEL = 1
		else:
			ERROR_LEVEL = 0 # swallow caught exceptions and keep on truckin'
	print('qdebug: Set error level to %i' % ERROR_LEVEL)
	if ERROR_LEVEL:
		RAISE_CAUGHT_EXCEPTIONS = True
	if ERROR_LEVEL==2:
		DIE_ON_RAISE_HELL = True