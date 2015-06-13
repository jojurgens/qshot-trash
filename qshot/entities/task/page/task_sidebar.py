# -*- coding: utf-8 -*-
"""
SELECT projectname FROM task WHERE `status` IN ('ip','rev','apr','cmpt') AND link_type='Shot' GROUP BY projectname
SELECT COUNT(id), projectname FROM task WHERE `status` IN ('ip','rev','apr','cmpt') AND link_type='Shot' GROUP BY projectname
"""

import os, sys, time
import datetime as dt
import itertools
import pprint
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------
import qshot._config as CONFIG
RELOAD = False#CONFIG.IS_DEV
if RELOAD:
	print 'RELOADING TASK_SIDEBAR'
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot.loggers as loggers
import qshot.icons2 as qicons
from qshot.qt.widgets.separator import Separator
from qshot import odict
import qshot.config_tasks as config_tasks
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.entities.task.page.task_sidebar_box as task_sidebar_box
import qshot.entities.task.page.task_sidebar_scratch as task_sidebar_scratch
import qshot.ui.sidebar_task_date_ui as sidebar_task_date_ui
from qshot.entities.task.page import kUSERS, kPROJECTS

import os
MYTASKS_ONLY = True


_BLUE_BUTTON_CSS = """
		QPushButton {
		    padding: 7px;
		    font-weight: bold;
		    background: #4479BA;
		    color: #FFF;
		    border: solid 1px #20538D;
		    border-radius: 4px;
		 }
		QPushButton::hover {
		    background: orange;
		    color: black;
		 }
		QPushButton::checked {
		    background: #4479BA;
		    color: white;
		 }"""

class _GuiMixin(object):
	"""Gui building related methods - just to make the main SideBar class cleaner"""

class SideBar(sidebar.SideBar):
	page_type = 'Task'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Task)')


	def build(self):
		super(SideBar, self).build()
		self._fillBoxesAfterBuild()

	def _fillBoxesAfterBuild(self):
		#filters = self.get_filters('TaskSideBar.build')
		saved_gui_values = self._getSavedGuiSettings()
		if saved_gui_values:
			saved_gui_values = dict((str(k),v) for k,v in saved_gui_values.items()) # probably redundant
			#if not saved_gui_values['status'] and saved_gui_values['initial_load_status_hack']
			saved_gui_values['saved_gui_values'] = True
			saved_gui_values.pop('dates', None)
			for k, box in self.boxes.items():
				if k == 'dates':
					coerce
				if isinstance(box, task_sidebar_box.TaskFilterBox):
					self._debug("call load on box '%s'" % k)

					# Load the box contents. Note that we're passing previously
					# saved gui_values, not the result of self.get_gui_values(),
					# since not all boxes have loaded yet.
					box.load(saved_gui_values)
					if k=='project2':
						k = 'project'
					if k=='status2':
						k = 'status'
					#if k == 'step_shot':
					#print '#x', k, saved_gui_values[k]
					box.select_rows(saved_gui_values[k], shitfuckbangbanana=k)
					if saved_gui_values[k]:
						self._showAccordionClearButton(k, True)

					self._debug("finished load on box '%s'" % k)

		else:
			gui_values = self.get_gui_values()
			self._debug('using gui values')

			for k, box in self.boxes.items():
				if isinstance(box, task_sidebar_box.TaskFilterBox):
					self._debug("call load on box '%s'" % k)
					box.load(gui_values)
					self._debug("finished load on box '%s'" % k)
		self._set_box_height('build')
		self._debug('task-SideBar.build done')


	def add_items(self):
		self._debug2('')
		self.boxes = odict()
		self.accordion_items = {}
		self.loading = False

		settings = self.get_saved_settings()
		collapse = settings.get('collapse',{})

		boxes = odict()
		boxes.project2   = ('project2',  'Projects',     None, collapse.get('project2'))
		boxes.users      = (kUSERS,      'Assignees',     200, collapse.get('users'))
		boxes.status2    = ('status2',   'Status',       None, collapse.get('status2'))
		boxes.date       = ('date',      'Date',         None, collapse.get('date'))
		boxes.step_asset = ('step_asset','Asset Steps',  None, collapse.get('step_asset'))
		boxes.step_shot  = ('step_shot', 'Shot Steps',   None, collapse.get('step_shot'))

		box_order = settings.get('box_order', boxes.keys())

		for code in box_order:
			code, title, height, collapse  = boxes[code]
			self._addBox(code, title, height, collapse)

		self._addCheckBoxes()
		self.accordions['date'].setCollapsed(True)

		for acc in self.accordions.values():
			acc.setMinimumWidth(210)
			acc.setMaximumWidth(210)


	def _addBox(self, code, label, height=None, collapsed=False):
		if code=='project2':
			self.boxes[code] = ProjectBox(self, 'project')

		if code == kUSERS:
			self.boxes[code] = UserBox(self, kUSERS, None, height)
		elif code == 'notes':
			self.boxes[code] = NoteFilters(self)
		elif code=='date':
			self.boxes[code] = DateBox(self)
		elif code=='status2':
			self.boxes[code] = StatusBox2(self, 'status2')
		elif code.startswith('step'):
			self.boxes[code] = StepBox2(self, code)

		BOX = self.boxes[code]
		self.accordions[code] = \
			self.accordion_widget.addItem(code, label, BOX, collapsed)

		# signals
		if isinstance(BOX, task_sidebar_box.TaskFilterBox)\
		     or code=='date':
			BOX.signal_boxfilters2_changed.connect(self.FILTERS_CHANGED)
			BOX.signal_box_is_dirty.connect(
				lambda dirty: self._showAccordionClearButton(self.accordions[code], dirty))
			self.accordions[code].clear_selection.connect(BOX.clear_selection)
			self.accordions[code].clear_selection.connect(self._set_box_height)

			if code=='status2':
				def load_statuses2():
					gui_values = self.get_gui_values()
					BOX.load(gui_values)
					self._set_box_height()

					# move this somewhere else: Reload grid if NO statuses already
					# selected in box
					if not self.boxes['status2'].get_selected_text():
						self.FILTERS_CHANGED('load_statuses2', True)

				BOX.signal_show_work_steps.connect(load_statuses2)
				self.accordions[code].clear_selection.connect(self._set_box_height)

		elif code != 'notes':
			self.accordions[code].clear_selection.connect(BOX.listWidget.clearSelection)
			BOX.listWidget.signal_selection_changed.connect(self.FILTERS_CHANGED)


	def _setupBoxSignals(self):
		# nulls the original SideBar method, which normally adds
		# signal_box_changed_2015, accordion.clear_selection
		pass

	def _addCheckBoxes(self):
		self._debug2('')
		def set_debug_printing(state):
			self._debug_printing = state
			for box in self.boxes.values():
				box._debug_printing = state

		debug_printing = QtGui.QCheckBox('Debug printing')
		debug_printing.clicked[bool].connect(set_debug_printing)
		self.mainLayout.addWidget(debug_printing)

		self.clear_filters_button = QtGui.QPushButton('Clear Filters')
		self.clear_filters_button.setStyleSheet(_BLUE_BUTTON_CSS)
		self.clear_filters_button.clicked.connect(self.clearFilters)
		self.clear_filters_button.hide()

		cleaButtonLayout = QtGui.QVBoxLayout()
		cleaButtonLayout.setContentsMargins(20,10,40,20)
		cleaButtonLayout.addWidget(self.clear_filters_button)
		self.mainLayout.addLayout(cleaButtonLayout)

		saved_settings = self.config_page['config_global']['pages']['Task'].get('filters',{})
		saved_settings = saved_settings or {}
		self.show_what = ShowWhatBoxes(self, self.accordions,
		                               self.boxes,
		                               self.FILTERS_CHANGED,
		                               self._set_box_height,
		                               saved_settings)
		self.mainLayout.insertWidget(0, self.show_what)

	def __filters(): pass

	def FILTERS_CHANGED(self, called_from='', resize_boxes_after_load=False):#, changed_what):
		self._debug('called_from:'+called_from)

		# set self.loading to True, to avoid multiple loads. Use a timer to
		# reset this, in case something goes wrong
		if self.loading:
			return
		self.loading = True
		def self_loading_false():
			self.loading = False
		QtCore.QTimer.singleShot(1000, self_loading_false)

		gui_values = self.get_gui_values(True)
		filters = self.get_filters('TaskSideBar.FILTERS_CHANGED')

		self._setClearButtonVisibility(filters)

		if self._debug_printing:
			print '\n' + ('='*80)
			print pprint.pformat(filters)

		# Emit sidebar_filters_changed. This initiates main grid loading
		self._emit_filters_changed()

		# update the filter boxes
		self._loadFilterBoxes(called_from, gui_values)

		self.loading = False
		if resize_boxes_after_load:
			self._set_box_height()


	def get_filters(self, called_from='?', **gui_values):
		filters = self.get_standard_filters(called_from)
		if filters.pop('custom_search_filter', None):
			return filters
		if not isinstance(called_from, basestring):
			raise TypeError('called_from')
		self._info('%s-SideBar.get_filters() - called from: %s' \
		             % (self.config_page['page_type'], called_from))

		filters = self.get_standard_filters()
		if filters.pop('custom_search_filter', None):
			return filters

		filth = task_sidebar_box.get_filters(self, called_from, **gui_values)
		return filth

	def get_gui_values(self, prnt=False):
		self._debug2('')
		return task_sidebar_box.get_gui_values(self)


	def has_filters(self):
		self._debug('')
		return self.get_filters('has_filters') != {}

	def __gui_stuff(): pass


	def _loadFilterBoxes(self, called_from, gui_values):
		"""Update contents of filterboxes after selection has been changed in one
		of them. This will update all boxes *except* the one that was changed."""
		# MEGA TODO: Use thread
		tm = time.time()
		for k in self.boxes.keys():
			if getattr(self, '_BUILDING', False):
				return
			if isinstance(self.boxes[k], task_sidebar_box.TaskFilterBox)\
			   and not self.accordions[k].isCollapsed()\
			   and called_from != k:
				self.boxes[k].load(gui_values)
		print 'Refresh filterboxes:', round(time.time()-tm, 3)


	def clearFilters(self, *x):
		self._debug('')
		for name, box in self.boxes.items():
			box.clear_selection(blockSignals=True)
		self.SEARCH_FIELD_UGLY_HACK.blockSignals(True)
		self.SEARCH_FIELD_UGLY_HACK.setText('')
		self._on_searchField_textChanged('', set_clear_filters_button=False)
		self.SEARCH_FIELD_UGLY_HACK.blockSignals(False)

		self.FILTERS_CHANGED('clearFilters', True)


	def _on_searchField_textChanged(self, text, set_clear_filters_button=True):
		self._debug('')
		lineEdit = self.SEARCH_FIELD_UGLY_HACK
		tx, bg, br = '33', '155', '25'
		tx, bg, br = '240', '55', '150'
		if text:
			if set_clear_filters_button:
				self._setClearButtonVisibility(force_on=True)
		else:
			if set_clear_filters_button:
				self._setClearButtonVisibility()


	def _STUPID_method__move_this(self):
		self.SEARCH_FIELD_UGLY_HACK.textChanged.connect(
		    lambda text: self._on_searchField_textChanged(text))


	def _save_gui_settings_on_close_balooba_haha(self):
		self._debug('')
		gui_values = self.get_gui_values(self)

		# Only save selected projects; get_gui_values() will return *all* projects
		# in list if nothing is selected
		gui_values['project'] = self.boxes['project2'].get_selected_text()
		return gui_values


	def _getSavedGuiSettings(self):
		self._debug('')
		return self.config_page['config_global']['pages']['Task'].get('filters')

	def _setClearButtonVisibility(self, filters=None, force_on=False):
		self._debug('')
		if force_on:
			self.clear_filters_button.show()
			return
		filters = filters or self.get_filters('_setClearButtonVisibility')
		user_limit = False
		if filters['users'] and not filters['my_tasks']:
			user_limit = True
		if filters['default_projects']\
		   and not user_limit\
		   and not filters['asset_steps']\
		   and not filters['dates']\
		   and not filters['status']\
		   and not filters['status']\
		   and not filters['text_search']\
		   and not filters['step_asset']:
			self.clear_filters_button.hide()
		else:
			self.clear_filters_button.show()


	def _showAccordionClearButton(self, accordion, state):
		self._debug2('')
		if isinstance(accordion, basestring):
			if accordion=='project':
				accordion = 'project2'
			if accordion=='status':
				accordion = 'status2'
			accordion = self.accordions[accordion]
		if accordion.showClearButton() != state:
			accordion.setShowClearButton(state)
			accordion.repaint()



class ShowWhatBoxes(QtGui.QFrame):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.ShowWhatBoxes')

	def __init__(self, parent, accordions, boxes, FILTERS_CHANGED, SET_BOX_HEIGHT, saved_settings):
		self._debug('')
		super(ShowWhatBoxes, self).__init__(parent)
		self.DICT = self.__dict__
		self.setMaximumWidth(210)
		self.accordions = accordions
		self.boxes = boxes
		self.FILTERS_CHANGED = FILTERS_CHANGED
		self.SET_BOX_HEIGHT = SET_BOX_HEIGHT

		hbox = QtGui.QHBoxLayout()
		self.label = QtGui.QLabel('Show:')
		self.label.setMaximumWidth(50)
		hbox.addWidget(self.label)

		self.buttonGroup = QtGui.QButtonGroup(self)
		for (code, label, width) in [
	        ('show_all', 'All', 40),
	        ('show_asset', 'Assets', 60),
	        ('show_shot', 'Shots', 50)]:
			rb = QtGui.QRadioButton(label)
			if label=='All' and CONFIG.IS_DEV:
				rb.setToolTip('#49848')
			rb.setMaximumWidth(width)
			setattr(self, code, rb)
			rb.clicked[bool].connect(lambda *x: self.FILTERS_CHANGED(resize_boxes_after_load=True))
			rb.clicked.connect(self.set_highlights)
			hbox.addWidget(rb)
			self.buttonGroup.addButton(rb)
		self.set_show_type(saved_settings)

		self.show_my_tasks = QtGui.QCheckBox('Show My Tasks Only')
		self.set_my_tasks_only(saved_settings)
		self.show_my_tasks.clicked[bool].connect(self.on_toggle_show_my_tasks)
		self.show_my_tasks.clicked.connect(self.set_highlights)

##		self.clear_filters_button = QtGui.QPushButton('Clear Filters')
##		self.clear_filters_button.setStyleSheet(_BLUE_BUTTON_CSS)
##		self.clear_filters_button.setEnabled(False)
##		#self.clear_filters_button.clicked.connect(self.clearFilters)
##		#self.clear_filters_button.hide()


		layout = QtGui.QVBoxLayout()
		self.setLayout(layout)

		layout.addLayout(hbox)
		layout.addWidget(self.show_my_tasks)
		#layout.addWidget(self.clear_filters_button)
		self.set_highlights()


	def set_show_type(self, gui_values, blockSignals=True):
		self._debug('')
		self.show_asset.blockSignals(blockSignals)
		self.show_shot.blockSignals(blockSignals)
		self.show_all.blockSignals(blockSignals)

		if gui_values.get('asset_only'):
			self.show_asset.setChecked(True)
		elif gui_values.get('shot_only'):
			self.show_shot.setChecked(True)
		else:
			self.show_all.setChecked(True)

		self.show_asset.blockSignals(False)
		self.show_shot.blockSignals(False)
		self.show_all.blockSignals(False)


	def set_my_tasks_only(self, gui_values, blockSignals=True):
		self._debug('')
		self.show_my_tasks.blockSignals(blockSignals)
		self.show_my_tasks.setChecked(gui_values.get('my_tasks') is not False)
		if gui_values.get('my_tasks') is False:
			self.on_toggle_show_my_tasks(False, blockSignals=True)
		self.show_my_tasks.blockSignals(False)


	def on_toggle_show_my_tasks(self, state, blockSignals=False):
		self._debug('')
		acc = self.accordions[kUSERS]
		self.accordions[kUSERS].setCollapsed(state)
		self.accordions[kUSERS].setDisabled(state)
		self.boxes[kUSERS].setDisabled(state)
		if state:
			self.boxes[kUSERS].setToolTip('This box is disabled while <i>Show My Tasks Only</i> is on')
			self.accordions[kUSERS].setToolTip('This box is disabled while <i>Show My Tasks Only</i> is on')
		else:
			self.boxes[kUSERS].setToolTip('')
			self.accordions[kUSERS].setToolTip('')
		if not blockSignals:
			self.FILTERS_CHANGED('show_my_tasks',
			                     resize_boxes_after_load=True)

	def set_highlights(self, *x):
		self._debug('')
		default_color = QtGui.QColor(200,200,200)
		highlight_color = QtGui.QColor(103,170,255)

		p = self.show_asset.palette()
		p.setColor(QtGui.QPalette.Active, QtGui.QPalette.WindowText,
	               [default_color, highlight_color][self.show_asset.isChecked()])
		self.show_asset.setPalette(p)

		p = self.show_shot.palette()
		p.setColor(QtGui.QPalette.Active, QtGui.QPalette.WindowText,
	               [default_color, highlight_color][self.show_shot.isChecked()])
		self.show_shot.setPalette(p)

		self.show_my_tasks.setStyleSheet(['','color:rgb(103,170,255)'][self.show_my_tasks.isChecked()])
		#self.show_shot.setStyleSheet(['','color:blue'][self.show_shot.isChecked()])



class StatusBox2(task_sidebar_box.TaskFilterBox):
	signal_show_work_steps = QtCore.pyqtSignal()
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.StatusBox2')

##	def __init__(self, *args, **kwargs):
##		self._debug('')
##		super(StatusBox2, self).__init__(*args, **kwargs)

	def build(self):
		self._debug('')
		super(StatusBox2, self).build()
		self.work_only = QtGui.QCheckBox('Show Work Statuses Only')
		self.work_only.setChecked(True)
		self.work_only.clicked[bool].connect(
			lambda: self.signal_show_work_steps.emit())
		self.mainLayout.addWidget(self.work_only)


	def _load_data_in_grid(self):
		# sort status by weight
		self._debug('')
		self.records = sorted(self.records, key=lambda x: x['weight'])
		for rec in self.records:
			rec['code'] = 'SORTHACK:%02d-%s' % (rec['weight'], rec['code'])

		super(StatusBox2, self)._load_data_in_grid()

class UserBox(task_sidebar_box.TaskFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.UserBox')

class ProjectBox(task_sidebar_box.TaskFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.ProjectBox')

	def load(self, gui_values):
		super(ProjectBox, self).load(gui_values)



class StepBox2(task_sidebar_box.TaskFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.StepBox2')


class DateBox(QtGui.QWidget):
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	signal_boxfilters2_changed = QtCore.pyqtSignal()
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.DateBox')

	def __init__(self, parent):
		super(DateBox, self).__init__(parent)
		self.gui = sidebar_task_date_ui.Ui_Form()
		self.gui.setupUi(self)

		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)

		self.gui.verticalLayout_2.insertWidget(1, Separator())
		self.gui.verticalLayout_2.insertWidget(3, Separator())

		SIGNAL = self.signal_boxfilters2_changed
		for k, v in self.gui.__dict__.items():
			if isinstance(v, QtGui.QRadioButton):
				v.toggled.connect(lambda x: SIGNAL.emit())
		self.gui.comboBox.currentIndexChanged.connect(self._emit_signal)
		self.gui.calendarWidget.selectionChanged.connect(self._emit_signal)
		self.gui.enable_filters.clicked[bool].connect(self._emit_signal)

		self.gui.selectToday.clicked[bool].connect(self.select_today)

	def _emit_signal(self, *x):
		self.signal_box_is_dirty.emit(self.gui.enable_filters.isChecked())
		self.signal_boxfilters2_changed.emit()


	def get_filters(self, called_from='?'):
		if not self.gui.enable_filters.isChecked():
			return {}
		start = self.gui.start.isChecked()
		end   = self.gui.end.isChecked()
		ip    = self.gui.ip.isChecked()

		combo_value = qth.getValue(self.gui.comboBox)
		if combo_value=='':
			qth.setValue(self.gui.comboBox, 'On Selected Date') # hack
			return

		on    = combo_value=='On Selected Date'
		before= combo_value=='Before Selected Date'
		after = combo_value=='After Selected Date'
		custom = ''
		if combo_value not in ('On Selected Date','Before Selected Date','After Selected Date'):
			custom = combo_value

		date   = qth.getValue(self.gui.calendarWidget)
		self.gui.calendarWidget.selectedDate().toPyDate()

		values = {}
		if start or end or ip:
			values['what'] = 'start' if start else ('end' if end else 'ip')
			if on or before or after:
				values['when'] = 'on' if on else ('before' if before else 'after')

			if custom:
				values['custom'] = custom
			else:
				values['date'] = date
		return values


	def select_today(self):
		today = dt.date.today()
		self.gui.calendarWidget.setSelectedDate(
			QtCore.QDate(today.year, today.month, today.day))
		self.gui.enable_filters.setChecked(True)

	def clear_selection(self, blockSignals=True):
		self.gui.enable_filters.blockSignals(blockSignals)
		self.gui.enable_filters.setChecked(False)
		self.gui.enable_filters.blockSignals(False)
		self._emit_signal()




import qshot.entities.note.ui.filterbox_ui as filterbox_ui
##class NoteFilters(QtGui.QWidget):
##	signal_boxfilters_changed = QtCore.pyqtSignal()
##	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.NoteFilters')
##
##	def __init__(self, parent):
##		super(NoteFilters, self).__init__(parent)
##		self.gui = filterbox_ui.Ui_Form()
##		self.gui.setupUi(self)
##
##		layout = QtGui.QHBoxLayout(self)
##		self.setLayout(layout)
##
##	def clear_selection(self, blockSignals):
##		pass


def _demo(sidebar_class, **kwargs):
	from qshot.qt.window import MainWindow
	import qshot.gui.main
	settings = qshot.gui.main.Config(None)
	from qshot.gui.widgets.searchField import SearchField

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent=None):
			super(Demo, self).__init__(parent)
			self.resize(260, 900)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			self.sidebar = sidebar_class(self,
			                        config_page={'projectname':
			                                     'test', 'name':'kkdkdk',
			                                     'config_global': settings,
			                                     'page_type':'dkdkdkd'})
			widget.setLayout(self.sidebar.mainLayout)
			self.sidebar.mainLayout.insertWidget(0, QtGui.QPushButton(''))

			self.sidebar.SEARCH_FIELD_UGLY_HACK = SearchField(self.sidebar)
			self.sidebar.mainLayout.insertWidget(1, QtGui.QPushButton(''))

			bookmark1 = QtGui.QPushButton('Bookmark 1')
			bookmark2 = QtGui.QPushButton('Bookmark 1')
			bookmark1.clicked.connect(lambda: self.set_bookmark(1))
			bookmark2.clicked.connect(lambda: self.set_bookmark(2))
			self.sidebar.mainLayout.addWidget(bookmark1)
			self.sidebar.mainLayout.addWidget(bookmark2)


		def sequence_selected(self, selected):
			print 'sequence_selected', map(str, selected)

		def showEvent(self, event):
			super(Demo, self).showEvent(event)
			self.resize(260, 794)
			self.move(22,22)

		def set_bookmark(self, x):
			bookmarks = {
			    1: {u'asset_only': False,
			        u'dates': {},
			        u'default_projects': False,
			        u'my_tasks': False,
			        u'project': [u'rulletrappen'],
			        u'shot_only': True,
			        u'status': [u'rev'],
			        u'step_asset': [],
			        u'step_shot': [],
			        u'text_search': u'',
			        u'users': [u'Lucas'],
			        u'work_only': True},
			    }
			self.sidebar.set_saved_filters(bookmarks[1])

	Demo.launch(dark=True)

if __name__ == '__main__':
	_demo(SideBar)