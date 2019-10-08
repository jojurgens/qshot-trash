import os
from functools import partial

from qshot import Path
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.apps.qtray.launcher_config as cnf
import qshot.icons2 as qicons

import qshot.loggers2 as logging
LOG = logging.getLogger('qshot.qtray.launch_program')

class ProgramEnvMenu(QtGui.QMenu):
	"""
	Builds a menu based on what bat files are found in the studio/launchers folder
	"""
	programVersionSelected = QtCore.Signal(str, str)

	def __init__(self, parent, studio_version):
		super(ProgramEnvMenu, self).__init__(parent)
		LOG.debug('')
		self.DICT = self.__dict__
		self.studio_version = studio_version
		self.scriptDir = self._scriptDir_old if studio_version=='master' else self._scriptDir_dev
		self.studioDir = cnf.STUDIO_SCRIPTDIR if studio_version=='master' else 'S:\\pipeline\\qscripts\\studio\\studio-dev' # hardcoded, fuckit

	def showEvent(self, event):
		LOG.debug('')
		self.clear()
		if not self.scriptDir.exists():
			return

		bats = self.scriptDir.files('*.bat')
		for bat in bats:
			self._addBat(self, bat)

		self.addSeparator()
		for subdir in self.scriptDir.dirs():
			self._addSubdirMenu(self, subdir)

		self.addSeparator()

		qth.makeAction(self, 'QBoot...',
		               lambda: os.startfile( os.path.normpath(self.studioDir + '/qboot.pyw')),
		               qicons.Icon(r"S:\pipeline\qscripts\studio\studio-master\studio\qboot\ui\if_command_prompt_98682.png"))

		qth.makeAction(self, 'Open LaunchScript Folder...',
		               lambda: os.startfile(self.scriptDir),
		               qicons.folders.folder_open)

		##env_py = Path(self.studioDir).parent / 'studio/environment/environment.py'
		##qth.makeAction(self, 'Edit environment.py',
		##               lambda: Path(env_py).selectfile(),
		##               qicons.fileicons.python_file_16)

		super(ProgramEnvMenu, self).showEvent(event)

	def _addSubdirMenu(self, parent, subdir):
		bats = subdir.files('*.bat')
		if bats:
			menu = QtGui.QMenu(self)
			menu.setTitle(subdir.name.capitalize()),
			menu.setIcon(qicons.folders.folder_open.QIcon)
			parent.addMenu(menu)

			for subsub in subdir.dirs():
				self._addSubdirMenu(menu, subsub)

			for bat in bats:
				self._addBat(menu, bat)

	def _addBat(self, menu, batfile):
		menuLabel, buttonLabel = get_startscript_name(batfile)
		icon = qicons.logos.houdini if 'houdini' in batfile.lower() else qicons.logos.maya

		action = qth.makeAction(menu, menuLabel,
		                        partial(self.launchProgram, buttonLabel+'\n', batfile),
		                        icon)
		return action

	def launchProgram(self, label, batfile):
		LOG.info('')
		self.programVersionSelected.emit(label, batfile)


class MayaEnvMenu(ProgramEnvMenu):
	software = 'mayabeta'
	_scriptDir_old = Path(cnf.MAYA_LAUNCHSCRIPT_FOLDER)
	_scriptDir_dev = Path(cnf.MAYA_DEV_LAUNCHSCRIPT_FOLDER)


class HoudiniEnvMenu(ProgramEnvMenu):
	software = 'houdini'
	_scriptDir_old = Path(cnf.HOUDINI_LAUNCHSCRIPT_FOLDER)
	_scriptDir_dev = Path(cnf.HOUDINI_DEV_LAUNCHSCRIPT_FOLDER)

def get_startscript_name(batfile):
	batfile = Path(batfile)
	if not batfile.exists():
		return '', ''
	else:
		text = batfile.read()
		if text.startswith(':'):
			menuLabel = buttonLabel = text[2:].split('\n')[0].strip()
		else:
			menuLabel = buttonLabel = batfile.stem.replace('_', ' ').capitalize()
		if 'qlaunch_label' in text:
			buttonLabel = text.split('qlaunch_label')[1].split('\n')[0].replace('=','').strip()

	return menuLabel, buttonLabel
