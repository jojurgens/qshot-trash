"""
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\actions\create_files.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\actions\create_files_gui.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\actions\launch_files.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\actions\nuke_filecommands.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\actions\open_dir.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\actions\open_dir_2021.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\editorial\import_edit\paths.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\editorial\export_audio.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\entities\asset\asset_actions.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\packages\qload\integrator.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\packages\qload\actions.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\qshot\api\publish.py
"""

from __future__ import print_function
import qshot
from qshot import Path
from qshot.context import Context
import qshot.projectpaths.assetpath2 as asp2
##import qtemplates

__all__ = ['create_mayafile']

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

def create_mayafile(ctx_ent, step='', filepath='',
                    template='', ignore_file_exists_error=True,
                    widget=None):
	"""
	Creates a default Maya scene file for an asset.

	If a template file exists in "", that file will be used.
	If not, it will use the default Maya template file
	(qshot/projectpaths/resources/asset_startfile.ma|mb).

	Note: A similar, deprecated method exists in qshot.projectpaths.assetpath_old.MayaScene."""
	# FixMe: This calls
	##_LOG.info("integrator.create_maya_scene('%s', %s)" % (filepath, context))
	if filepath and ('/' not in filepath and '\\' not in filepath):
		raise qshot.ArgumentError('filepath')
	filepath = Path(filepath)

	entity, project, step = _resolve_arguments(ctx_ent, step)

	if entity['entity_type']=='Asset':
		default_files, default_dirs = _get_maya_assetfile_paths(entity, filepath, step)
		if not filepath:
			filepath = default_files[0]
	else:
		if not filepath:
			filepath = _get_maya_seqfile_paths(entity, step)
		default_dirs = []

	# Run folder creation no matter what, so that any additional folders
	# are created even if the file itself exists
	for d in default_dirs:
		d.mkdir()

	_create_mayafile_from_template(project, entity, step, filepath,
								   template='', ignore_file_exists_error=False,
								   show_file=False)
	return filepath

def _create_mayafile_from_template(project, entity, step, filepath, template='',
								   ignore_file_exists_error=True, show_file=False):
	if filepath.exists():
		if ignore_file_exists_error:
			return False
		else:
			raise OSError('A file named %s already exists' % filepath)

	if not template:
		tpl = MayaFileTemplates(project)
		if entity['entity_type']=='Asset':
			template = tpl.asset(step)
		else:
			template = tpl.sequence(step)

	if filepath.ext == '.ma':
		text = inject_metadata(template, step, entity, write=False)
		filepath.write(text)
	else:
		raise NotImplemented('Can only create ma files')

	if show_file:
		filepath.selectfile()

def _get_maya_assetfile_paths(entity, filepath, step):
	if filepath:
		filepath = Path(filepath)
		if step:
			# Even if user passed specific filepath, as long as step is defined
			# we'll create the default step folders as well. (This is mostly
			# because QLoad passes filepath even though this function can figure it
			# out just fine)
			# Fixme: Check if given filepath actually is inside default folders?
			##asset_root_qtpl = qtemplates.assetpath_from_entity('assetdir', entity)
			asset_root = asp2.assetpath_from_entity(entity, db=False)
			default_dirs = asp2.ap2_default_folders(asset_root, step, entity['code'])
		else:
			default_dirs = [filepath.parent]
		default_files = [filepath]
	else:
		asset_root = asp2.assetpath_from_entity(entity, db=False)
		default_dirs = asp2.ap2_default_folders(asset_root, step, entity['code'])
		default_files = asp2.ap2_default_files(asset_root, step, entity['code'])
		if len(default_files) > 1:
			qshot.RAISE_HELL('More than one default file: %s' % default_files)
		#filepath = default_files
	return default_files, default_dirs

def _get_maya_seqfile_paths(entity, step):
	# Create previz, layout, anim or light scene
	# Not sure how light scenes are actually created at this point.
	#  By Qcache or something?
	# Note that we use the 'anim' file for both block and anim, as the
	# animators usually transition gradually from block to anim
	# while working in the same file
	from qshot import api

	if entity['entity_type']=='Task':
		if entity['shot_id']:
			linked_entity = api._gui_find_one('Shot', id=entity['shot_id'])
			seqname = linked_entity['seqname']
		else:
			linked_entity = api._gui_find_one('Shot', id=entity['sequence_id'])
			seqname = linked_entity['code']
	elif entity['entity_type']=='Sequence':
		seqname = entity['code']
	else:
		seqname = entity['seqname']

	#try:
	#	animfile = qtemplates._get_tplvalue('anim_file',
	#										project=entity['project'],
	#										sequence=entity['seqname'])
	#except:
	# just use a hard coded hack here - qtemplates isn't quite ready
	if step=='block':
		step = 'anim'
	animfile = Path('{projectdir}/footage/{seq}/{parentdir}/{seq}_{step}.ma'
					.format(projectdir = entity['project']['path_root'],
							seq = (entity['code'] if entity['entity_type']=='Sequence'
								   else seqname),
							parentdir = 'light' if step=='light' else 'anim',
							step = step))
	return [animfile], [animfile.parent]

	# Create previz, layout, anim or light scene
	# Not sure how light scenes are actually created at this point.
	#  By Qcache or something?
	# Note that we use the 'anim' file for both block and anim, as the
	# animators usually transition gradually from block to anim
	# while working in the same file

	if entity['entity_type']=='Task':
		if entity['shot_id']:
			linked_entity = api._gui_find_one('Shot', id=entity['shot_id'])
			seqname = linked_entity['seqname']
		else:
			linked_entity = api._gui_find_one('Shot', id=entity['sequence_id'])
			seqname = linked_entity['code']
	elif entity['entity_type']=='Sequence':
		seqname = entity['code']
	else:
		seqname = entity['seqname']

	#try:
	#	animfile = qtemplates._get_tplvalue('anim_file',
	#										project=entity['project'],
	#										sequence=entity['seqname'])
	#except:
	# just use a hard coded hack here - qtemplates isn't quite ready
	if step=='block':
		step = 'anim'
	animfile = Path('{projectdir}/footage/{seq}/{parentdir}/{seq}_{step}.ma'
					.format(projectdir = entity['project']['path_root'],
							seq = entity['seqname'],
							parentdir = 'light' if step=='light' else 'anim',
							step = step))
	return [animfile], [animfile.parent]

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
			pth = Path("S:/pipeline/qscripts/studio/studio-master/resources/maya/asset_startfile.ma")
		return pth

	def sequence(self, step=''):
		pth = Path('%s/.config/default_files/anim_startfile.ma'
				   % self.project['path_root'])

		if pth.exists():
			# Use project-specific startfile
			return pth
		else:
			# Use default
			pth = Path("S:/pipeline/qscripts/studio/studio-master/resources/maya/sequence_startfile.ma")
		return pth

	def _inject_sequence_data(self):

		# fps
		# currentUnit -l centimeter -a degree -t 16fps;

		# render framerange
		"""
		select -ne :defaultRenderGlobals;
		setAttr ".fs" 666;
		setAttr ".ef" 667;
		"""

		# playbackRange
		"""
		createNode script -n "sceneConfigurationScriptNode";
			rename -uid "8C93E67B-45C4-434A-70A3-60820FFE3CD4";
			setAttr ".b" -type "string" "playbackOptions -min 1459 -max 2525 -ast 394 -aet 21331 ";
			setAttr ".st" 6;
		"""

		# resolution
		"""
		select -ne :defaultResolution;
			setAttr -av -k on ".cch";
			setAttr -k on ".ihi";
			setAttr -av -k on ".nds";
			setAttr -k on ".bnm";
			setAttr -av -k on ".w" 100;
			setAttr -av -k on ".h" 100;"""
		pass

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