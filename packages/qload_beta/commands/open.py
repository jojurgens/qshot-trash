from __future__ import division, print_function
from qshot.qsix import basestring#, reload
import six

import os, sys, time
import datetime as dt
import weakref


import qshot
import qshot.core
import qshot.core.support
from qshot import Path
from qshot import loggers
from qshot.qt import QtGui #  QtCore,

from .. import constants as c
from ..load import AssetVariation
from . import bolla as core
from . import command_manager

if c.MAYA:
	import maya.cmds as mc # type: ignore
	import maya.mel as mel # type: ignore
	from qscripts.apps.maya import qload_commands as qcm # type: ignore
elif qshot.EXECUTABLE == 'nuke':
	import nuke # type: ignore

FILE_NOT_REGISTERED = 'FILE_NOT_REGISTERED'
SNAPSHOT_SAVE_FIRST = True
ZIP_SUBPROCESS = True

def _tooltip(command, text):
	if qshot.DEBUGMODE:
		return '<b>%s</b><br>%s <font color=grey># 83471</font>' % (command, text)
	return text


class OpenCommand(command_manager.Command):
	_log = loggers.getLogger(__name__+'.OpenCommand')

	def _GO_BABY_GO(self, filepath, variation, options=None):
		if not filepath.exists():
			raise core.FileMissingError(
			    core._ERROR_MESSAGES['file_missing'] % filepath
			)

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

	def _offer_to_create_file(self, filepath):
		reply = QtGui.QMessageBox.question(
			self.parent(),
			'File Missing',
			("File does not exist:\n'%s'" "\nDo you want to create it now?")
			% filepath.replace('\\', '/'),
			QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			QtGui.QMessageBox.Yes,
		)
		return reply==QtGui.QMessageBox.Yes