from __future__ import division
from qshot.qsix import unicode, basestring

import sys
import qshot.context
from qshot import Path
from qshot import filesys
from qshot import loggers
from . import constants as c
from . import lib

if c.MAYA:
	import maya.cmds as mc
	from qscripts.apps.maya import qload_commands as qcm
elif qshot.EXECUTABLE == 'nuke':
	import nuke

_LOG = loggers.getLogger(__name__)

class IntegratorError(Exception):
	pass
class IntegratorFileMissingError(Exception):
	pass
class IntegratorFolderMissingError(Exception):
	pass

_ERROR_MESSAGES = {
    'file_and_folder_missing':     "Neither the file '%s' or its parent folder exist",
    'file_missing':                "The file '%s' does not exist",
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
		                        THIS IS A FUCKING LIE. IT'S THE VARIATION!

		:param parent_action:   This is the action that this scene operation is
		                        being executed for.  This can be one of:
		                        - open_file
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
		if operation in (c.REFERENCE_FILE,
		                 c.REFERENCE_DEFAULT,
		                 c.REFERENCE_WORKFILE,
		                 c.REFERENCE_PUBFILE):
			return self.reference_file(filepath, context, operation)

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
		##if operation==c.OPEN_FILE:
		##	if c.MAYA_VERSION > 2018:
		##		raise IntegratorError("This operation is disabled in Maya 2019."
		##		                      " You can right click the file and select 'Copy File Path'"
		##		                      " instead, then paste that in the Maya Open box")
		return True

	# the names for the following methods are pretty clunky (create_file etc)
	# it's just to make it easier to search for them. They will be changed eventually

	def open_file(self, filepath, context):
		filepath = Path(filepath)
		if not filepath.exists():
			raise IntegratorFileMissingError(_ERROR_MESSAGES['file_missing'] % filepath)

		if c.PYTHON or c.MOCK_MAYA:
			self._log.debug("# python: Path('%s').selectfile()" % filepath)
			return filepath.selectfile()

		if c.MAYA:
			qcm.openFile(str(filepath))
			return True

		if c.NUKE:
			self._log.debug("# nuke: nuke.scriptOpen('%s')" % filepath)
			return nuke.scriptOpen(filepath)
		raise NotImplementedError('open_file')

	def _ma_mb_hack(self, filepath, errors='strict'):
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

	def load_usd(self, filepaths, context, options=None):
		if isinstance(filepaths, basestring):
			filepaths = [filepaths]
		try:
			from qsd.tools.maya.reference_usd_asset import reference_usd_asset
		except:
			sys.path.append(r'S:\pipeline\qscripts\qsd\qsd-dev')
			from qsd.tools.maya.reference_usd_asset import reference_usd_asset

		for pth in filepaths: # pth = filepaths[0]
			# Seems Context is no lomnger passed here.
			# That's pretty lame, but deal with it later...
			splat = pth.split('/')
			if c.MAYA:
				reference_usd_asset(
					assetPath=str(pth),
					assetType=splat[-3],
					namespace=splat[-2]
				)
			else:
				pth.selectfile()

	def import_file(self, filepath, context, options=None):
		self._log.debug(c.IMPORT_FILE)
		print("pymel.core.importFile('%s', namespace='%s', ignoreVersion=True)"
		       % (filepath, filepath.stem))
		if not options:
			filepath = self._ma_mb_hack(filepath)
		if c.MAYA:
			qcm.importFile(str(filepath))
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

	def remove_reference(self, filepath, context):
		reference = self._get_reference(filepath)
		self._log.info('remove_reference: %s' % reference)
		reference.remove()
		return True

	def unload_reference(self, filepath, context):
		reference = self._get_reference(filepath)
		self._log.info('unload_reference: %s' % reference)
		reference.unload()
		return True

	def load_reference(self, filepath, context):
		reference = self._get_reference(filepath)
		self._log.info('load_reference: %s' % reference)
		reference.load()
		return True

	def reference_file(self, filepath, variation, operation=c.REFERENCE_DEFAULT):
		_LOG.debug('reference_file')
		if (
			operation == c.REFERENCE_DEFAULT
			or (operation == c.REFERENCE_PUBFILE and '/dev/' in filepath)
			):
			# Reference the rig mb file, for the active asset, regardless of which
			# file happens to be selected in the gui. This is a cheap hack - we
			# simply figure out what the default file would be and reference that.
			# TODO: When referencing multiple files, this method will called be for
			# each reference, and we just change what ``context`` is set to.
			expected_path = filesys.path_from_entity(
				variation.entity, variation.step, default_pubfile=True
			)
			if variation.pub_path != expected_path:
				qshot.RAISE_HELL('variant.pub_path != expected_path')
			operation = c.REFERENCE_PUBFILE

		filepath = Path(filepath)
		if not filepath.exists():
			raise IntegratorFileMissingError(_ERROR_MESSAGES['file_missing'] % filepath)

		if operation==c.REFERENCE_PUBFILE\
		   and filepath.ext2=='ma':
			filepath = self._ma_mb_hack(filepath)

		if operation==c.REFERENCE_PUBFILE and variation.step=='rig':
			namespace = variation.entity['code']
		else:
			#namespace = '%s_%s' % (variation.assetname, variation.step)
			namespace = filepath.stem

		if c.MAYA or c.MOCK_MAYA:
			if not c.MAYA:
				Path(filepath).selectfile()
			else:
				qcm.createReference(str(filepath), namespace)

		if c.MAYA or c.MOCK_MAYA:
			return True
		return False

	def save_file(self, filepath, variation=None):
		if c.NUKE:
			self._log.debug("# nuke: nuke.scriptSave()")
			return nuke.scriptSave()
		raise NotImplementedError('save')

	def save_as(self, targetpath, variation=None):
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


	def create_file(self, filepath, variation):
		# copy default ma or nk file, depending on extension
		if filepath.ext in ('.ma','.mb'):
			if c.NUKE or c.RV:
				raise IntegratorError('`create_file` only works with Maya')

			self._log.debug("# create_file > create_asset_step_files")

			# I can't remember where the filepath value originates from, but
			# create_asset_step_files ALSO figures out the filepath for us. Which
			# is better. I dont know. Just hacking this now, will clean up once we
			# move QLoad to 3.0
			from qshot.filesys.create_files_gui import create_asset_step_files
			result = create_asset_step_files(widget=None,
			                                 entity = variation.entity,
			                                 step = variation.step,
			                                 #task = None,# context.task,
			                                 create_rootdir = True,
			                                 debug = {'expected_filepath': filepath})
			return result not in (None, False)

		raise NotImplementedError('create')

def _sceneName():
	return Path(mc.file(q=True, sceneName=True))

# Save activity record to Qshot when creating references
# Not in use yet - we need some magic (probably on context) to figure out the current seq, scene and shot
"""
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
