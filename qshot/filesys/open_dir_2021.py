# The open/create files & folders functionality is a total mess that has
# been written over a period of 4 or 5 years. We're moving all the code
# into a couple of modules, then we'll clean it all up in time for Qshot 4

import os
import warnings

import qshot
from qshot import api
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

def open_dir_2021(entities, selected_task_step='', movie=False):
	# Not in use We're only using OpenVersionFoldersAction from version menu now
	# Everythubg else is using ugly old open_dir.py stuff
	if not entities:
		handle_warning('No entities specified')
		return

	entity_type = api.get_entity_type(entities)
	paths, missing = [], []

	for e in entities:
		path, isdir, exists = get_versionpath(e, movie=movie, check_exists=False)
		if not exists:
			missing.append(path)
		elif isdir:
			path.startfile()
		else:
			path.selectfile()


def get_versionpath(version, movie=False, check_exists=False):
	projectdir = version['project']['path_root']
	path, isdir, exists = '', None, None
	if movie:
		if version['path_movie']:
			path = fixpt.join_projectdir(projectdir, version['path_movie'])
			isdir = False
	else:
		if version['path_base']:
			path = fixpt.join_projectdir(projectdir, version['path_base'])
			path = path.parent
			isdir = True
		else:
			return '', None, False
	if check_exists:
		exists = path.exists()
	return path, isdir, None


from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons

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
			## qicons.actions.nounproject_folder_open.QIcon
			self.setIcon(qicons.folders.folder_imseq.QIcon)

		self.setText(label)
		self.triggered.connect(self.execute)
		self._paths = [get_versionpath(v, movie, False) for v in versions]

		if versions:
			self._thread = _CheckVersionExists(self, self._paths)
			self._thread.missing.connect(self.pathsMissing)
			self._thread.start()
		else:
			self.setDisabled(True)

	def execute(self, dryRun=False):
		missing = []
		for path, isdir, xx in self._paths:
			if isdir:
				path.startfile()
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
		for path, x, xx in self._paths:
			if not path:
				missing.append('x')
			elif not path.exists():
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

	from qshot.actions.open_dir_2021 import OpenVersionFoldersAction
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
def _get_version_paths(versions, check_exists=False):
	def main(self):
		self.paths = self.get_paths()
		if self.paths is False:
			return
	if not versions:
			raise Exception('No paths')
		return []
		ERRLOG = self.entity_info = self.parent._debug_info()
		path = self.takefolder = self.paths['scene_dir'].replace('//','/')
	import qshot.projectpaths.version_path as vpath
		if not path.exists():
			self.warning('Cannot find %s' % path)
		else:
			path.startfile()
	paths = []
	def get_paths(self):
		if 'shots' in self.args:
			entity = self.args['shots'][0]
		else:
			entity = self.parent.first.sourcedata
	for v in versions:
		if entity['entity_type'] == 'Cut': # CutPage hack 38292
			entity = entity['shot']
		filepath = vpath.extract_path(v)
		if entity['entity_type'] == 'Shot':
			filters = [['shots>Shot.id', 'is', [entity['id']]],
			           ['status', 'is_not', 'planned']]
			takequery = api._fnd('Take', fancyfilters=filters)
			#take = api._fnd('Shot', id=parent.first.sourcedata['id'], joinedload=['takes'])
			if not takequery.records:
		if check_exists and not filepath.exists():
			continue
		paths.append(filepath)
			take = takequery.data[0]
		else:
			take = entity
	parentdirs = list(set([p.parent for p in paths]))
		import qshot.sm.takepaths as dragpaths
		paths = dragpaths.get_paths(**take)
		paths = dragpaths.local_machine_hack(paths)
		self.take, self.entity, self.filters, self.paths = take, entity, filters, paths
	return parentdirs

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