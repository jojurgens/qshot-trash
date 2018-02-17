import os, sys
import warnings

import qshot
try:
	from yaml import safe_dump, safe_load
except ImportError:
	sys.path.append(qshot.ROOT_EXTERNAL)
	try:
		from yaml import safe_dump, safe_load
	except ImportError:
		safe_dump = None
	sys.path.pop(-1)


from qshot import Path
from qshot.lib.helpers import assert_raises
from qshot.projectpaths.resolve_path2 import *
from qshot.projectpaths.resolve_path2 import _normpath, _handle_error

ENTITY_TYPES = ['Asset',
                #'Assetfile',
                #'Audiofile',
                #'Media',
                #'Movie',
                'Project',
                #'Scene',
                'Sequence',
                'Shot',
                'Take',
                #'Task',
                'Version']

def _walk_up(entity_type, path):
	path = Path(path)
	if not path.exists():
		raise OSError('Path does not exist: %s' % path)
	if path.isfile():
		path = path.parent
	tokens = path.splitall()
	configfile = ''
	while len(tokens) > 1:
		currentdir = Path(*tokens)
		if (currentdir / '.config').exists():
			configfile = Path(currentdir, '.config/%s.yaml' % entity_type)
			if configfile.exists():
				return configfile
		tokens.pop(-1)


def project(path):
	path = Path(_normpath(path))
	PROJECTDIR = _normpath(os.getenv('PROJECTDIR',''))
	if PROJECTDIR:
		if not path.startswith(PROJECTDIR):
			raise ResolveError('Given path does not match current PROJECTDIR environment varaible')
		configfile = Path(PROJECTDIR, '.config/project.yaml')
		if not configfile.exists():
			raise ResolveError('Could not find %s' % configfile)
	else:
		configfile = _walk_up('Project', path)

	if not configfile or not configfile.exists():
		raise OSError('Could not find a project.yaml file')

	with open(configfile, 'r') as f:
		configdata = safe_load(f)

	return configdata


def asset(path):
	configfile = _walk_up('Asset', path)
	with open(configfile, 'r') as f:
		configdata = safe_load(f)
	return configdata



if __name__=='__main__':
	assert_raises(OSError, project, r'N:\kutoppen\adfasdjfhlasjhdjflasdljasdhjf.ma',
	              error_message='Path does not exist*')

	os.environ['PROJECTDIR'] = 'n:/kutoppen'
	prj = project(r'N:\kutoppen\asset\prop\broom_plastic\shapes\dev\broom_plastic_shapes.ma')
	assert prj['id'] == 999

	os.environ['PROJECTDIR'] = 'n:/elias'
	assert_raises(ResolveError, project, r'N:\kutoppen\asset\prop\broom_plastic\shapes\dev\broom_plastic_shapes.ma',
	              error_message='Given path does not match current PROJECTDIR environment varaible')

	os.environ['PROJECTDIR'] = ''
	assert_raises(OSError, project, r"R:\feature\knutsen_animatic\asset\char\amanda\amanda_bitten.mb",
	              error_message='Could not find a project.yaml file')

	knutsen = project(r"R:\feature\knutsen\asset\char\amanda\model\amanda_model.mb")
	assert knutsen['id'] == 408

	ass = asset(r"N:\kutoppen\asset\char\klara\model\dev\klara_model.ma")
	ass
