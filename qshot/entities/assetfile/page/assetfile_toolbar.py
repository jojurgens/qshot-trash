from qshot.qt import QtCore, QtGui, Qt
import qshot
from qshot import constants as c
import qshot.icons2 as qicons
import qshot.qt.spyder.icon_manager as ima
import qshot.gui.widgets.statusCombo as cbCombo
from qshot.qt.widgets.misc import FlatHoverButt
import qshot.lib.helpers as h
import qshot.gui.widgets as widgets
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
		if self.config_page['is_subtab']:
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

		self._add_entity_type_combo()

		self.filterWidget = QtGui.QWidget(self)
		self.filterLayout = QtGui.QHBoxLayout(self.filterWidget)
		self.filterWidget.setContentsMargins(0,0,0,0)

		# SubTab toolbar seems to be broken
		##if self.config_page['is_subtab']:
		##	self.filterWidget.setDisabled(True)
		self.mainLayout.addWidget(self.filterWidget)

			# deprecated type combo
		self._add_step_combo()
		self._add_status_combo()
		self._add_tags_combo()
		self._add_date_search()
		self._add_text_search()

		self.filterLayout.addWidget(self.seqShotFrame)

		self.filterLayout.addWidget(QtGui.QLabel('   '))
		self.filterLayout.addWidget(self.date_added_checkbox)
		self.filterLayout.addWidget(self.date_added_edit)
			"""
			self._add_type_combo() # no longer in use, but just hide it for now
			self._l_type.hide()
			self.filter_type.hide()
			"""
			##self._add_seq_shot_combos()

		self.filterLayout.addWidget(QtGui.QLabel('   '))
		self.filterLayout.addWidget(self.text_search_path)

		self._on_link_type_changed('')

	def _add_entity_type_combo(self):
		if not self.config_page['is_subtab']:
			self.link_type = QtGui.QComboBox(self)
			self.link_type.addItem('Project')
			self.link_type.addItem('Asset')
			self.link_type.addItem('Sequence')
			self.link_type.addItem('Shot')
			self.link_type.addItem('All')
			self.link_type.setCurrentIndex(1)
			self.link_type.currentIndexChanged.connect(self._emit_filters_changed)
			self.link_type.currentIndexChanged[str].connect(self._on_link_type_changed)
			self.mainLayout.addWidget(self.link_type)
			self.mainLayout.addWidget(QtGui.QLabel('   '))

	# deprecated type combo
	"""
	def _add_type_combo(self):
		self._l_type = QtGui.QLabel('  Type:  ')
		self.filterLayout.addWidget(self._l_type)
		self.filter_type = assetfile_types.TypeCombo(self,
		                            select_items=self.saved_settings.get('type'))
		self._setupCombo('  Type:  ', self.status_combo, setMinimumWidth=100)
		#self.filter_type.setMinimumWidth(100)
		#self.filter_type.view().setMinimumWidth(100)
		#self.filter_type.view().setMinimumHeight(100)
		#self.filter_type.signal_combo_changed.connect(self._emit_filters_changed)
		#self.filterLayout.addWidget(self.filter_type)
	"""

	def _add_status_combo(self):
		self._l_status = QtGui.QLabel('  Status:  ')
		self.filterLayout.addWidget(self._l_status)
		statuses = config_tasks.GALLERY_STATUSES.statuses()
		objName = self.objectName()+'/GalleryStatusCombo'
		self.status_combo = GalleryStatusCombo(self, statuses, objectName2018=objName)
		def setComboWidth():
			c = self.status_combo
			values = c.getCheckedData()
			width = len(values) * 20
			if width < 50:
				width = 50
			c.setFixedWidth(width)

		self.status_combo.finishedEditing.connect(setComboWidth)
		self.status_combo.finishedEditing.connect(self._emit_filters_changed)
		self.status_combo.setFixedWidth(50)
		self.status_combo.view().setMinimumWidth(100)
		self.status_combo.view().setMinimumHeight(100)
		self.filterLayout.addWidget(self.status_combo)

	def _add_step_combo(self):
		self._l_step = QtGui.QLabel('  Step:  ')
		self.filterLayout.addWidget(self._l_step)

		statuses = config_tasks.GALLERY_STATUSES.statuses()
		self.step_combo = GalleryStepCombo(self, statuses)
		self.filterLayout.addWidget(self.step_combo)
		def setComboWidth():
			c = self.status_combo
			values = c.getCheckedData()
			width = len(values) * 20
			if width < 50:
				width = 50
			c.setFixedWidth(width)

		self.step_combo.finishedEditing.connect(setComboWidth)
		self.step_combo.finishedEditing.connect(self._emit_filters_changed)
		self.step_combo.setFixedWidth(50)
		self.step_combo.view().setMinimumWidth(130)
		self.step_combo.view().setMinimumHeight(150)

		#self.status_combo2.finishedEditing.connect(self._emit_filters_changed)

	def _add_tags_combo(self):
		self.filterLayout.addWidget(QtGui.QLabel('  Tags:  '))
		self.tagCombo = HackyPlayListCombo(self, self.config_page['project'])
		self.tagCombo.currentIndexChanged.connect(self._emit_filters_changed)
		self.filterLayout.addWidget(self.tagCombo)

		# @dkdl392 - Refresh combo after edit
		self.app18.register_widget('tagListWidget', self.tagCombo)
		#def setComboWidth():
		#	c = self.tagCombo
		#	values = c.getCheckedData()
		#	width = len(values) * 20
		#	if width < 50:
		#		width = 50
		#	c.setFixedWidth(width)

	# deprecated seq/shot combo
	"""
	def _add_seq_shot_combos(self):
		# SEQ/SHOT
		#if not self.config_page['is_subtab']:
		# cant hide widgets in QToolBar, so put them inside a frame in order
		# to make them hideable
		self.seqShotFrame = QtGui.QFrame(self)
		self.seqShotFrame.setContentsMargins(0,0,0,0)

		layout = QtGui.QHBoxLayout(self.seqShotFrame)
		layout.setContentsMargins(0,0,0,0)

		self.sequence_label = QtGui.QLabel('    Seqs:')
		self.sequence_combo = self._build_entity_combo('Sequence')
		self.sequence_combo.currentIndexChanged.connect(self._emit_filters_changed)

		self.shot_label = QtGui.QLabel('  Shots:')
		self.shot_combo = self._build_entity_combo('Shot')

		# LATEST VERSION ONLY
		self.show_latest_version = QtGui.QCheckBox('Latest Only')
		self.show_latest_version.setToolTip('Only show the most recent version for each shot')
		self.show_latest_version.setStatusTip('Only show the most recent version for each shot')
		self.show_latest_version.clicked.connect(self._emit_filters_changed)

		##for widget in (self.sequence_label, self.sequence_combo,
	    ##           self.shot_label, self.shot_combo, self.show_latest_version):
		##	layout.addWidget(widget)
		##	widget.hide()
		self.mainLayout.addWidget(self.seqShotFrame)
	"""

	def _add_date_search(self):
		self.date_added_checkbox = QtGui.QCheckBox('')
		self.date_added_edit = DateEdit(self, self.date_added_checkbox)
		self.date_added_checkbox.clicked.connect(self._emit_filters_changed)
		self.date_added_edit.dateChanged.connect(self._emit_filters_changed)
		self.date_added_checkbox.setToolTip('Date Added')
		self.date_added_checkbox.setStatusTip('Date Added')
		self.date_added_edit.setToolTip('Date Added')
		self.date_added_edit.setStatusTip('Date Added')

	def _add_text_search(self):
		self.text_search_path = FunkyLineEdit(self)
		self.text_search_path.funkyTextEditDone.connect(self._emit_filters_changed)
		self.text_search_path.setMaximumWidth(150)
		self.text_search_path.setEnabled(True) # huh?
		self.text_search_path.setPlaceholderText('File Path')

	def _build_entity_combo(self, entity_type):
		if entity_type=='Sequence':
			# won't have project id if this is actually project page - doesnt matter
			combo = SequenceCombo(self, self.config_page['project'].get('id'))
		else:
			combo = QtGui.QComboBox(self)
		#combo.addItem('')
		if entity_type=='Sequence':
			combo.setMinimumWidth(63)
			combo.setMaximumWidth(63)
			combo.view().setMinimumWidth(200)
		else:
			combo.setMinimumWidth(100)
			combo.setMaximumWidth(100)

##		#import qshot.api.cache as api_cache
##		def fill_combo(entities):
##			for i, e in enumerate(entities):
####				if e['entity_type'] == 'Sequence':
####					raise Exception('
####					combo.addItem('%s - %s' % (e['code'], e['title']))
####				else:
##				combo.addItem(e['code'])
##
##		thread = api_cache.ApiCacheThread(self, entity_type,
##	                                      self.config_page['project']['id'])
##		thread.found_entities.connect(fill_combo)
##		thread.start()

		return combo

	def getGalleryToolbarFilters(self, caller='?'):
		filters = {}
		# deprecated type combo
		"""
		if hasattr(self, 'filter_type'): # deprecated
			type = self.filter_type.get_value()
			if type:
				type = type['name']
				filters['type'] = type.split(' ')

			if hasattr(self.filter_type, 'ugly_hack_oh_no'): # huh?
				filters['type'] = self.filter_type.ugly_hack_oh_no
				del(self.filter_type.ugly_hack_oh_no)
		"""

		##steps = self.step_combo.getCheckedData()
		steps = self.step_combo.currentText()
		if steps:
			#steps = [x['code'] for x in steps]
			steps = [steps]

		date_added = None
		if self.date_added_checkbox.isChecked():
			date_added = self.date_added_edit.date().toPyDate()

		filters = {
		    'type':       type,
			'path':       self.text_search_path.text(),
		    'date_added': date_added,
		    'step': steps,
		    'tagstr': self.tagCombo.currentText(),
		    #'hot_id': date_added,
			#'version':    '',
		    'status':    status
		}
		if hasattr(self, 'sequence_combo'):
			seq = self.sequence_combo.currentText()
			if seq:
				filters['shot_id'] = self.sequence_combo._shot_ids[seq]

		if self.config_page['is_subtab']:
			filters['link_type'] = self.config_page['page_type']
		# deprecated seq/shot combo
		"""
		if hasattr(self, 'sequence_combo') and self.sequence_combo.currentText():
			filters['shot_id'] = self.sequence_combo._shot_ids[seq]
		filters['version'] = self.filter_version.currentText()
		"""
		else:
			filters['link_type'] = self.link_type.currentText()
		return filters


	def _emit_filters_changed(self, *x):
		self._log.debug('')
		self.signal_assetfile_filters_changed.emit()

	def _linkTypeChanged(self, entity_type):
		"""Update seq/shot combos etc. Currently disabled - keep this for a while
		in case we reimplement those widgets..."""
		pass
		# deprecated seq/shot combo, latest version checkbox
		"""
		# Silly: Page._toggleLinkTypeHack and Toolbar._linkTypeChanged does similar things
		if not self.config_page['is_subtab']:
			for c in self.filterWidget.children():
				if hasattr(c, 'setVisible'):
					c.setVisible(entity_type!='Asset')

			self.sequence_label.setVisible(entity_type=='Shot')
			self.sequence_combo.setVisible(entity_type=='Shot')
			self.show_latest_version.setVisible(entity_type=='Shot')
		else:
			daddy = self.parent().parent()
			daddy_page = daddy.HACKSHIT_EntityTabWidget_Page
			if daddy_page.page_type=='Shot':
				self.show_latest_version.show()
			else:
				self.show_latest_version.hide()
		self.step_combo.populate(entity_type, self.config_page['projectname'])

	def save_settings(self):
		filters = self.getGalleryToolbarFilters('save_settings')
		filters['date_checkbox'] = self.date_added_checkbox.isChecked()
			# deprecated seq/shot combo, latest version checkbox
			##filters['show_latest_version'] = self.show_latest_version.isChecked()

			# deprecated type combo
			##filters['type'] = self.filter_type.get_value()
			##if filters['type']:
			##	filters['type'] = filters['type']['name']

		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._WIDGET_NAME, filters)

	def apply_settings(self):
		settings = self.saved_settings
		if not settings:
			return
		# deprecated seq/shot combo, latest version checkbox
		##if hasattr(self, 'show_latest_version') and settings.get('show_latest_version'):
		##	qth.setValue(self.show_latest_version, True, True)

		if self._pageIsSubtab():
			# deprecated seq/shot combo, latest version checkbox
			##if settings.get('link_type')=='Shot':
			##	self.show_latest_version.show()

		import qshot.qt.qthelpers as qth
		if settings.get('link_type') and hasattr(self, 'link_type'):
			qth.setValue(self.link_type, settings['link_type'], True)
		if settings.get('status'):
			self.status_combo._setCheckboxComboValues(settings['status'], True)

		self.text_search_path.setValue(settings.get('path',''), blockSignals=True)
####		if settings['type']:
####			qth.setValue(self.filter_type, settings['type'])
####		if settings['status']:
####			qth.setValue(self.status_combo, settings['status'], True)
		if settings.get('date_checkbox'):
			qth.setValue(self.date_added_checkbox, True, True)
			qth.setValue(self.date_added_edit, settings['date_added'], True)
			self.date_added_edit.setEnabled(True)

		if settings.get('link_type'):
			self._linkTypeChanged(settings['link_type']) # deprecated seq/shot combo, latest version checkbox
##
##		qth.setValue(self.text_search_path, settings['path'], True)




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

# deprecated seq/shot combo, latest version checkbox
'''
class SequenceCombo(QtGui.QComboBox):
	def __init__(self, parent, project_id):
		super(SequenceCombo, self).__init__(parent)
		self._sequence_names = None
		self._shot_ids = None
		self._project_id = project_id

	def mousePressEvent(self, *x):
		if not self._sequence_names:
			self.setCursor(Qt.BusyCursor)
			self._sequence_names, self._shot_ids = _knutsen_shots_w_gallery(self._project_id)
			self.addItem('')
			for q in self._sequence_names:
				self.addItem(q)
			self.view().setMinimumHeight(len(self._sequence_names*14))
			self.setCursor(Qt.ArrowCursor)
		super(SequenceCombo, self).mousePressEvent(*x)

def _knutsen_shots_w_gallery(project_id):
	import time
	from qshot.sql.helpers import execute
	tm = time.time()
	query = """\
	SELECT Sequence.id AS "Sequence.id", Sequence.code AS "Sequence.code",
	       Sequence.title AS "Sequence.title", Shot.id AS "Shot.id" FROM Shot
	LEFT OUTER JOIN `Assetfile` ON Assetfile.shot_id=Shot.id
	LEFT OUTER JOIN `Sequence` ON Sequence.id=Shot.sequence_id
	WHERE Assetfile.shot_id IS NOT NULL
	  AND Shot.project_id=%i
	  AND Shot.retired=0 AND Assetfile.retired=0
	GROUP BY Shot.id
	ORDER BY Sequence.code""" % project_id
	result = execute(query)
	print 'Seq query: %s records; %s sec' % (len(result), round(time.time()-tm, 3))
	sequence_names = ['%s - %s' % (q['Sequence.code'], q['Sequence.title']) for q in result]
	sequence_names = sorted(set(sequence_names))
	shot_ids = {}
	for q in result:
		key = '%s - %s' % (q['Sequence.code'], q['Sequence.title'])
		shot_ids.setdefault(key, [])
		shot_ids[key].append(q['Shot.id'])
	return sequence_names, shot_ids

from qshot.gui.widgets.statusCombo import IconCheckBoxCombo
class GalleryStatusCombo(IconCheckBoxCombo):
	def setValues(self, items, blockSignals=False, **kwargs):
		self.fitCombo(items)
		super(GalleryStatusCombo, self)._setCheckboxComboValues(items, blockSignals, **kwargs)

	def fitCombo(self, values):
		#c = self.status_combo
		#values = c.getCheckedData()
		width = len(values) * 20
		if width < 50:
			width = 50
		self.setFixedWidth(width)

class GalleryStepCombo(GalleryStatusCombo):
	def populate(self, entity_type, projectname):
		if entity_type:
			steps = config_tasks.get_steps(entity_type, projectname)
			self._clearCheckableCombo()
			self.DATA = steps
			self._addCheckableComboItems()
		else:
			self._clearCheckableCombo()
			self.DATA = None


class HackyPlayListCombo(QtGui.QComboBox):
	def __init__(self, parent, project):
		super(HackyPlayListCombo, self).__init__(parent)
		self.project = project
		self.setFixedWidth(100)
		self.view().setMinimumWidth(130)
		self.view().setMinimumHeight(150)
		self.loadTags()

	def loadTags(self, tags=None):
		if not tags:
			import qshot.api.requests as requests
			tags = requests._sidebar_get_stuff('Assetfile', 'tagstr',
			                                   self.project['code'])
		self.values = tags

		self.blockSignals(True)
		self.clear()
		self.addItem('')
		for tag in tags:
			self.addItem(tag)
		return tags


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = ToolBar(None,
	                 page_type=qshot.constants.GALLERY,
	                 project='knutsen',
	                 config_page={'is_subtab': False,
	                              'project': {u'code': u'knutsen',
	                                          u'id': 408,
	                                          u'name': u'Knutsen & Ludvigsen',
	                                          u'project_type': u'Feature Film',
	                                          u'status': u'Active'},
	                              'debug': True,
	                              'page_type': qshot.constants.GALLERY})

	def on_filters_changed():
		filters = widget.get_filters()
		for k,v in filters.items():
			if v:
				print k.ljust(12),v
	widget.signal_assetfile_filters_changed.connect(on_filters_changed)

	widget.show()
	qapp.exec_()