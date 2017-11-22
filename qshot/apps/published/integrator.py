# Copyright (c) 2015 Shotgun Software Inc.
#
# CONFIDENTIAL AND PROPRIETARY
#
# This work is provided "AS IS" and subject to the Shotgun Pipeline Toolkit
# Source Code License included in this distribution package. See LICENSE.
# By accessing, using, copying or modifying this work you indicate your
# agreement to the Shotgun Pipeline Toolkit Source Code License. All rights
# not expressly granted therein are reserved by Shotgun Software Inc.

import os
import fnmatch
import qshot
from qshot import Path
import lib

MAYA, NUKE, RV, PYTHON = False, False, False, False
if qshot.EXECUTABLE == 'maya':
	MAYA = True
	import pymel.all as p
	import qshot.programs.maya.scene as scene
elif qshot.EXECUTABLE == 'nuke':
	NUKE = True
	import nuke
elif qshot.EXECUTABLE == 'rv':
	RV = True
else:
	PYTHON = True

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
_LOG = _loggers.register_logger(_LOGNAME)


##import sgtk
##from sgtk import Integrator
##from sgtk import TankError
##from sgtk.platform.qt import QtGui
# C:\tank\polly\tank\install\core\python\tank\hook.py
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
##def _check_error_message(message, which):
##	default_message = _ERROR_MESSAGES[which].split("'%s'")
##	return message.startswith(default_message[0]) \
##	       and message.endswith(default_message[1])

class SceneOperation(object):
	"""
	Integrator called to perform an operation with the
	current scene (equivalent to hooks in Tank)
	"""
	_log = _loggers.register_logger(_LOGNAME+'.SceneOperation')

##	def __init__(self, parent):
##		self.parent = parent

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
		self._log.debug("execute('{operation}', '{filepath}', {context})".format(**locals()))
		# /tank
		filepath = Path(filepath).fslash
		#'S:/pipeline/test_projects/qshot_test_project/'+data['code'])

##		if operation == "current_path":
##			return self.current_path(filepath, context)
##
##		elif operation == "integrator_open_file":
##			return self.integrator_open_file(filepath, context)
##
##		elif operation == 'save_file':
##			return self.save_file(filepath, context)
##
##		elif operation == 'integrator_create_file':
##			return self.integrator_create_file(filepath, context)
##
##		elif operation == 'integrator_load_reference':
##			return self.integrator_load_reference(filepath, context)
##
##		elif operation == 'integrator_unload_reference':
##			return self.integrator_unload_reference(filepath, context)
##
##		elif operation == 'integrator_remove_reference':
##			return self.integrator_remove_reference(filepath, context)
##
##		elif operation == 'integrator_import_file':
##			return self.integrator_import_file(filepath, context)

		if operation in ('integrator_reference_file',
		                 'integrator_reference_default',
		                 'integrator_reference_workfile',
		                 'integrator_reference_pubfile'):
			return self.integrator_reference_file(filepath, context, operation)

		elif hasattr(self, operation):
			func = getattr(self, operation)
			return func(filepath, context)

		else:
			raise NotImplementedError(operation)


	def current_path(self, filepath, context):
		if MAYA:
			return p.sceneName()
		if NUKE:
			return nuke.root().name()
		if RV:
			# not sure - maybe return current session file?
			pass
		if PYTHON:
			return ''
		raise NotImplementedError('current_path')

	# the names for the following methods are pretty clunky (integrator_create_file etc)
	# it's just to make it easier to search for them. They will be changed eventually

	def integrator_open_file(self, filepath, context):
		if not filepath.exists():
			raise IntegratorFileMissingError(_ERROR_MESSAGES['file_missing'] % filepath)

		if PYTHON:
			self._log.debug("# python: Path('%s').selectfile()" % filepath)
			return filepath.selectfile()

		if MAYA:
			self._log.debug("# maya: qshot.programs.maya.scene.openFile('%s')" % filepath)
			return scene.openFile(filepath)

		if NUKE:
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
				print _ERROR_MESSAGES['file_missing'] % filepath2
		return filepath

	def integrator_import_file(self, filepath, context, options=None):
		print ("pymel.core.importFile('%s', namespace='%s', ignoreVersion=True)"
		       % (filepath, filepath.stem))
		if not options:
			filepath = self.ma_mb_hack(filepath)
		if MAYA:
			import pymel.core as pc
			pc.importFile(str(filepath),
			              namespace=filepath.stem,
			              ignoreVersion=True)
			return True
		raise NotImplementedError('import_file')


	def _get_reference(self, filepath):
		references = lib._get_references(to_dict=True)
		if filepath.lower() not in references:
			# cocksucker hack ma/mb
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

	def integrator_reference_file(self, filepath, context, operation='integrator_reference_default'):
		# G:\ProgramFiles\Autodesk\Maya2016\Python\Lib\site-packages\pymel\core\system.py
		if operation=='integrator_reference_pubfile' and '/dev/' in filepath:
			# goddamnit - the filepath that is set on Context is the default dev ma file
			operation = 'FUCKING_CONTEXT_PATH_HACK'
		if operation in ('integrator_reference_default', 'FUCKING_CONTEXT_PATH_HACK'):
			# Reference the rig mb file, for the active asset, regardless of which
			# file happens to be selected in the gui. This is a cheap hack - we
			# simply figure out what the default file would be and reference that.
			# TODO: When referencing multiple files, this method will called be for
			# each reference, and we just change what ``context`` is set to.
			files = context.get_default_paths('public', 'rig')
			assert len(files)==1
			try:
				filepath = files[0]['pub']['path']
				filepath # breakpoint
			except:
				# where the hell does this bug come from, suddenly get_default_paths
				# returns just the pathsl, and not... whatever it used to return
				filepath = files[0]
			operation = 'integrator_reference_pubfile'

		filepath = Path(filepath)
		if not filepath.exists():
			raise IntegratorFileMissingError(_ERROR_MESSAGES['file_missing'] % filepath)

		namespace = Path(filepath.stem)
		if operation=='integrator_reference_pubfile'\
		   and filepath.ext2=='ma':
			filepath = self.ma_mb_hack(filepath)

		if operation=='integrator_reference_pubfile' and '_rig' in filepath:
			namespace = context.entity['code']

		print ("pymel.core.createReference('%s', namespace='%s', ignoreVersion=True)"
		       % (filepath, namespace))

		if MAYA:
			import pymel.core as pc

			pc.createReference(str(filepath),
			                   ignoreVersion = True,
			                   namespace=str(namespace))

			try:
				scene = Path(p.sceneName())
				from qshot.sql.model import Activity
				#from qshot.api import resolve_one
				data ={'entity':    {'code': context.entity['code'],
								     'id': context.entity['id'],
				                     'type': context.entity['entity_type']},
				       'task':      {'code': context.task['code'],
				                     'step': context.task['step'],
				                     'id': context.task['id']},
				       'reference_file':  str(filepath),
				       'reference_file_date': filepath.modified().datetime,
				       'operation': operation,
				       'scene':     scene,
				       'scene_date':scene.modified().datetime,
				       'qshot_version': qshot.__detailed_version__}
				ARGS = dict(code=('Referenced %s into %s'
				           % (filepath.name,scene.name)),
				            name  = 'Referenced asset %s' % scene.name,
				            text = ("Referenced %s into %s" % (filepath, scene)),
				            group = 'maya_create_reference',
				            project_id    = context.project.id,
				            projectname   = context.project.code,
				            entity_type   = 'Scene',
				            entity_code   = scene.stem,
				            entity_id     = None,
				            sequence_id   = None,
				            sequence_code = None,
				            #user_name     = qshot.LoggedInUser.name,
				            created_by_id  = qshot.LoggedInUser.id, # BUGFIX ALERT!
				            data = data)
				ac = Activity(**ARGS)
				ac.add_to_session(commit=True)
			except:
				pass
			return True
		return False


	def integrator_save_file(self, filepath, context):
		if NUKE:
			self._log.debug("# nuke: nuke.scriptSave()")
			return nuke.scriptSave()
		raise NotImplementedError('save')


	def integrator_save_as(self, targetpath, context):
		"""Save currently open file as target file"""
		if MAYA:
			p.renameFile(unicode(targetpath))
			self._log.debug("p.renameFile('%s')" % targetpath)
			p.saveFile()
			self._log.debug("# p.saveFile()")
			return True
		elif PYTHON:
			# This has no effect in standalone Python.... though could probably
			# implement that we COPY the source file instead of doing Save As
			return True
		raise NotImplementedError('save')


	def integrator_create_file(self, filepath, context):
		# copy default ma or nk file, depending on extension
		if filepath.ext in ('.ma','.mb'):
			if NUKE or RV:
				raise IntegratorError('`integrator_create_file` only works with Maya')

			self._log.debug("# python/maya: create_maya_scene(filepath, context)")
			success = create_maya_scene(filepath, context)
			return success

		raise NotImplementedError('create')


# tank
##            # do new scene as Maya doesn't like opening
##            # the scene it currently has open!
##            cmds.file(new=True, force=True)
##            cmds.file(filepath, open=True, force=True)
##            if PYTHON:
##                filepath.selectfile()
##		elif operation == "save":
##			# save the current scene:
##			cmds.file(save=True)
##		elif operation == "save_as":
##			# first rename the scene as filepath:
##			cmds.file(rename=filepath)
##
##			# Maya can choose the wrong file type so
##			# we should set it here explicitely based
##			# on the extension
##			maya_file_type = None
##			if filepath.lower().endswith(".ma"):
##				maya_file_type = "mayaAscii"
##			elif filepath.lower().endswith(".mb"):
##				maya_file_type = "mayaBinary"
##
##			# save the scene:
##			if maya_file_type:
##				cmds.file(save=True, force=True, type=maya_file_type)
##			else:
##				cmds.file(save=True, force=True)
##
##		elif operation == "reset":
##			"""
##            Reset the scene to an empty state
##            """
##			while cmds.file(query=True, modified=True):
##				# changes have been made to the scene
##				res = QtGui.QMessageBox.question(None,
##								                 "Save your scene?",
##								                 "Your scene has unsaved changes. Save before proceeding?",
##								                 QtGui.QMessageBox.Yes|QtGui.QMessageBox.No|QtGui.QMessageBox.Cancel)
##
##				if res == QtGui.QMessageBox.Cancel:
##					return False
##				elif res == QtGui.QMessageBox.No:
##					break
##				else:
##					scene_name = cmds.file(query=True, sn=True)
##					if not scene_name:
##						cmds.SaveSceneAs()
##					else:
##						cmds.file(save=True)
##
##			# do new file:
##			cmds.file(newFile=True, force=True)
##			return True
# /tank


def create_maya_scene(filepath, context):
	"""Creates a default Maya scene file for an asset.

	If a template file exists in "", that file will be used.
	If not, it will use the default Maya template file
	(qshot/projectpaths/resources/asset_startfile.ma|mb).

	Note: A similar method exists in qshot.projectpaths.assetpath.MayaScene.
	This function and that method will be merged."""
	_LOG.info("integrator.create_maya_scene('%s', %s)" % (filepath, context))

	if filepath.exists():
		raise IntegratorError(_ERROR_MESSAGES['cannot_create_existing_file'] % filepath)

	# Use the project's default template if any exists
	if filepath.ext == '.ma':
		maya_asset_tpl, maya_shot_tpl= '',''
		templatedir = context.project_root / '.config/templates'
		maya_asset_tpl = templatedir / 'asset.ma'

		if not maya_asset_tpl.exists():
			# use default template
			maya_asset_tpl = Path(qshot.ROOT, "projectpaths/resources/asset_startfile.ma")
			maya_asset_tpl.copy(filepath)
		return True
	raise NotImplemented('create_maya_scene - mb?')