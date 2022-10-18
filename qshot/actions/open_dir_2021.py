# The open/create files & folders functionality is a total mess that has
# been written over a period of 4 or 5 years. We're moving all the code
# into a couple of modules, then we'll clean it all up in time for Qshot 4

import os
import warnings

import qshot
from qshot import api, Path, _entity_hash, constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.projectpaths.assetpath2 as ap2
import qshot.projectpaths.fix_paths as fixpt
import qshot.projectpaths.version_path as vp

from qshot import loggers
LOG = loggers.getLogger(__name__)

qshot.constants.actions.openDir


def handle_warning(text, title, callback=None):
	if callback:
		callback(text, title)
	else:
		warnings.warn(text)

def handle_error(text, title, exception_class=None, callback=None):
	if callback:
		callback(text, title)
	else:
		exception_class = exception_class or Exception
		raise exception_class(text)

def open_dir_2021(entities, movie=False):
	# This is the nice new one. Everything else is using ugly old open_dir.py stuff
	if not entities:
		handle_warning('No entities specified')
		return

	paths = [_get_versionpath(e, movie=movie) for e in entities]
	#if len(paths) etc
	for path, isdir in paths[:25]:
		if isdir:
			LOG.info('Open %s' % path)
			path.startfile()
		else:
			LOG.info('Show %s' % path)
			path.selectfile()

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

		if versions:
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
			QtGui.QMessageBox.warning(self.parent(), 'Missing Files',
									  'Could not find\n%s' % '\n'.join(missing))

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
		import qshot.sm.slatepaths
		return qshot.sm.slatepaths.get_paths(slate)

"""
class open_takefolder(qshot.Command): # deprecated on kardemomme
	LOG.info('')
	_extra_report_data = ['entity_info', 'takefolder']

	def main(self):
		self.paths = self.get_paths()
		if self.paths is False:
			return
		if self.paths is None:
			raise Exception('No paths')

		ERRLOG = self.entity_info = self.parent._debug_info()
		path = self.takefolder = self.paths['scene_dir'].replace('//','/')

		if not path.exists():
			self.warning('Cannot find %s' % path)
		else:
			path.startfile()

	def get_paths(self):
		if 'shots' in self.args:
			entity = self.args['shots'][0]
		else:
			entity = self.parent.first.sourcedata

		if entity['entity_type'] == 'Cut': # CutPage hack 38292
			entity = entity['shot']

		if entity['entity_type'] == 'Shot':
			filters = [['shots>Shot.id', 'is', [entity['id']]],
			           ['status', 'is_not', 'planned']]
			takequery = api._fnd('Take', fancyfilters=filters)
			#take = api._fnd('Shot', id=parent.first.sourcedata['id'], joinedload=['takes'])
			if not takequery.records:
				self.warning('This shot has no takes')
				return False

			take = takequery.data[0]
		else:
			take = entity

		import qshot.sm.takepaths as dragpaths
		paths = dragpaths.get_paths(**take)
		paths = dragpaths.local_machine_hack(paths)
		self.take, self.entity, self.filters, self.paths = take, entity, filters, paths
		return paths

class launch_dragonframe(open_takefolder):
	LOG.info('')
##	# equivalent action in take_menu
##	def get_paths():
##		take = menu.first.sourcedata
##		import qshot.sm.takepaths as dragpaths
##		return dragpaths.get_paths(**menu.first.sourcedata)

	def main(self):
		path = self.get_paths()['scene_dir'].replace('//','/')
		if not path.exists():
			QtGui.QMessageBox.warning(menu, 'Error',
				                      'Cannot find %s'%path,
				                      QtGui.QMessageBox.Ok)
		else:
			import subprocess
			subprocess.Popen('"C:\Program Files (x86)\DZED\Dragonframe\Dragonframe.exe" "%s"' % path)
"""