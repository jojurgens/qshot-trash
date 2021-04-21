import os

ROLLBAR = True
ROLLBAR_TOKENS = {
    'qshot': 'f976dc84a1d047af9051fe37d5dbaf1f',
    'studio': '86a3776776ee401f97a1991a08f70d00',
    'qscripts': 'ac72ab5a436641f5bca72d850699fdfb',
	'qdebug': '931f5c38905d40ccb58ed5c1196492bb',
	'mayatest': '2ca4576fe031454188ed898a0b34641c',
	'test': '45193e65873447efb55c26fe7bd3ce8f'
}
RAISE_CAUGHT_EXCEPTIONS = True
REPORT_CAUGHT_EXCEPTIONS = False
PRINT_CAUGHT_EXCEPTIONS = True

DIE_ON_RAISE_HELL = True
REPORT_RAISED_HELL = False

ROLLBAR_PROJECT = os.getenv('ROLLBAR_PROJECT', 'qdebug')

def get_environment(project=ROLLBAR_PROJECT):
	if os.getenv('ROLLBAR_PROJECT_VERSION'):
		return os.getenv('ROLLBAR_PROJECT_VERSION')
	project = project.lower()
	if project=='qscripts':
		from qscripts import __version__ as version
	elif project=='qshot':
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