# The open/create files & folders functionality is a total mess that has
# been written over a period of 4 or 5 years. We're moving all the code
# into a couple of modules, then we'll clean it all up in time for Qshot 4

import os
import warnings

import qshot
from qshot.qt import QtGui, QtCore
import qshot.icons2 as qicons
from . import version_path as vp

from qshot import loggers
LOG = loggers.getLogger(__name__)

qshot.constants.actions.openDir


def _handle_warning(text, title, callback=None):
	if callback:
		callback(text, title)
	else:
		warnings.warn(text)

def _handle_error(text, title, exception_class=None, callback=None):
	if callback:
		callback(text, title)
	else:
		exception_class = exception_class or Exception
		raise exception_class(text)

def open_dir_2021(entities, movie=False):
	# This is the nice new one. Everything else is using ugly old open_dir.py stuff
	if not entities:
		_handle_warning('No entities specified')
		return

	paths = [_get_versionpath(e, movie=movie) for e in entities]
	#if len(paths) etc
	not_found = []
	for path, isdir in paths[:25]:
		if not os.path.exists(path):
			not_found.append(path)
		elif isdir:
			LOG.info('Open %s' % path)
			path.startfile()
		else:
			LOG.info('Show %s' % path)
			path.selectfile()
	return not_found


class OpenVersionFoldersAction(QtGui.QAction):
	# Experiment with using actual Qt QActions directly
	def __init__(self, parent, label, versions, maxFolders=10, icon=None, movie=None):
		QtGui.QAction.__init__(self, parent)
		self._versions = versions
		self._movie = movie
		if icon:
			self.setIcon(icon)
		elif movie:
			self.setIcon(qicons.folders.folder_mov.QIcon)
		else:
			self.setIcon(qicons.folders.folder_imseq.QIcon)

		self.setText(label)
		self.triggered.connect(self.execute)

		self._paths = []
		for v in versions:
			if v not in (None, '', 'deferred_load'):
				self._paths.append(_get_versionpath(v, movie))

		if versions and len(versions) < 10: # dbconfig
			self._thread = _CheckVersionExists(self, self._paths[:])
			self._thread.missing.connect(self.pathsMissing)
			self._thread.start()
		else:
			self.setDisabled(True)

	def execute(self, dryRun=False):
		missing = []
		for path, isdir in self._paths:
			if not path.exists():
				missing.append(path)
			else:
				if isdir:
					path.startfile()
				else:
					path.selectfile()
		if missing:
			QtGui.QMessageBox.warning(
				qshot.get_app(self).window, 'Missing Files',
				'Could not find\n%s' % '\n'.join(missing)
			)

	def pathsMissing(self, missing):
		if len(self._versions) == len(missing):
			self.setDisabled(True)
	##if len(versions)>10 and parent:
	##	parent.appCommand.emit(C.signal_showAppMessage,
	##	                       {'level': 'warn',
	##	                        'message': 'Can\'t open more than 10 folders at a time'})
	##missing = []
	##if missing:
	##	if parent:
	##		QtGui.QMessageBox.warning(parent, 'Not found', 'Could not find\n' + '\n'.join(missing))
	##		raise OSError('Could not find' + ', '.join(missing))


class _CheckVersionExists(QtCore.QThread):
	missing = QtCore.Signal(list)
	def __init__(self, parent, paths):
		super(_CheckVersionExists, self).__init__(parent)
		self._paths = paths

	def start(self):
		missing = []
		for path, isdir in self._paths:
			if not path:
				missing.append('x')
			elif not path.parent.exists():
				missing.append(path)
		if missing:
			self.missing.emit(missing)

@qshot.catch_errors
def makeVersionFolderActions(menu, entities, imseqOnly=False):
	if entities[0]['entity_type']=='Shot':
		versions = [ent['version_latest'] \
					for ent in entities
					if ent['version_latest'] not in (None, '', {}, 'deferred_load')]
	else:
		versions = entities

	ac1 = OpenVersionFoldersAction(menu, "Current Version - Image Sequence",
										versions)
	menu.addAction(ac1)

	if not imseqOnly:
		ac2 = OpenVersionFoldersAction(menu, "Current Version - Movie Folder",
									  versions, movie=True,
									  icon = qicons.folders.folder_mov.QIcon)
		menu.addAction(ac2)
	else:
		ac2 = None
	return ac1, ac2

def _get_versionpath(version, movie=False):
	path = vp.extract_path(version, movie=movie, get_editorial_movs=True)
	if path.ext2 in qshot.lib.qpath.FILETYPES_MOVIE:
		return path, False
	else:
		return path.parent, True


class open_slatefolder(qshot.Command):
	_lazy = False
	_extra_report_data = ['entity_info', 'takefolder']

	def main(self):
		self.paths = []
		self.slates = self.get_slates()
		self.warnings = []
		self.result = []

		for slate in self.slates:
			paths = self.get_paths(slate)
			if paths.scene_dir.exists():
				self.result.append(paths.scene_dir)
				paths.scene_dir.startfile()
			else:
				self.warnings.append(paths.scene_dir)
		if self.warnings:
			self.warning('Could not find %s' % ', '.join(self.warnings))

	def get_slates(self):
		from qshot import api # avoid circular import
		if 'shots' in self.args:
			shot = self.args['shots'][0]
		else:
			shot = self.parent.first.sourcedata
		shot = api.resolve('Shot', shot)
		slates = shot.slates
		if slates:
			return slates
		return []

	def get_paths(self, slate):
		import qshot.apps.sm.slatepaths
		return qshot.apps.sm.slatepaths.get_paths(slate)