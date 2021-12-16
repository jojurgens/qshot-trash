from __future__ import division, print_function as _print_function

import os
import fnmatch
import qshot
import qshot.context
from qpath import Path

from qload.constants import HOOKS
from qload import constants as c
from qload import lib

if c.MAYA:
	import maya.cmds as mc
elif qshot.EXECUTABLE == 'nuke':
	import nuke

from qshot import loggers
_LOG = loggers.getLogger(__name__)
# C:\tank\polly\tank\install\apps\app_store\tk-multi-workfiles2\v0.7.21\hooks\scene_operation_tk-maya.py

class IntegratorError(Exception):
	pass
class IntegratorFileMissingError(Exception):
	pass
class IntegratorFolderMissingError(Exception):
	pass

_ERROR_MESSAGES = {
    'file_and_folder_missing': "Neither the file '%s' or its parent folder exist",
    'file_missing': "The file '%s' does not exist",
    'cannot_create_existing_file': "Cannot create '%s'. File already exists"
}

class SceneOperation(object):
	"""
	Integrator called to perform an operation with the
	current scene (equivalent to hooks in Tank)
	"""
	_log = loggers.getLogger(__name__+'.SceneOperation')

	def execute(self, operation, filepath, context=None, parent_action=None,
	            file_version=None, read_only=False, **kwargs):
		# !tank
		"""
		Main hook entry point

		:param operation:       String
		                        Scene operation to perform

		:param filepath:       String
		                        File path to use if the operation
		                        requires it (e.g. open)

		:param context:         Context
		                        The context the file operation is being
		                        performed in.

		:param parent_action:   This is the action that this scene operation is
		                        being executed for.  This can be one of:
		                        - integrator_open_file
		                        - new_file
		                        - save_file_as
		                        - version_up

		:param file_version:    The version/revision of the file to be opened.  If this is 'None'
		                        then the latest version should be opened.

		:param read_only:       Specifies if the file should be opened read-only or not

		:returns:               Depends on operation:
		                        'current_path' - Return the current scene
		                                         file path as a String
		                        'reset'        - True if scene was reset to an empty
		                                         state, otherwise False
		                        all others     - None
		"""
		# /tank
		self._log.info("execute('{operation}', '{filepath}', {context})".format(**locals()))
		if not self.is_valid_operation(operation):
			raise IntegratorError('Invalid operation: ' % operation)
		filepath = Path(filepath).fslash
		if operation in (HOOKS.reference_file,
		                 HOOKS.reference_default,
		                 HOOKS.reference_workfile,
		                 HOOKS.reference_pubfile):
			return self.integrator_reference_file(filepath, context, operation)

		elif hasattr(self, operation):
			func = getattr(self, operation)
			return func(filepath, context)

		else:
			raise NotImplementedError(operation)

	def current_path(self, filepath, context):
		if c.MAYA:
			return _sceneName()
		if c.NUKE:
			return nuke.root().name()
		if c.RV:
			# not sure - maybe return current session file?
			pass
		if c.PYTHON:
			return ''
		raise NotImplementedError('current_path')

	def is_valid_operation(self, operation):
		##if operation==HOOKS.open_file:
		##	if c.MAYA_VERSION > 2018:
		##		raise IntegratorError("This operation is disabled in Maya 2019."
		##		                      " You can right click the file and select 'Copy File Path'"
		##		                      " instead, then paste that in the Maya Open box")
		return True

	# the names for the following methods are pretty clunky (integrator_create_file etc)
	# it's just to make it easier to search for them. They will be changed eventually

	def integrator_open_file(self, filepath, context):
		if not filepath.exists():
			raise IntegratorFileMissingError(_ERROR_MESSAGES['file_missing'] % filepath)

		if c.PYTHON or c.MOCK_MAYA:
			self._log.debug("# python: Path('%s').selectfile()" % filepath)
			return filepath.selectfile()

		if c.MAYA:
			self._log.debug("# maya: qshot.programs.maya.scene.openFile('%s')" % filepath)
			import qshot.programs.maya.scene as scene
			return scene.openFile(filepath)

		if c.NUKE:
			self._log.debug("# nuke: nuke.scriptOpen('%s')" % filepath)
			return nuke.scriptOpen(filepath)
		raise NotImplementedError('open_file')

	def ma_mb_hack(self, filepath, errors='strict'):
		if filepath.ext2=='ma':
			splat = filepath.splitpath()
			filepath2 = filepath.parent.parent / filepath.stem+'.mb'
			if filepath2.exists():
				return filepath2
			elif errors=='strict':
				raise IntegratorFileMissingError(_ERROR_MESSAGES['file_missing'] % filepath2)
			elif errors=='warn':
				msg = _ERROR_MESSAGES['file_missing'] % filepath2
				print(msg); _LOG.warn(msg)
		return filepath

	def integrator_import_file(self, filepath, context, options=None):
		self._log.debug(HOOKS.import_file)
		print("pymel.core.importFile('%s', namespace='%s', ignoreVersion=True)"
		       % (filepath, filepath.stem))
		if not options:
			filepath = self.ma_mb_hack(filepath)
		if c.MAYA:
			import pymel.core as pc
			pc.importFile(str(filepath),
			              namespace=filepath.stem,
			              ignoreVersion=True)
			return True
		raise NotImplementedError('import_file')

	def _get_reference(self, filepath):
		references = lib._get_references(to_dict=True)
		if filepath.lower() not in references:
			# filthy hack ma/mb
			filepath2 = filepath.lower().replace('/dev/','/').replace('.ma','.mb')
			if filepath2 in references:
				return references[filepath2.lower()]
			raise IntegratorError('%s is not referenced into current scene')
		return references[filepath.lower()]

	def integrator_remove_reference(self, filepath, context):
		reference = self._get_reference(filepath)
		self._log.info('integrator_remove_reference: %s' % reference)
		reference.remove()
		return True

	def integrator_unload_reference(self, filepath, context):
		reference = self._get_reference(filepath)
		self._log.info('integrator_unload_reference: %s' % reference)
		reference.unload()
		return True

	def integrator_load_reference(self, filepath, context):
		reference = self._get_reference(filepath)
		self._log.info('integrator_load_reference: %s' % reference)
		reference.load()
		return True

	def integrator_reference_file(self, filepath, context, operation=HOOKS.reference_default):
		# C:\Program Files\Autodesk\Maya2018\Python\Lib\site-packages\pymel\core\system.py
		##if operation==HOOKS.reference_pubfile and '/dev/' in filepath:
		##	# goddamnit - the filepath that is set on Context is the default dev ma file
		##	operation = 'FUCKING_CONTEXT_PATH_HACK'
		if operation==HOOKS.reference_default or (operation==HOOKS.reference_pubfile
												  and '/dev/' in filepath):
			# Reference the rig mb file, for the active asset, regardless of which
			# file happens to be selected in the gui. This is a cheap hack - we
			# simply figure out what the default file would be and reference that.
			# TODO: When referencing multiple files, this method will called be for
			# each reference, and we just change what ``context`` is set to.
			files = context._context_default_files('public', context.step)
			assert len(files)==1
			assert isinstance(files[0], basestring)
			filepath = files[0]
			##try:
			##	filepath = files[0]['pub']['path']
			##	filepath # breakpoint
			##except:
			##	# where the hell does this bug come from, suddenly get_default_paths
			##	# returns just the pathsl, and not... whatever it used to return
			##	filepath = files[0]
			operation = HOOKS.reference_pubfile
		##elif filepath in (None, '', '.'):
		##	# What the Hell - it's suppsoed to be set on context, but sometimes it isnt
		##	# Something to do with selecting first cell after load
		##	files = context._context_default_files('work', context.step)
		##	assert len(files)==1
		##	assert isinstance(files[0], basestring)
		##	filepath = files[0]

		filepath = Path(filepath)
		if not filepath.exists():
			raise IntegratorFileMissingError(_ERROR_MESSAGES['file_missing'] % filepath)

		namespace = Path(filepath.stem)
		if operation==HOOKS.reference_pubfile\
		   and filepath.ext2=='ma':
			filepath = self.ma_mb_hack(filepath)

		if operation==HOOKS.reference_pubfile and '_rig' in filepath:
			namespace = context.entity['code']
			
		# Make sure namespace is unique. 
		namespace = getAvailableNamespace(Path(namespace))

		print("pymel.core.createReference('%s', namespace='%s', ignoreVersion=True)"
		       % (filepath, namespace))

		if c.MAYA or c.MOCK_MAYA:
			if not c.MAYA:
				Path(filepath).selectfile()
			else:
				import pymel.core as pc
				pc.createReference(str(filepath),
					               ignoreVersion = True,
					               namespace=namespace)

		if c.MAYA or c.MOCK_MAYA:
			"""
			if 0:
				# Not creating Activities yet - need some magic (probably on context)
				# to figure out the current seq, scene and shot
				scene = Path(_sceneName())
				scene = qshot.api.findNOTINUSE('Scene', project_id=context.project.id,
											   code=scene.stem.replace('_anim',''))
				if scene:
					scene = scene[0]
				else:
					return True

				from qshot.sql.model import Activity
				data = {
				    'entity':    {'code': context.entity['code'],
				                  'id': context.entity['id'],
				                  'type': context.entity['entity_type']},
				    'task':      None,
				    'reference_file':  str(filepath),
				    'reference_file_date': filepath.modified().datetime,
				    'operation': operation,
				    'scene':     scene,
				    'scene_date':scene.modified().datetime,
				    'qshot_version': qshot.__version__
				}
				if context.task:
					data['task'] = {'code': context.task['code'],
					                'step': context.task['step'],
					                'id': context.task['id']}

				ARGS = dict(code=('Referenced %s into %s'
				           % (filepath.name,scene.name)),
				            name  = 'Referenced asset %s' % scene.name,
				            text = ("Referenced %s into %s" % (filepath, scene)),
				            group = 'maya_create_reference',
				            project_id    = context.project.id,
				            projectname   = context.project.code,
				            entity_type   = 'Scene',
				            entity_code   = scene['code'],
				            entity_id     = scene['id'],
				            sequence_id   = None,
				            sequence_code = None,
				            #user_name     = qshot.LoggedInUser.name,
				            created_by_id  = qshot.LoggedInUser.id, # BUGFIX ALERT!
				            data = data)
				ac = Activity(**ARGS)
				if c.MAYA:
					ac.add_to_session(commit=True)
				"""
			return True
		return False


	def integrator_save_file(self, filepath, context):
		if c.NUKE:
			self._log.debug("# nuke: nuke.scriptSave()")
			return nuke.scriptSave()
		raise NotImplementedError('save')


	def integrator_save_as(self, targetpath, context):
		"""Save currently open file as target file"""
		if c.MAYA:
			import pymel.core as pc
			Path(targetpath).parent.mkdir()
			pc.renameFile(unicode(targetpath))
			self._log.debug("pc.renameFile('%s')" % targetpath)
			pc.saveFile()
			self._log.debug("# pc.saveFile()")
			return True
		elif c.MOCK_MAYA:
			# This has no effect in standalone Python.... though could probably
			# implement that we COPY the source file instead of doing Save As
			import __main__
			Path(__main__.CURRENT_FILE).copy(targetpath)
			return True
		raise NotImplementedError('save')


	def integrator_create_file(self, filepath, context):
		# copy default ma or nk file, depending on extension
		if filepath.ext in ('.ma','.mb'):
			if c.NUKE or c.RV:
				raise IntegratorError('`integrator_create_file` only works with Maya')

			self._log.debug("# python/maya: create_maya_scene(filepath, context)")

			# I can't remember where the filepath value originates from, but
			# create_asset_step_files ALSO figures out the filepath for us. Which
			# is better. I dont know. Just hacking this now, will clean up once we
			# move QLoad to 3.0
			from qshot.actions.create_files_gui import create_asset_step_files
			result = create_asset_step_files(widget=None,
			                                 assetdata = context.entity,
			                                 step = context.step,
			                                 task = context.task,
			                                 create_rootdir = True,
			                                 debug = {'expected_filepath': filepath})
			return result not in (None, False)

		raise NotImplementedError('create')


# Removed in Maya branch?
def create_maya_scene(filepath, context, ignore_file_exists_error=True):
	"""Creates a default Maya scene file for an asset.

	If a template file exists in "", that file will be used.
	If not, it will use the default Maya template file
	(qshot/projectpaths/resources/asset_startfile.ma|mb).

	Note: A similar, deprecated method exists in qshot.projectpaths.assetpath_old.MayaScene."""
	_LOG.info("integrator.create_maya_scene('%s', %s)" % (filepath, context))

	# Run folder creation no matter what, so that folders are created even if
	# the file exists
	import qshot.projectpaths.assetpath2 as asp
	asset_root = asp.assetpath_from_entity(context.entity)
	default_dirs = asp.ap2_default_folders(asset_root, context.step,
	                                       context.entity.code)
	for d in default_dirs:
		d.mkdir()

	if filepath.exists():
		if ignore_file_exists_error:
			return False
		else:
			raise IntegratorError(_ERROR_MESSAGES['cannot_create_existing_file'] % filepath)

	if filepath.ext == '.ma':
		import qshot.actions.create_files as cr
		cr.create_mayafile(context, None, filepath)
	else:
		raise NotImplemented('Can only create ma files')
	return True

def _sceneName():
	return Path(mc.file(q=True, sceneName=True))


def getAvailableNamespace(name):
	"""Get namespace with next avaiable copy number by checking all existing
	reference namespaces - including unloaded references. (Karl's bug)"""
	refs = mc.ls(type='reference')
	namespaces = []
	for referenceNode in mc.ls(type='reference'):
		if referenceNode!='sharedReferenceNode':
			filePathWithCopyNumber = mc.referenceQuery(referenceNode, filename=True)
			namespaces.append(mc.file(filePathWithCopyNumber, query=True, namespace=True))
	newNamespace = name
	i = 1
	while newNamespace in namespaces:
		newNamespace = '%s%i' % (name, i)
		i += 1
		if i > 10000:
			raise Exception('Cannot figure out new namespace')
	return newNamespace