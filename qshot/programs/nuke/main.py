import os, sys
try:
	import nuke
except:
	import dummy_nuke as nuke

import database_config as qsconfig

from qshot.loggers import register_logger
LOGGER = register_logger('apps.nuke.qnuke.main')
_debug = LOGGER.debug


### ------------------------------------------------------------------------------
### temp hack for importing qshot
##try:
##	import qshot
##except:
##	import sys
##	sys.path.append(r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\qshot\qshot_self.CONTROLLER')
##	import qshot
### ------------------------------------------------------------------------------



def get_projectname():
	'''Returns project name. Uses environment variable if ``NUKE_PROJECTNAME``
	is set. Otherwise, extracts name from current Nuke file's path.'''
	if os.getenv('NUKE_PROJECTNAME'):
		return os.getenv('NUKE_PROJECTNAME')
	else:
		try:
			return nuke.root()['name'].value().split('/')[1]
		except:
			return ''


def get_seqname():
	'''Returns sequence name. Uses environment variable if ``NUKE_SEQNAME``
	is set. Otherwise, extracts name from current Nuke file's path.'''
	if os.getenv('NUKE_SEQNAME'):
		return os.getenv('NUKE_SEQNAME')
	else:
		try:
			pth = nuke.root()['name'].value()
			filename = os.path.basename(pth)
			return filename.split('_')[0]
		except:
			return ''


def get_shotname():
	'''Returns shot name. Uses environment variable if ``NUKE_SHOTNAME``
	is set. Otherwise, extracts name from current Nuke file's path.'''
	if os.getenv('NUKE_SHOTNAME'):
		return os.getenv('NUKE_SHOTNAME')
	else:
		try:
			pth = nuke.root()['name'].value()
			filename = os.path.basename(pth)
			chunks = filename.split('_')
			return '%s_%s' % (chunks[0], chunks[1])
		except:
			return ''


def create_output_dir(pth):
	pth = os.path.dirname(pth)
	if os.path.exists(pth):
		return pth
	os.makedirs(pth)
	return pth

def assert_nuke_version(quiet=False):
	return True
##	_debug('')
##	projectname = get_projectname()
##	nuke_version = qsconfig.nuke.get_version(projectname)
##	_debug('nuke version: %s, projectname: %s' % (nuke_version, projectname))
##
##	if 'nuke6' in nuke_version.lower() and 'nuke7' in sys.executable.lower():
##		if not quiet:
##			_debug('wrong version (6, not 7)')
##			nuke.message("This project is supposed to be done in Nuke 6, but you're using Nuke 7.")
##		return False
##
##	elif 'nuke7' in nuke_version.lower() and 'nuke6' in sys.executable.lower():
##		if not quiet:
##			_debug('wrong version (7, not 6)')
##			nuke.message("This project is supposed to be done in Nuke 7, but you're using Nuke 6.")
##		return False
##
##	_debug('correct version (%s)'%nuke_version.lower())
##	return True



# todo: fix pelle/solan hack
def get_nuke_version(render=True):
	return 'S:/pipeline/programfiles/applications/Nuke8.0v6/Nuke8.0.exe'
##	'''Get path to Nuke server install - automatically set to Nuke 6 or 7,
##     depending on which version of Nuke this is called from
##	 '''
##	_debug('')
##	projectname = get_projectname()
##	nuke_version = qsconfig.nuke.get_version(projectname)
##	_debug('nuke version: %s, projectname: %s' % (nuke_version, projectname))
##
##	if 'nuke6' in nuke_version.lower() and 'nuke7' in sys.executable.lower():
##		_debug('wrong version (6, not 7)')
##		ask = nuke.ask("The shot you\'re submitting is supposed to be rendered "
##				       "in Nuke 6, but you're using Nuke 7.\nDo you want to use Nuke 7?")
##		if ask:
##			return (qsconfig.nuke.exe_7, qsconfig.nuke.render_exe_7)[render]
##		else:
##			return (qsconfig.nuke.exe_6, qsconfig.nuke.render_exe_6)[render]
##
##	elif 'nuke7' in nuke_version.lower() and 'nuke6' in sys.executable.lower():
##		_debug('wrong version (7, not 6)')
##		ask = nuke.ask("The shot you\'re submitting is supposed to be rendered "
##				       "in Nuke 7, but you're using Nuke 6. Do you want to use Nuke 6?")
##		if ask:
##			return (qsconfig.nuke.exe_6, qsconfig.nuke.render_exe_6)[render]
##		else:
##			return (qsconfig.nuke.exe_7, qsconfig.nuke.render_exe_7)[render]
##
##	# return default version
##	return (qsconfig.nuke.exe, qsconfig.nuke.render_exe)[render]


##def pelle_load_shot():
##	import qshot.programs.nuke.gui.load_shot as gui
##	reload(gui)
##	gui.LoadShotGui()


def get_template(projectname='pelle2', seqname='', projectpaths=None):
	if projectname!='pelle2':
		raise ValueError('Only works with pelle2 for now')
	if not projectpaths:
		import qshot.projectpaths.projectpaths as prp
		projectpaths = prp.ProjectPaths(projectname, seqname)

	seqdir = self.projectpaths.get('seqdir', seqname=seqname)
	tpl_file = Path(seqdir+'/shots/templates/pelle2_%s_comp_template.nk' % seqname)
	return tpl_file

