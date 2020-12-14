from __future__ import print_function as _print_function

from qshot.qt import QtCore, QtGui, Qt
import qshot
from qshot import constants as c
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.gui.widgets.statusCombo as cbCombo
from qshot.qt.widgets.misc import FlatHoverButt
import qshot.qt.qthelpers as qth
import qshot.lib.helpers as h
import qshot.gui.widgets as widgets
import qshot.qt.widgets.checkBoxCombo
import qshot.gui.widgets.statusCombo
from qshot.qt.widgets.lineEdit2 import FunkyLineEdit
import qshot.qt.qtwidgets2 as qtw2
import qshot.gui.toolbar3 as tb3
import qshot.config.tasks as config_tasks
import qshot.entities.assetfile.page.assetfile_types as assetfile_types
import qshot.loggers2 as loggers


_BUTTON_CSS = """
    QPushButton {border: 1px solid rgb(54,54,54);
                 border-radius: 6px;
                 background-color: rgb(77,77,77);}
     QPushButton:hover {background-color: rgb(99,99,99);}
     QPushButton:pressed {background-color: rgb(99,99,99));}"""

class ToolBar(tb3.ToolBar):
	page_type = qshot.constants.GALLERY
	signal_assetfile_filters_changed = QtCore.pyqtSignal()
	_log = loggers.getLogger(loggers.getLogName(__file__)+'.ToolBar')

	def _addToolBarItems(self):
		self._log.debug('')
		emit = self.signal_command.emit
		isSubTab = self._pageIsSubtab()
		if isSubTab:
			b1 = qtw2.PushButton(self, 'Grab',
			                    fixedSize = (70, 25),
			                    icon = qicons.film.camera_negative.QIcon,
			                    styleSheet = _BUTTON_CSS,
			                    toolTip = 'Create Gallery item from screengrab',
			                    clicked = lambda x: emit(c.GALLERY_SCREENGRAB, {}),
			                    focusPolicy = QtCore.Qt.NoFocus)
			self.screenGrabButton = b1

			b2 = qtw2.PushButton(self, 'Paste',
			                     fixedSize = (70, 25),
			                     icon = ima.icon2('fa.paste'),
			                     styleSheet = _BUTTON_CSS,
			                     toolTip = 'Paste Gallery item',
			                     clicked = lambda x: emit(c.PASTE_IMAGE, {}),
			                     focusPolicy = QtCore.Qt.NoFocus)
			self.pasteButton = b2

			self.mainLayout.addWidget(self.screenGrabButton)
			self.mainLayout.addWidget(self.pasteButton)
			self.mainLayout.addWidget(QtGui.QLabel('  '))

			self.filterWidget = QtGui.QWidget(self)
			self.filterLayout = QtGui.QHBoxLayout(self.filterWidget)
			self.filterWidget.setContentsMargins(0,0,0,0)
			self.mainLayout.addWidget(self.filterWidget)

			with qshot.qt.BlockAppSignals(caller='assetfile_toolbar.ToolBar'):
				self._addStepCombo()
				self._addStatusCombo()
				self._addTagCombo()
				if self.parentPage().page_type in ('SHIT', 'Sequence'):
					self._addSeqShotFilters()
				self._addDateFilters()
				self._add_text_search()
		else:
			self._addLinkTypeCombo()
			##self._linkTypeChanged('') # Not in use at the moment


		if isSubTab:
			self.filterLayout.addWidget(QtGui.QLabel('   '))
			self.filterLayout.addWidget(self.dateAdded_checkbox)
			self.filterLayout.addWidget(self.dateAdded_edit)

			self.filterLayout.addWidget(QtGui.QLabel('   '))
			self.filterLayout.addWidget(self.text_search_path)

	def _addLinkTypeCombo(self):
		"""Switch between entity types on main Gallery page"""
		self.linkTypeCombo = QtGui.QComboBox(self)
		self.linkTypeCombo.addItem('Project')
		self.linkTypeCombo.addItem('Asset')
		self.linkTypeCombo.addItem('Sequence')
		self.linkTypeCombo.addItem('Shot')
		self.linkTypeCombo.addItem('All')
		self.linkTypeCombo.setCurrentIndex(1)
		self.linkTypeCombo.currentIndexChanged.connect(lambda: self._emitFiltersChanged(caller='link_type'))
		##self.linkTypeCombo.currentIndexChanged[str].connect(self._linkTypeChanged) # deprecated seq/shot combo, latest version checkbox
		self.mainLayout.addWidget(self.linkTypeCombo)
		self.mainLayout.addWidget(QtGui.QLabel('   '))

	def _setupCombo(self, objectName, labelText, combo, fixedWidth=None, minimumWidth=None):
		label =  QtGui.QLabel(labelText)
		label.setObjectName(self.objectName()+'/%s_label' % objectName)
		self.filterLayout.addWidget(label)
		self.__dict__['label_%s' % objectName] = label

		combo.setObjectName(self.objectName()+'/%s' % objectName)
		self.filterLayout.addWidget(combo)

		if hasattr(combo, 'finishedEditing'):
			combo.finishedEditing.connect(lambda *x: _setComboWidth(combo))
			combo.finishedEditing.connect(lambda: self._emitFiltersChanged(caller=objectName))
		else:
			combo.currentIndexChanged.connect(lambda: self._emitFiltersChanged(caller=objectName))

		if fixedWidth:
			combo.setFixedWidth(50)
		elif minimumWidth:
			combo.setMinimumWidth(50)
		combo.view().setMinimumWidth(150)
		combo.view().setMinimumHeight(100)
		_setComboWidth(combo)

	def _addStatusCombo(self):
		statuses = config_tasks.GALLERY_STATUSES.statuses()
		self.statusCombo = GalleryStatusCombo(self, statuses)
		self._setupCombo('GalleryStatusCombo', '  Status:  ', self.statusCombo, fixedWidth=50)

	def _addStepCombo(self):
		self.stepCombo = GalleryStepCombo(self)
		self._setupCombo('GalleryStepCombo', '  Step:  ',
		                 self.stepCombo, fixedWidth=50)

		parentPage = self.parentPage()
		self.stepCombo.populate(parentPage.page_type, parentPage.projectname)

	def _addTagCombo(self):
		self.tagCombo = TagCombo(self)
		self._setupCombo('GalleryTagCombo', '  Tags:  ', self.tagCombo, minimumWidth=70)
		self.tagCombo.loadTags(projectname=self.project['code'])
		##self.app18.register_widget('tagListWidget', self.tagCombo)

	def _addSeqShotFilters(self):
		self.seqShotWidget = SeqShotFilters(self)
		self.seqShotWidget.seqShotFiltersChanged.connect(
		    lambda: self._emitFiltersChanged(caller='seqShotFilters'))
		self.filterLayout.addWidget(self.seqShotWidget)

	def _addDateFilters(self):
		self.dateAdded_checkbox = QtGui.QCheckBox('')
		self.dateAdded_edit = DateEdit(self, self.dateAdded_checkbox)
		self.dateAdded_checkbox.clicked.connect(
		    lambda: self._emitFiltersChanged(caller='dateAdded_checkbox'))
		self.dateAdded_edit.dateChanged.connect(
		    lambda: self._emitFiltersChanged(caller='dateAdded_edit'))
		self.dateAdded_checkbox.setToolTip('Date Added')
		self.dateAdded_checkbox.setStatusTip('Date Added')
		self.dateAdded_edit.setToolTip('Date Added')
		self.dateAdded_edit.setStatusTip('Date Added')

	def _add_text_search(self):
		self.text_search_path = FunkyLineEdit(self)
		self.text_search_path.funkyTextEditDone.connect(
		    lambda: self._emitFiltersChanged(caller='text_search_path'))
		self.text_search_path.setMaximumWidth(150)
		self.text_search_path.setEnabled(True) # huh?
		self.text_search_path.setPlaceholderText('File Path')

	def getGalleryToolbarFilters(self, caller='?'):
		filters = {}
		if self._pageIsSubtab():
			filters['status'] = [x['code'] for x in self.statusCombo.getCheckedData()]
			filters['step'] = self.stepCombo.getCheckedData()
			filters['path'] = self.text_search_path.text()
			filters['tagstr'] = self.tagCombo.currentText()
			filters['link_type'] = self.parentPage().page_type

			if self.dateAdded_checkbox.isChecked():
				filters['date_added'] = self.dateAdded_edit.date().toPyDate()
		else:
			filters['link_type'] = self.linkTypeCombo.currentText()

		if hasattr(self, 'seqShotWidget'):
			seqShotFilters = self.seqShotWidget.getSeqShotFilters()
			if seqShotFilters:
				filters.update(seqShotFilters)

		filters2 = dict((k, v) for k, v in filters.items() if v)
		return filters2

	def _emitFiltersChanged(self, caller=''):
		self._log.nag('Gallery Toolbar _emitFiltersChanged - caller: %s' % caller)
		self.signal_assetfile_filters_changed.emit()

	def entitiesLoaded(self, entities):
		if hasattr(self, 'seqShotWidget') and entities and entities[0]['entity_type']=='Sequence':
			self.seqShotWidget.populateShotCombo(entities)

	def save_settings(self):
		filters = self.getGalleryToolbarFilters('save_settings')
		if self._pageIsSubtab():
			filters['date_checkbox'] = self.dateAdded_checkbox.isChecked()

		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._WIDGET_NAME, filters)

	def apply_settings(self):
		settings = self.saved_settings
		if not settings:
			return

		if self._pageIsSubtab():
			if settings.get('status'):
				self.statusCombo._setCheckboxComboValues(settings['status'], True)

			if settings.get('path'):
				self.text_search_path.setValue(settings.get('path',''), blockSignals=True)

			if settings.get('date_checkbox'):
				qth.setValue(self.dateAdded_checkbox, True, True)
				qth.setValue(self.dateAdded_edit, settings['date_added'], True)
				self.dateAdded_edit.setEnabled(True)
		else:
			qth.setValue(self.linkTypeCombo, settings['link_type'], True)


class DateEdit(QtGui.QDateEdit):
	clicked = QtCore.pyqtSignal()

	def __init__(self, parent, checkBox):
		super(DateEdit, self).__init__(parent)
		self.setMinimumSize(QtCore.QSize(88, 0))
		self.setMaximumSize(QtCore.QSize(88, 16777215))
		self.setCalendarPopup(True)
		self.setDate(h.days_in_week(offset=-1)[0])
		self.checkBox = checkBox
		self.setDisabled(True)
		self.checkBox.clicked.connect(self.onCheckBoxCheck)
		self.checkBox.setChecked(False)

	def onCheckBoxCheck(self, *x):
		self.setEnabled(self.checkBox.isChecked())
		if self.checkBox.isChecked():
			self.dateChanged.emit(self.date())

class SeqShotFilters(QtGui.QWidget):
	# Removed a lot of old seq/shot code - last seen in ff51f5dccebf8613cc7a6e171bc5e7aae17701c4
	seqShotFiltersChanged = QtCore.Signal()

	def __init__(self, parent):
		super(SeqShotFilters, self).__init__(parent)
		self._currentSequence = None
		self._shots = None

		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.shotLabel = QtGui.QLabel('  Shots:')
		self.shotCombo = QtGui.QComboBox(self)
		#self.shotCombo.view().setMinimumWidth(120)
		self.shotCombo.currentIndexChanged.connect(self.seqShotFiltersChanged)

		self.mainLayout.addWidget(self.shotLabel)
		self.mainLayout.addWidget(self.shotCombo)

	def populateShotCombo(self, parentEntities):
		if self._currentSequence==parentEntities[0]['id']:
			return
		self._currentSequence = parentEntities[0]['id']

		from qshot.api.cache import SeqShotCache
		shots = SeqShotCache.get(parentEntities[0]['id'])
		self._shots = dict((s['code'].split('_')[-1], s['id']) for s in shots)

		with qshot.qt.BlockAppSignals('SeqShotFilters'):
			self.shotCombo.clear()
			self.shotCombo.addItem('')
			for s in sorted(self._shots):
				self.shotCombo.addItem(s)

	def getSeqShotFilters(self):
		shot = self.shotCombo.currentText()
		if shot:
			return {'shots': self._shots[shot]}

class GalleryStatusCombo(qshot.gui.widgets.statusCombo.IconCheckBoxCombo):
	def setValues(self, items, blockSignals=False, **kwargs):
		super(GalleryStatusCombo, self)._setCheckboxComboValues(items, blockSignals, **kwargs)
		_setComboWidth(self)

class GalleryStepCombo(GalleryStatusCombo):
	def populate(self, entity_type, projectname):
		if entity_type and entity_type!='Project':
			steps = config_tasks.get_steps(entity_type, projectname)
			self._clearCheckableCombo()
			self.DATA = steps
			self._addCheckableComboItems()
		else:
			self._clearCheckableCombo()
			self.DATA = None
		_setComboWidth(self)


##class TagCombo(qshot.qt.widgets.checkBoxCombo.CheckBoxCombo):
class TagCombo(QtGui.QComboBox):
	def loadTags(self, tags=None, projectname=''):
		if not tags:
			import qshot.api.requests as requests
			tags = requests._sidebar_get_stuff('Assetfile', 'tagstr', projectname)
		self.values = tags

		self.blockSignals(True)
		self.clear()
		self.addItem('')
		for tag in tags:
			self.addItem(tag)
			self.blockSignals(False) # Don't forget this, amateur!
		return tags

def _setComboWidth(combo):
	if hasattr(combo, 'getCheckedData'):
		values = combo.getCheckedData()
		width = len(values) * 20
		if width < 50:
			width = 50
		combo.setFixedWidth(width)

def _demo():
	import qshot.constants
	from qshot.core.application import Application
	from qshot.gui.main_config import GuiConfig
	qapp = QtGui.QApplication([])

	# Add various fake crap that the page and toolbar classes expect
	appx = Application(project='knutsen',  id_2018=['QsTest', 'GalleryToolbar'])
	class _FakePage(object):
		fakePage = True
		GUI = None
		HACKSHIT_EntityTab = 'HACKSHIT_EntityTab'
		page_type = 'Sequence'
		projectname = 'knutsen'
		project = {u'code': u'knutsen',
		           u'id': 408,
		           u'name': u'Knutsen & Ludvigsen',
		           u'project_type': u'Feature Film',
		           u'status': u'Active'}
		config_page = {'is_subtab': False,
		               'objectName2018': 'iedw3iqod0w3ie0i2',
		               'has_edit_entity': False,
		               'has_add_entity': False,
		               'has_open_dir': True,
		               'project': project,
		               'debug': True,
		               'page_type': qshot.constants.GALLERY}
	_FakePage.HACKSHIT_EntityTabWidget_Page = _FakePage

	widget = ToolBar(parent=None, APPX=appx, page=_FakePage(),
	                 page_type=qshot.constants.GALLERY,
	                 project=_FakePage.project,
	                 config_page=_FakePage.config_page
	                 )

	def on_filters_changed():
		filters = widget.getGalleryToolbarFilters()
		for k, v in filters.items():
			if v:
				print('%s%s' % (k.ljust(12), v))
	widget.signal_assetfile_filters_changed.connect(on_filters_changed)
	from qshot.qt.style import applyQshotStyle

	applyQshotStyle(widget)
	widget.show()
	qapp.exec_()

if __name__=='__main__':
	_demo()