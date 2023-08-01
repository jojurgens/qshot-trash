import qshot
from qshot.config.debug2 import PROJECTPATHS_REFACTOR
SHOTDIRS = True

if PROJECTPATHS_REFACTOR.pp_version==2:
	import os
	from .new.projectpaths_new import ProjectPaths
	os.environ['MY_HAPPY_HACK'] = '1'
else:
	from .old.projectpaths_old import ProjectPaths

from . import projectpaths_template_keys
from .fix_paths import join_projectdir
from . import version_path


def get_stupid_outputdir_hack_2022(entity, step, layer='main'):
	if entity['entity_type']=='Task':
		seqname = entity['code'].split('_')[0]
		shotname = '_'.join(entity['code'].split('_')[:2])
	elif entity['entity_type']=='Sequence':
		pth = ('{projectdir}/output/{step}/{seqname}'
			   .format(projectdir=entity['project']['path_root'],
					   seqname=entity['code'],
					   **locals()))
		return pth
	else:
		seqname = entity['seqname']
		shotname = entity['code']
	pth = ('{projectdir}/output/{step}/{seqname}/shots/{shotname}'
		   .format(projectdir=entity['project']['path_root'], **locals()))
	return pth


def is_local(f):
	return f[:2].lower() in ('c:', 'd:', 'e:', 'f:', 'h:', 'i:', 'j:', 'k:', 'x:')