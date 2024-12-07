import os, time
from qshot.qt import all as qt
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.qthelpers as qth
from qshot import loggers
import qshot.config.tasks as config_tasks
import qshot.filesys.projectpaths
from qshot import filesys, Path as Qpath
import qshot.filesys.version_path as vp

from .. import explorer_config as ex
from .. import explorer_widget

_log = loggers.getLogger(ex._LOGNAME+'.command')

class VersionExplorerState(object):
	def __init__(self):
		self.show_image_sequence = True
		self.show_movie = False
		self.latest_dir = False
		self.what = self.set_what()

	def set_what(self):
		self.what = (
			'image_sequence' if self.show_image_sequence
			else 'movie'
		)
		return self.what

	def __repr__(self):
		return (
			"<VersionExplorerState image_sequence: {image_sequence}, movie: '{movie}',"
			' latest_dir: {latest_dir}>'.format(**self.__dict__)
		)

class VersionExplorerWidget(explorer_widget.ExplorerWidget):
	def __init__(self, *args, **kwargs):
		self.guiState = VersionExplorerState()
		super(VersionExplorerWidget, self).__init__(*args, **kwargs)

	def _add_toolbar(self, SUBTAB_ARGS):
		toolbar = VersionToolBar(
			self, self.treewidget, SUBTAB_ARGS, self.NAME+'/toolbar',
			self.parentPageEvilHack, self.guiState,
		)
		toolbar.toolbarStateChanged.connect(self.set_path)
		toolbar.bookmarkSelected.connect(self.chdir)
		return toolbar

	def set_path(self, entity_type='', what='', data=None, step='', **kwargs):
		if entity_type=='PlayItem':
			data = [x['version'] for x in data]

		_log.debug(what)
		if data:
			self.entities = data
		else:
			data = self.entities

		if what:
			qshot.RAISE_HELL('what is', what)
		movie = self.guiState.show_movie

		paths = []
		all_paths = sorted(set(
			[vp.extract_path(x, movie=movie, get_editorial_movs=movie) for x in data]
		))
		paths = [p for p in all_paths if p]

		if not paths:
			# Nothing found. Get the default path instead
			for x in data:
				if (x['path_base'] and not movie) or (x['path_movie'] and movie):
					pth = vp.get_path(x, movie=movie)
					if pth:
						paths.append(pth)

		select_file = ''
		if len(paths) > 1:
			path = Qpath(os.path.commonprefix(paths))
		else:
			path = paths[0]
		if path.endswith('.mov'):
			select_file = path.name
			path = path.parent # kardemomme haha

		return self.chdir(
			path,
			showHideWidgets=False,
			go_up_to_existing_parent=True,
			select_file=select_file
		)

class VersionToolBar(explorer_widget.ToolBar):
	toolbarStateChanged = qt.Signal()

	def __init__(self, parent, treeWidget, SUBTAB_ARGS, objectName, parentPageEvilHack, guiState):
		self.guiState = guiState # type: VersionExplorerState
		super(VersionToolBar, self).__init__(parent, treeWidget, SUBTAB_ARGS, objectName, parentPageEvilHack)

	def _setup_buttons(self):
		self.imseqRadioButton = qtw.RadioButton(
			self, 'Image Sequence',
			clicked = self.selectionChanged,
			checked = self.guiState.show_image_sequence,
			parentLayout = self
		)
		self.movieRadioButton = qtw.RadioButton(
			self, 'Movie',
			clicked = self.selectionChanged,
			checked = self.guiState.show_movie,
			parentLayout = self
		)


	def selectionChanged(self, *x, **xx):
		self.guiState.show_image_sequence = self.imseqRadioButton.isChecked()
		self.guiState.show_movie = self.movieRadioButton.isChecked()

		self.guiState.set_what()
		self.toolbarStateChanged.emit()