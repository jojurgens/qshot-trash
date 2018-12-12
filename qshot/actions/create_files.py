from __future__ import print_function
import qshot
from qshot import Path
from qshot.context import Context
import qshot.projectpaths.assetpath2 as asp2

__all__ = ['create_mayafile']

def action(func):
	print('Discovered action', func)
	def wrapper(*args, **kw):
		res = func(*args, **kw)
		return res
	return wrapper

def _resolve_arguments(ctx_ent, step):
	if step and ('/' in step or '\\' in step):
		raise qshot.ArgumentError('step')
	if isinstance(ctx_ent, Context):
		context = ctx_ent
		entity  = context.entity
		project = context.project
	else:
		context = None
		entity = ctx_ent
		if 'project' in entity:
			project = entity['project']
		else:
			# You piece of shit, Jurgens. Why don't Task page entities have project?
			from qshot.api import ProjectCache
			project = ProjectCache.get(entity['project_id'])
			entity['project'] = project
	step = step or context.step
	return entity, project, step

@action
def create_mayafile(ctx_ent, step='', filepath='',
                    template='', ignore_file_exists_error=True,
                    widget=None):
	"""
	Creates a default Maya scene file for an asset.

	If a template file exists in "", that file will be used.
	If not, it will use the default Maya template file
	(qshot/projectpaths/resources/asset_startfile.ma|mb).

	Note: A similar, deprecated method exists in qshot.projectpaths.assetpath.MayaScene."""
	##_LOG.info("integrator.create_maya_scene('%s', %s)" % (filepath, context))
	if filepath and ('/' not in filepath and '\\' not in filepath):
		raise qshot.ArgumentError('filepath')

	entity, project, step = _resolve_arguments(ctx_ent, step)

	if entity['entity_type']=='Asset':
		if filepath:
			filepath = Path(filepath)
			if step:
				# Even if user passed specific filepath, as long as step is defined
				# we'll create the default step folders as well. (This is mostly
				# because QLoad passes filepath even though this function can figure it
				# out just fine)
				# Fixme: Check if given filepath actually is inside default folders?
				asset_root = asp2.assetpath_from_entity(entity, db=False)
				default_dirs = asp2.ap2_default_folders(asset_root, step, entity['code'])
			else:
				default_dirs = [filepath.parent]
		else:
			default_dirs = asp2.ap2_default_folders(asset_root, step, entity['code'])
			default_files = asp2.ap2_default_files(asset_root, step, entity['code'])
			if len(default_files) > 1:
				print('More than one default file: %s' % default_files)
			filepath = default_files[0]
	else:
		raise NotImplemented('create_maya_scene for other types than Asset not implemented')

	# Run folder creation no matter what, so that any additional folders
	# are created even if the file itself exists
	for d in default_dirs:
		d.mkdir()

	if filepath.exists():
		if ignore_file_exists_error:
			return False
		else:
			raise OSError('A file named %s already exists' % self.filepath)

	if not template:
		tpl = MayaFileTemplates(project)
		template = tpl.asset(step)

	if filepath.ext == '.ma':
		text = inject_metadata(template, step, entity, write=False)
		filepath.write(text)
	else:
		raise NotImplemented('Can only create ma files')
	return filepath


class MayaFileTemplates(object):
	def __init__(self, project):
		self.project = project

	def asset(self, step=''):
		pth = ('%s/.config/default_files/asset_startfile'
		       % self.project['path_root'])

		step_file = Path('%s-%s.ma' % (pth, step))
		if step_file.exists():
			# Use step-specific startfile
			return step_file
		else:
			pth = Path(pth + '.ma')

		if pth.exists():
			# Use project-specific startfile
			return pth
		else:
			# Use default
			pth = Path(qshot.ROOT, 'projectpaths/resources/asset_startfile.ma')
		return pth


def inject_metadata(mayafile, step, entity, write=True):
	# Read file and split content at first 'createNode statement, so we can
	# insert some metadata
	with open(mayafile, 'r') as f:
		header, content = f.read().split('\ncreateNode',1)

	# Add fileInfo
	if entity:
		data = entity if isinstance(entity, dict) else entity.__dict__
		header += (
		    '\n// qshot metadata'
		    '\nfileInfo "metadata_version" "1";'
		    '\nfileInfo "executed_first_load" "0";'
		    '\nfileInfo "created_with" "qshot {qshot_version}";'
		    '\nfileInfo "step" "{step}";'
		    '\nfileInfo "projectname" "{project[code]}";'
		    '\nfileInfo "project_id" "{project[id]}";'
		    '\nfileInfo "entity_type" "{entity_type}";'
		    '\nfileInfo "entity_code" "{code}";'
		    '\nfileInfo "entity_id" "{id}";'
		    '\n\n// end of qshot metadata\n'
		    ).format(qshot_version = qshot.__version__,
		             step = step, **data)
	else:
		header += (
		    '\n// qshot metadata'
		    '\nfileInfo "qshot_version" "{qshot_version}";'
		    '\nfileInfo "entity_type" "Asset";'
		    '\nfileInfo "step" "{step}";\n'
		    '\n// end of qshot metadata\n'
		    ).format(qshot_version = qshot.__version__,
		             step = step)

	content = ('%s\n createNode %s' % (header, content))

	if write:
		Path(filepath).write(content)
	return content


##if __name__=='__main__':
##	import time
##	ASSETDATA = {
##	    'code': u'thing-%i' % time.time(),
##	    'id': 123,
##	    'entity_type': 'Asset',
##	    'path_meta': {'ref_exists': None, 'root_exists': False},
##	    'path_ref': u'thing2.mb',
##	    'path_root': u'S:/pipeline/test_projects/qshot_test_project/asset/animal/thing2',
##	    'project': {'code': u'qshot_test_project',
##	                'id': 943,
##	                'name': u"The Girl who Ate Hitler's Brain",
##	                'path_root': u'S:/pipeline/test_projects/qshot_test_project',
##	                'technique': u'3d',},
##	    'projectname': u'qshot_test_project',
##	    'type': u'Prop'
##	}
##
##	create_mayafile(ASSETDATA, step='model')