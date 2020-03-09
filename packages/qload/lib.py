from __future__ import division, print_function as _print_function

import sys
import __main__
import logging
from qpath import Path
from qload import constants as c

if c.MAYA:
	import maya.cmds as mc

LOG = logging.getLogger('qload.STUFF')

def is_loaded_in_hostapp(projectfile):
	LOG.debug('is_loaded_in_hostapp: %s' % projectfile)
	if 'maya' in sys.executable.lower():
		currentScene = Path(mc.file(q=True, sceneName=True))
	elif __main__.__dict__.get('CURRENT_FILE'):
		# CURRENT_FILE is a hack used while debugging, to pretend that selected
		# file is loaded in Maya
		currentScene = __main__.CURRENT_FILE
	else:
		return False

	filepath_dev = Path(projectfile['dev_path'])
	filepath_pub = Path(projectfile['pub_path'])

	return filepath_dev.equal(currentScene) \
	       or filepath_pub.equal(currentScene)


def _get_references(to_dict=False):
	LOG.debug('')
	if 'maya' in sys.executable.lower():
		import pymel.core as pc
		references = pc.listReferences()
	else:
		class RefHack(Path):
			def isLoaded(self):
				return 'bartek_shapes' not in self
			@property
			def path(self):
				return self

		references = map(RefHack, [u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/shapes/dev/bartek_shapes.ma',
		                           u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/rig/dev/bartek_rig.ma',
		                           u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/look/dev/bartek_look.ma'])
	if to_dict:
		references = dict((x.path.lower(),x) for x in references)
	return references


def is_referenced_in_hostapp(projectfile):
	LOG.debug('is_referenced_in_hostapp: %s' % projectfile)
	references = _get_references()
	if isinstance(projectfile, basestring):
		filepath = Path(projectfile)
		return any([filepath.equal(unicode(ref).split('{')[0]) for ref in references])

	filepath_dev = Path(projectfile['dev_path'])
	filepath_pub = Path(projectfile['pub_path'])
	return any([
	    any([filepath_dev.equal(unicode(ref).split('{')[0]) for ref in references]),
	    any([filepath_pub.equal(unicode(ref).split('{')[0]) for ref in references])])


def reference_is_loaded(projectfile):
	LOG.debug('reference_is_loaded: %s' % projectfile)
	filepath_dev = Path(projectfile['dev_path']).lower()
	filepath_pub = Path(projectfile['pub_path']).lower()
	references =  _get_references(to_dict=True)

	# todo: if BOTH ma and mb are loaded, we might get the wrong result
	if filepath_dev in references:
		return references[filepath_dev].isLoaded()
	elif filepath_pub in references:
		return references[filepath_pub].isLoaded()
	else:
		print( 'WARNING: %s is not referenced' % filepath)
		return None

def clean_path(path, path_root):
	path_root = path_root.replace('\\','/')
	path = path.replace('\\','/')
	path = path.replace(path_root, '')
	if path.startswith('/'):
		return path[1:]
	return path