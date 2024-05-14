from __future__ import division
import time
from qshot.qt import all as qt
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.qthelpers as qth
tm = time.time()
from qshot import loggers
import qshot.config.tasks as config_tasks
import qshot.filesys.projectpaths
from qshot import filesys

from . import explorer_config as ex
from . import explorer_widget

_log = loggers.getLogger(ex._LOGNAME+'.command')

if qshot.TYPE_CHECKING:
	from . import explorer_tab

class AssetExplorerState(object):
	def __init__(self):
		self.asset_root = True
		self.step = ''
		self.dev_dir = False
		self.latest_dir = False
		self.what = self.set_what()

	def set_what(self):
		self.what = (
			'asset_root' if self.asset_root
			else self.step or 'asset_root'
		)
		return self.what

	def __repr__(self):
		return (
			"<AssetExplorerState asset_root: {asset_root}, step: '{step}', dev_dir: {dev_dir},"
			' latest_dir: {latest_dir}>'.format(**self.__dict__)
		)

class AssetExplorerWidget(explorer_widget.ExplorerWidget):
	def __init__(self, *args, **kwargs):
		self.guiState = AssetExplorerState()
		super(AssetExplorerWidget, self).__init__(*args, **kwargs)
		del self.WHAT_HACK
		del self.WHAT_HACK_2
		del self.projectpaths
		del self.seqname
		del self.shotname
		del self.what

	def _add_toolbar(self, SUBTAB_ARGS):
		toolbar = AssetToolBar(
			self, self.treewidget, SUBTAB_ARGS, self.NAME+'/toolbar',
			self.parentPageEvilHack, self.guiState,
			)
		toolbar.toolbarStateChanged.connect(self.set_path)
		return toolbar

	def set_path(self, entity_type='', what='', data=None, **kwargs):
		self._log.debug('')
		self._shitfuck_args = locals().copy()

		if data:
			self.entities = data
		else:
			data = self.entities
		self.toolbar.setEnabled(data not in ([], None, ()))

		if isinstance(data, dict):
			qshot.RAISE_HELL('data not dict')
			data = [data]

		path = filesys.path_from_entity(
			entity = data[0],
			step = self.guiState.step if not self.guiState.asset_root else '',
			db = False
		)

		if not self.guiState.asset_root:
			if self.guiState.dev_dir:
				path += '/default/dev'
			elif self.guiState.latest_dir:
				path += '/default/pub/latest'
		return self.chdir(
			path, showHideWidgets=False, go_up_to_existing_parent=True
		)

class AssetToolBar(explorer_widget.ToolBar):
	toolbarStateChanged = qt.Signal()

	def __init__(self, parent, treeWidget, SUBTAB_ARGS, objectName, parentPageEvilHack, guiState):
		self.guiState = guiState # type: AssetExplorerState
		super(AssetToolBar, self).__init__(parent, treeWidget, SUBTAB_ARGS, objectName, parentPageEvilHack)
		del self.selected_buttons

	def _setup_buttons(self):
		self.radioCollection1 = qt.QButtonGroup(self)
		self.radioCollection2 = qt.QButtonGroup(self)
		self.assetRootRadioButton = qtw.RadioButton(
			self, 'AssetDir',
			clicked = self.selectionChanged,
			parentLayout = self,
			buttonGroup = self.radioCollection1,
			checked = True
		)
		self.stepdirRadioButton = qtw.RadioButton(
			self, 'Step: ',
			clicked = self.selectionChanged,
			parentLayout = self,
			buttonGroup = self.radioCollection1
		)
		self.stepCombo = qtw.ComboBox(
			self,
			items = [''] + config_tasks.get_steps('Asset', self.SUBTAB_ARGS['projectname']),
			parentLayout = self,
			currentIndexChanged = self._stepSelected
		)
		self.stepRootRadioButton = qtw.RadioButton(
			self, 'Step dir',
			clicked = self.selectionChanged,
			parentLayout = self,
			buttonGroup = self.radioCollection2,
			checked = True
		)
		self.devdirRadioButton = qtw.RadioButton(
			self, 'Dev',
			clicked = self.selectionChanged,
			parentLayout = self,
			buttonGroup = self.radioCollection2
		)
		self.latestRadioButton = qtw.RadioButton(
			self, 'Latest',
			clicked = self.selectionChanged,
			parentLayout = self,
			buttonGroup = self.radioCollection2
		)
		self.setButtonsEnabled()
		self.addHelpButton()

	def selectionChanged(self, *x, **xx):
		self.guiState.asset_root = self.assetRootRadioButton.isChecked()
		self.guiState.step = self.stepCombo.currentText()
		self.guiState.dev_dir = self.devdirRadioButton.isChecked()
		self.guiState.latest_dir = self.latestRadioButton.isChecked()

		self.guiState.set_what()
		self.setButtonsEnabled()
		self.toolbarStateChanged.emit()

	def _stepSelected(self, idx):
		if idx==0:
			qth.setValueBlocked(self.assetRootRadioButton, True)
		else:
			qth.setValueBlocked(self.stepdirRadioButton, True)
		self.selectionChanged()

	def setButtonsEnabled(self):
		for widget in (
			self.stepRootRadioButton,
			self.devdirRadioButton,
			self.latestRadioButton
		):
			widget.setEnabled(not self.guiState.asset_root)
		if self.guiState.asset_root:
			qth.setValueBlocked(self.stepCombo, 0)

	def set_button_visibility(self, *x, **xx):
		pass

	def _setCheckedStateWithCompatibilityFix2024(self, *x, **xx):
		qshot.RAISE_HELL('This not supposed to be reached')

	def setCheckState(self, *x, **xx):
		qshot.RAISE_HELL('This not supposded to be reached')
