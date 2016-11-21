import sys
from qshot import Path

def is_loaded_in_hostapp(filepath):
	import __main__
	filepath = Path(filepath)
	if __main__.__dict__.get('CURRENT_FILE'):
		return filepath.equal(__main__.CURRENT_FILE)

	if 'maya' in sys.executable.lower():
		import pymel.all as p
		currentScene = p.sceneName()
	else:
		currentScene = ''# r"S:\pipeline\test_projects\qshot_test_project\asset\char\bartek\rig\dev\bartek_rig.ma"
	return filepath.equal(currentScene)



def _get_references(to_dict=False):
	if 'maya' in sys.executable.lower():
		import pymel.all as p
		references = p.listReferences()
	else:
		class RefHack(Path):
			def isLoaded(self):
				return 'bartek_shapes' not in self
			@property
			def path(self):
				return self

		#currentScene = r"S:\pipeline\test_projects\qshot_test_project\asset\char\bartek\rig\dev\bartek_rig.ma"
		references = map(RefHack, [u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/shapes/dev/bartek_shapes.ma',
		                           u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/rig/dev/bartek_rig.ma',
		                           u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/look/dev/bartek_look.ma'])
	if to_dict:
		references = dict((x.path.lower(),x) for x in references)
	return references


def is_referenced_in_hostapp(filepath):
	import __main__
	filepath = Path(filepath)
	#if __main__.__dict__.get('CURRENT_FILE'):
	#	return filepath.equal(__main__.CURRENT_FILE)
	references = _get_references()

##	if 'maya' in sys.executable.lower():
##		import pymel.all as p
##		references = p.listReferences()
##	else:
##		#currentScene = r"S:\pipeline\test_projects\qshot_test_project\asset\char\bartek\rig\dev\bartek_rig.ma"
##		references = [u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/shapes/dev/bartek_shapes.ma',
##		              u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/rig/dev/bartek_rig.ma',
##		              u'S:/pipeline/test_projects/qshot_test_project/asset/char/bartek/look/dev/bartek_look.ma']
	return any([filepath.equal(ref.path) for ref in references])

##	return filepath.equal(currentScene)

def reference_is_loaded(filepath):
	references =  _get_references(to_dict=True)
	if filepath.lower() not in references:
		print 'WARNING: %s is not referenced' % filepath
		return None
	return references[filepath.lower()].isLoaded()



def clean_path(path, path_root):
	path_root = path_root.replace('\\','/')
	path = path.replace('\\','/')
	path = path.replace(path_root, '')
	if path.startswith('/'):
		return path[1:]
	return path