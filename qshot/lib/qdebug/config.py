import os, sys

try:
	import studio.config2
	ROLLBAR             = studio.config2.rollbar_enabled
	ROLLBAR_MAX_REPORTS = studio.config2.rollbar_max_reports
	ROLLBAR_TOKENS      = studio.config2.rollbar_tokens
except:
	ROLLBAR = True
	ROLLBAR_MAX_REPORTS = 10
	ROLLBAR_TOKENS = {
		'qshot':    'f976dc84a1d047af9051fe37d5dbaf1f',
		'studio':   '86a3776776ee401f97a1991a08f70d00',
		'qscripts': 'ac72ab5a436641f5bca72d850699fdfb',
		'qdebug':   '931f5c38905d40ccb58ed5c1196492bb',
		'mayatest': '2ca4576fe031454188ed898a0b34641c',
		'test':     '45193e65873447efb55c26fe7bd3ce8f',
		'deadline': 'b3edf02f067f44d09fdeeae20040d9b5',
		'qclock':   '2022ac7ea2f34071a723a18bd1839c62',
		'qpublish': 'deada200aafc4c5aac146427ff33a2ce',
		'qudini':   'e8c12bcd5e7a40ffae69d4a60c324687',
		'qapi':     'a07d6cc92abc4c2ba98a23c72aae43d5',
		'qsync':    'd6200a5f293e434ba65151eb0329d4c9'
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