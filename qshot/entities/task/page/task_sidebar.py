# -*- coding: utf-8 -*-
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
from qshot.qt import QtGui, QtCore, Qt
if __name__=='__main__':
	_qapp = QtGui.QApplication([])

import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot.icons2 as qicons
import qshot.config2.color as colorconf
from qshot import odict
import qshot.gui.pages.sidebar as sidebar
import qshot.entities.task.page.task_sidebar_box as taskbox
import qshot.entities.task.page.task_sidebar_load as sb_load
from qshot.entities.task.page import BOXNAMES

import qshot.loggers as loggers
import qshot._timing
_timing = qshot._timing.MAIN_TIMING['taskSideBar']

MYTASKS_ONLY = True
SHOW_DEBUG_WIDGETS = True


class _GuiMixin(object): # this ain't no implementish
	"""Gui building related methods - just to make the main SideBar class cleaner"""


class SideBar(sidebar.SideBar):
	page_type = 'Task'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.SideBar(Task)')

	def build(self):
		super(SideBar, self).build()
		self._debug('Finish building Task sidebar')
		self._fillBoxesAfterBuild()
		qth.addWidgetToolTips(self)

	def _fillBoxesAfterBuild(self):
		#filters = self.get_filters('TaskSideBar.build')
		self._debug('')
		saved_gui_values = self._getSavedGuiSettings()
		if saved_gui_values:
			saved_gui_values = dict((str(k),v) for k,v in saved_gui_values.items()) # probably redundant
			#if not saved_gui_values['status'] and saved_gui_values['initial_load_status_hack']
			saved_gui_values['saved_gui_values'] = True
			saved_gui_values.pop('dates', None)

			for k, box in self.boxes.items():
				if k == 'dates':
					coerce # breakpoint 2017-05-20

				if isinstance(box, taskbox.TaskFilterBox):
					self._debug("call loadTaskBox on '%s'" % k)

					# Load the box contents. Note that we're passing previously
					# saved gui_values, not the result of self.get_gui_values(),
					# since not all boxes have loaded yet.
					box.loadTaskBox(saved_gui_values)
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
			guiValues = sb_load.getGuiValues(self, caller='_fillBoxesAfterBuild')

			# This is initial load, so we dont expect anything to be selected.
			# We might be deprecating passing of gui_values. but need to test first
			for k,v in guiValues.items():
				if k not in (BOXNAMES.default_projects, BOXNAMES.work_only, BOXNAMES.user_tasks_only):
					assert not v

			for k, box in self.boxes.items():
				if isinstance(box, taskbox.TaskFilterBox):
					self._debug2("call load on box '%s'" % k)
					box.loadTaskBox(guiValues)
					self._debug2("finished load on box '%s'" % k)

		self._setBoxHeightsFromContent('build')
		self._debug('task-SideBar.build done')


	def _addItems(self):
		self._debug2('')
		self.loading = False
		try:
			settings = self.get_saved_settings()
			collapse = settings.get('collapse',{})
		except Exception as err:
			print 'task_sidebar.get_settings() FAIL:',repr(err)
			settings, collapse = {}, {}

		boxes = odict()
		boxes[BOXNAMES.projects]    = (BOXNAMES.projects,   'Projects',     None, collapse.get(BOXNAMES.projects))
		boxes[BOXNAMES.users]       = (BOXNAMES.users,      'Assignees',    200,  collapse.get(BOXNAMES.users))
		boxes[BOXNAMES.status]      = (BOXNAMES.status,     'Status',       None, collapse.get(BOXNAMES.status))
		boxes[BOXNAMES.dates]       = (BOXNAMES.dates,      'Date',         None, collapse.get(BOXNAMES.dates))
		boxes[BOXNAMES.steps_asset] = (BOXNAMES.steps_asset,'Asset Steps',  None, collapse.get(BOXNAMES.steps_asset))
		boxes[BOXNAMES.steps_shot]  = (BOXNAMES.steps_shot, 'Shot Steps',   None, collapse.get(BOXNAMES.steps_shot))

		box_order = settings.get('box_order', boxes.keys())

		for code in box_order:
			code, title, height, boxCollapse  = boxes[code]
			self._addBox(code, title, height, boxCollapse)

		self._addShowWhatCheckBoxes()
		self._addClearFilterButton()
		if SHOW_DEBUG_WIDGETS:
			self._buildDebugWidget()
		self.accordions[BOXNAMES.dates].setCollapsed(True)

		for acc in self.accordions.values():
			acc.setMinimumWidth(210)
			acc.setMaximumWidth(210)


	def _addBox(self, code, label, height=None, collapsed=False):
		self._debug2('')
		if code==BOXNAMES.projects:
			self.boxes[code] = taskbox.ProjectBox(self, what=BOXNAMES.projects,
						                          appSb2019=self.appSb2019)

		if code == BOXNAMES.users:
			self.boxes[code] = taskbox.UserBox(self, what=BOXNAMES.users,
			                                   height=height,
						                       appSb2019=self.appSb2019)
		elif code==BOXNAMES.dates:
			self.boxes[code] = taskbox.DateBox(self, what=BOXNAMES.dates,
						                       appSb2019=self.appSb2019)
		elif code==BOXNAMES.status:
			self.boxes[code] = taskbox.StatusBox(self, what=BOXNAMES.status,
						                         appSb2019=self.appSb2019)
		elif code.startswith('step'):
			self.boxes[code] = taskbox.StepBox(self, what=code,
						                       appSb2019=self.appSb2019)

		BOX = self.boxes[code]
		self.accordions[code] = \
			self.accordion_widget.addItem(code, label, BOX, collapsed)

		# signals
		if hasattr(BOX, 'signal_reloadBox'):
			BOX.signal_reloadBox.connect(lambda: self.reloadBox(code))

		if isinstance(BOX, taskbox.TaskFilterBox)\
		   or code==BOXNAMES.dates:
			BOX.signal_boxfilters2_changed.connect(self.FILTERS_CHANGED)
			BOX.signal_box_is_dirty.connect(
				lambda dirty: self._showAccordionClearButton(self.accordions[code], dirty))
			self.accordions[code].clear_selection.connect(BOX.clearSelection)
			self.accordions[code].clear_selection.connect(self._setBoxHeightsFromContent)

			if code==BOXNAMES.status:
				def load_statuses2():
					gui_values = self.get_gui_values()
					BOX.loadTaskBox(gui_values)
					self._setBoxHeightsFromContent()

					# move this somewhere else: Reload grid if NO statuses already
					# selected in box
					if not self.boxes[BOXNAMES.status].get_selected_text():
						self.FILTERS_CHANGED('load_statuses2', True)

				BOX.signal_show_work_steps.connect(load_statuses2)
				self.accordions[code].clear_selection.connect(self._setBoxHeightsFromContent)

		elif code != 'notes':
			self.accordions[code].clear_selection.connect(BOX.listWidget.clearSelection)
			BOX.listWidget.signal_selection_changed.connect(self.FILTERS_CHANGED)


	def _setupBoxSignals(self):
		# Overrides the original SideBar method, which normally adds
		# signal_box_changed_2015, accordion.clear_selection
		pass

	def _addClearFilterButton(self):
		self._debug2('')
		self.clearFiltersButton = qtw.PushButton(self, 'Clear Filters',
		                                         objectName = self._NAME+'/clearFiltersButton',
		                                         styleSheet = colorconf.BUTTON_CSS['blue'],
		                                         clicked=lambda *x:self.clearSidebarFilters(),
		                                         visible=False)

		cleaButtonLayout = QtGui.QVBoxLayout()
		cleaButtonLayout.setContentsMargins(20,10,40,20)
		cleaButtonLayout.addWidget(self.clearFiltersButton)
		self.mainLayout.addLayout(cleaButtonLayout)


	def _addShowWhatCheckBoxes(self):
		self._debug2('')
		# All, Assets, Shot, Other checkboxes
		saved_settings = self.config_page['config_global']['pages']['Task'].get('filters',{})
		saved_settings = saved_settings or {}
		self.show_what = taskbox.ShowWhatBoxes(self, self.accordions,
		                                       self.boxes,
		                                       self.FILTERS_CHANGED,
		                                       self._setBoxHeightsFromContent,
		                                       saved_settings)
		self.mainLayout.insertWidget(0, self.show_what)


	def _buildDebugWidget(self):
		self._debug2('')
		def set_debug_printing(state):
			self._debug_printing = state
			for box in self.boxes.values():
				box._debug_printing = state

		lay1 = QtGui.QHBoxLayout()
		lay1.setContentsMargins(20,1,40,20) # ltrb
		lay2 = QtGui.QHBoxLayout()

		debug_printing = QtGui.QCheckBox('Print')
		debug_printing.clicked[bool].connect(set_debug_printing)
		lay1.addWidget(debug_printing)

		def reloadBox():
			guiValues = sb_load.getGuiValues(self, caller='reloadBox')
			self._loadFilterBoxes(guiValues, caller='reloadBox')
		self._reloadButton = qtw.PushButton(self, 'Reload',
	                                        clicked=reloadBox,
	                                        parentLayout=lay1)

		import qshot.lib.debug as libdebug
		libdebug.build_reload_button(self, lay1)
		libdebug.build_wing_button(self, lay1)


		def printTiming():
			import qshot._timing
			qshot._timing.printTiming2016(None)

		timingButton = qtw.PushButton(self, '',
		                              clicked = printTiming,
		                              icon = qicons.qshot.shot_retime.QIcon,
		                              tip = 'Timing',
		                              fixedSize = (20,20),
		                              parentLayout = lay1)

		lay2.setContentsMargins(20,1,40,20) # ltrb
		self.mainLayout.addLayout(lay1)
		self.mainLayout.addLayout(lay2)
		for i in range(1,6):
			qtw.PushButton(self, str(i), parentLayout=lay2, fixedSize=(25,25))
		qtw.PushButton(self, '', parentLayout=lay2, fixedSize=(25,30),
		               icon=qicons.icons.bookmark.QIcon)


	# ==========================================================================
	def __filters(self): pass
	# ==========================================================================

	def FILTERS_CHANGED(self, caller='', resize_boxes_after_load=False):#, changed_what):
		self._debug('caller:'+caller)

		# set self.loading to True, to avoid multiple loads. Use a timer to
		# reset this, in case something goes wrong
		if self.loading:
			return
		self.loading = True
		def self_loading_false():
			self.loading = False
		QtCore.QTimer.singleShot(1000, self_loading_false)

		filters = self.getSidebarFilters(caller='taskSideBar.filtersChanged') #'TaskSideBar.FILTERS_CHANGED')

		self._setClearButtonVisibility(filters)

		if self._debug_printing:
			print '\n' + ('='*80)
			print pprint.pformat(filters)

		# Emit sidebar_filters_changed. This initiates main grid loading
		self._emit_filters_changed()

		# Update the filter boxes
		guiValues = sb_load.getGuiValues(self, caller='TaskSideBar.filtersChanged')
		self._loadFilterBoxes(guiValues, caller)

		self.loading = False
		if resize_boxes_after_load:
			self._setBoxHeightsFromContent()

##	def getGuiValues(self, caller=''):
##		self._debug2('')
##		return sb_load.getGuiValues(self, caller)


	def getSidebarFilters(self, caller):
		self._debug2('caller:'+caller)
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
			return filters

		self._info('%s-SideBar.get_filters() - called from: %s' \
		             % (self.config_page['page_type'], caller))

		guiValues = sb_load.getGuiValues(self, 'getSidebarFilters')
		return sb_load.getSidebarFilters(guiValues, caller)


	def clearSidebarFilters(self, *x):
		self._debug('')
		for name, box in self.boxes.items():
			box.clearSelection(blockSignals=True)
		self.SEARCH_FIELD_UGLY_HACK.blockSignals(True)
		self.SEARCH_FIELD_UGLY_HACK.setText('')
		self._searchTextChanged('', set_clear_filters_button=False)
		self.SEARCH_FIELD_UGLY_HACK.blockSignals(False)

		self.FILTERS_CHANGED('clearSidebarFilters', True)

	def hasDefaultFilters(self):
		"""
		Usually equivalent to ``hasFilters()``, but in cases where a sidebar has
		a default set of filters (active projects on the Task page, for example),
		this method will return False when only the default filters are enabled,
		whereas ``hasFilters()`` will still return True.``"""
		self._debug2('')
		filters = self.getSidebarFilters('hasDefaultFilters')
		user_limit = False
		if filters[BOXNAMES.users] and not filters[BOXNAMES.user_tasks_only]:
			user_limit = True
		if filters[BOXNAMES.default_projects]\
		   and not user_limit\
		   and not filters[BOXNAMES.steps_asset]\
		   and not filters[BOXNAMES.steps_shot]\
		   and not filters[BOXNAMES.dates]\
		   and not filters[BOXNAMES.status]\
		   and not filters[BOXNAMES.text_search]:
			return True
		return False

	# ==========================================================================
	def __load(self): pass
	# ==========================================================================

	def _loadFilterBoxes(self, guiValues, caller):
		"""Update contents of filterboxes after selection has been changed in one
		of them. This will update all boxes *except* the one that was changed, so
		that the content of that one remains the same"""
		# giga TODO: Use thread
		self._debug2('')
		tm = time.time()
		for k in self.boxes.keys():
			if getattr(self, '_BUILDING', False):
				return
			if isinstance(self.boxes[k], taskbox.TaskFilterBox)\
			   and not self.accordions[k].isCollapsed()\
			   and caller != k:
				self.boxes[k].loadTaskBox(guiValues)
		print 'SideBar_loadFilterBoxes() -  %s sec:' % round(time.time()-tm, 3)


	def reloadBox(self, code):
		self._debug2('')
		box = self.boxes[code]
		guiValues = sb_load.getGuiValues(self, 'reloadBox')
		box.loadTaskBox(guiValues, blockSignals=True)

	# ==========================================================================
	def __stuff(self): pass
	# ==========================================================================

	def _searchTextChanged(self, text, set_clear_filters_button=True):
		#self._debug3('')
		if text:
			if set_clear_filters_button:
				self._setClearButtonVisibility(force_on=True)
		else:
			if set_clear_filters_button:
				self._setClearButtonVisibility()


	def _STUPID_method__move_this(self):
		self.SEARCH_FIELD_UGLY_HACK.textChanged.connect(
		    lambda text: self._searchTextChanged(text))


	def _getSavedGuiSettings(self):
		self._debug('')
		return
		cf = self.config_page['config_global']['pages']['Task'].get('filters')
		# hack 2015-06-14 - work_only checkBox isn't set based on saved settings
		cf['work_only'] = True
		cf['helloe-_getSavedGuiSettings'] = 2982982
		return cf


	def _setClearButtonVisibility(self, filters=None, force_on=False):
		#self._debug3('')
		if force_on:
			self.clearFiltersButton.show()
			return
		self.clearFiltersButton.setVisible(not self.hasDefaultFilters())
##		filters = filters or self.getSidebarFilters('_setClearButtonVisibility')
##		user_limit = False
##		if filters['users'] and not filters['my_tasks']:
##			user_limit = True
##		if filters['default_projects']\
##		   and not user_limit\
##		   and not filters['asset_steps']\
##		   and not filters['dates']\
##		   and not filters['status']\
##		   and not filters['status']\
##		   and not filters['text_search']\
##		   and not filters['step_asset']:
##			if self.hasFilters():
##				raise RuntimeError('hasFilters')
##			self.clearFiltersButton.hide()
##		else:
##			if not self.hasFilters():
##				raise RuntimeError('hasFilters')
##			self.clearFiltersButton.show()


	def _showAccordionClearButton(self, accordion, state):
		self._debug2('')
		if isinstance(accordion, basestring):
			if accordion==BOXNAMES.projects:
				raise Exception(BOXNAMES.projects)
			if accordion==BOXNAMES.status:
				raise Exception(BOXNAMES.status)
			accordion = self.accordions[accordion]
		if accordion.showClearButton() != state:
			accordion.setShowClearButton(state)
			accordion.repaint()


def _demo(sidebar_class=SideBar, **kwargs):
	from qshot.qt.window import MainWindow
	import qshot.gui.main_config

	from _qshot_core import Application
	class AppSb2019(Application):
		__id__ = ['foo','bar']
		pass
	app = AppSb2019()

	settings = qshot.gui.main_config.GuiConfig(None, APP=app)
	from qshot.gui.widgets.searchField import SearchField

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent):
			super(Demo, self).__init__(parent)

		def resizeEvent(self, e):
			print self.width(), self.height()
			super(Demo, self).resizeEvent(e)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)
			self.sidebar = sidebar_class(self,
						                 appSb2019 = app,
			                        config_page={'projectname':
			                                     'test', 'name':'sidebarDemo',
			                                     'config_global': settings,
			                                     'page_type':'sidebarDemo'})
			widget.setLayout(self.sidebar.mainLayout)
			self.sidebar.mainLayout.insertWidget(0, QtGui.QLabel(''))

			self.sidebar.SEARCH_FIELD_UGLY_HACK = SearchField(self.sidebar)
			self.sidebar.mainLayout.insertWidget(1, QtGui.QLabel(''))

			bookmark1 = qtw.PushButton(self, 'Bookmark 1')
			bookmark2 = qtw.PushButton(self, 'Bookmark 1')
			bookmark1.clicked.connect(lambda: self.set_bookmark(1))
			bookmark2.clicked.connect(lambda: self.set_bookmark(2))
			self.sidebar.mainLayout.addWidget(bookmark1)
			self.sidebar.mainLayout.addWidget(bookmark2)


		def sequence_selected(self, selected):
			print 'sequence_selected', map(str, selected)

		def showEvent(self, event):
			super(Demo, self).showEvent(event)
			self.resize(245, 1040)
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

	Demo.launch(None, dark=True)

if __name__ == '__main__':
	_demo(SideBar)