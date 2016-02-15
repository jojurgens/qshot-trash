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
from qshot import Path

##import sgtk
##from sgtk import Hook
##from sgtk import TankError
##from sgtk.platform.qt import QtGui
# C:\tank\polly\tank\install\core\python\tank\hook.py
# C:\tank\polly\tank\install\apps\app_store\tk-multi-workfiles2\v0.7.21\hooks\scene_operation_tk-maya.py

class HookError(Exception):
	pass
_ERROR_MESSAGES = {
    'file_and_folder_missing': "Neither the file '%s' or its parent folder exist",
    'file_missing': "The file '%s' does not exist",
}
def _check_error_message(message, which):
	default_message = _ERROR_MESSAGES[which].split("'%s'")
	return message.startswith(default_message[0]) \
	       and message.endswith(default_message[1])

class SceneOperation(object):
	"""
	Hook called to perform an operation with the
	current scene
	"""

	def __init__(self, parent):
		self.parent = parent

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
		filepath = Path(filepath)#'S:/pipeline/test_projects/qshot_test_project/'+data['code'])
		if operation == "current_path":
			if MAYA:
				return p.sceneName()
			if NUKE:
				return nuke.root().name()
			if RV:
				# not sure - maybe return current session file?
				pass
			if PYTHON:
				return ''

		elif operation == "open":
			if PYTHON:
				if not filepath.exists():
					if filepath.parent.exists():
						filepath.parent.startfile()
					else:
						raise HookError(_ERROR_MESSAGES['file_and_folder_missing'] % filepath)
				else:
					filepath.select_file()

			if not filepath.exists():
				raise HookError(_ERROR_MESSAGES['file_missing'] % filepath)

			if MAYA:
				scene.openFile(filepath)
			if NUKE:
				nuke.scriptOpen(filepath)

		elif operation == 'save':
			if NUKE:
				nuke.scriptSave()

		elif operation == 'create':
			if Path(filepath.exists()):
				raise HookError("File exists: '%s'" % filepath)
			create_maya_scene(context['project'], filepath)

		raise NotImplementedError(operation)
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

def create_maya_scene(project, asset):
	"""Creates a default Maya scene file for an asset.

	If a template file exists in "", that file will be used.
	If not, it will use the default Maya template file
	(qshot/projectpaths/resources/asset_startfile.ma|mb).

	Note: A similar method exists in qshot.projectpaths.assetpath.MayaScene.
	This function and that method will be merged."""
	template = Path