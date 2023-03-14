from __future__ import division, print_function
from qshot.qsix import basestring, unicode, map2

import sys
import __main__

import qshot
from qshot import Path
from qshot import loggers
from qload_old import constants as c
from qshot.qsix import basestring
from qshot.qsix import unicode
from qshot.qsix import map2

if c.MAYA:
	import maya.cmds as mc
elif c.MAYAPY:
	import pymel.core as pc

LOG = loggers.getLogger(__name__)

def is_loaded_in_hostapp(projectfile, caller=''):
	"""Gui display helper - highlight entry if it's actually open in Maya"""
	if caller!='gui_display':
		LOG.nag('is_loaded_in_hostapp: %s' % projectfile['code'])
	if c.MAYA:
		currentScene = Path(mc.file(q=True, sceneName=True))
	elif c.MAYAPY:
		currentScene = Path(pc.sceneName())

	elif __main__.__dict__.get('CURRENT_FILE'):
		# CURRENT_FILE is a hack used while debugging, to pretend that selected
		# file is loaded in Maya
		currentScene = __main__.CURRENT_FILE
	else:
		return False

	filepath_dev = Path(projectfile['dev_path'])
	filepath_pub = Path(projectfile['pub_path'])

	return filepath_dev._path_equal(currentScene) \
	       or filepath_pub._path_equal(currentScene)


def _get_references(to_dict=False, caller=''):
	"""Same as p.listReferences()"""
	if caller!='gui_display':
		LOG.nag('')
	if c.MAYA:
		import pymel.core as pc
		references = pc.listReferences()
	else:
		class RefHack(Path):
			def isLoaded(self):
				return 'bartek_shapes' not in self
			@property
			def path(self):
				return self

		references = map2(RefHack, [u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/shapes/dev/bartek_shapes.ma',
		                           u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/rig/dev/bartek_rig.ma',
		                           u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/look/dev/bartek_look.ma'])
	if to_dict:
		references = dict((x.path.lower(),x) for x in references)
	return references


def is_referenced_in_hostapp(projectfile, caller=''):
	"""Gui display helper - highlight entry if it's actually references into currently open Maya scene"""
	if caller!='gui_display':
		LOG.nag('is_referenced_in_hostapp: %s' % projectfile['code'])
	references = _get_references(caller=caller)
	if isinstance(projectfile, basestring):
		filepath = Path(projectfile)
		return any([filepath.equal(unicode(ref).split('{')[0]) for ref in references])

	filepath_dev = Path(projectfile['dev_path'])
	filepath_pub = Path(projectfile['pub_path'])
	return any([
	    any([filepath_dev._path_equal(unicode(ref).split('{')[0])
			 for ref in references]),
	    any([filepath_pub._path_equal(unicode(ref).split('{')[0])
			 for ref in references])])


def reference_is_loaded(projectfile, caller=''):
	if caller!='gui_display':
		LOG.debug('reference_is_loaded: %s' % projectfile)
	filepath_dev = Path(projectfile['dev_path']).lower()
	filepath_pub = Path(projectfile['pub_path']).lower()
	references =  _get_references(to_dict=True, caller='gui_display')

	# todo: if BOTH ma and mb are loaded, we might get the wrong result
	if filepath_dev in references:
		return references[filepath_dev].isLoaded()
	elif filepath_pub in references:
		return references[filepath_pub].isLoaded()
	else:
		print('WARNING: %s is not referenced' % filepath)
		return None

def clean_path(path, path_root):
	path_root = path_root.replace('\\','/')
	path = path.replace('\\','/')
	path = path.replace(path_root, '')
	if path.startswith('/'):
		return path[1:]
	return path
