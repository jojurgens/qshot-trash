_all__ = ['Box_FilterRows']

import time
import datetime as dt
import qshot
from qshot import constants as c
import qshot.help
import qshot.config.projects as config_projects
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.QtGui as q
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.lineEdit as qLineEdit
from qshot.qt.widgets.separator import Separator
import qshot.sm.gui.shotform_config as dconfig
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.sidebar_box2 as sidebar_box2
import qshot.gui.pages.sidebar_filters_compat as sidebar_filters_compat
import qshot.loggers as loggers

_LOGNAME = loggers.get_logname(__file__)
from qshot._timing import print_timing2 as PRTIME


class SideBarGui(sidebar.SideBarGui):
	_log = loggers.register_logger(_LOGNAME+'SideBar')

	def _boxConfig2018X(self):
		boxes = odict()
		boxes[c.t_project]     = {'boxClass': taskbox.ProjectBox, 'boxTitle': 'Projects'}
		boxes[c.t_users]       = {'boxClass': taskbox.UserBox,    'boxTitle': 'Assignees',    'boxHeight': 200}
		boxes[c.t_status]      = {'boxClass': taskbox.StatusBox,  'boxTitle': 'Status'}
		boxes[c.t_dates]       = {'boxClass': taskbox.DateBox,    'boxTitle': 'Date'}
		boxes[c.t_steps_asset] = {'boxClass': taskbox.StepBox,    'boxTitle': 'Asset Steps'}
		boxes[c.t_steps_shot]  = {'boxClass': taskbox.StepBox,    'boxTitle': 'Shot Steps'}

		boxCollapse = self.appPrefs_sidebarSavedSettings.get(c.sidebar_boxCollapsed, [])
		for code, conf in boxes.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
		return boxes


	def _addItems2017(self, seqlist_height=120, fuckingRefactor=False):
		self._debug2('')
		DADDY = self.DADDY
		self.boxes = DADDY.boxes


		# hack
		self.config_page['stopMotion'] = self.config_page['project']['technique'] == 'Stop Motion'

		from qshot.lib.dicts import odict
		boxes = odict()

		# It's just too much bloody work to clean up this insane mess at this
		# point (2018-04-06). The Task Sidebar has a very nice new build system,
		# that has not been implemented for other Sidebar types.
		# bx18 is set up the same way as the task config balbabla

		# I think all the supers for these boxes are

		bx18 = odict()

		if self.config_page['stopMotion']:
			boxes.quickfilters = ('quickfilters', 'Schedule')

		boxes.seqlist = ('seqlist', 'Sequence')

		if self.config_page['stopMotion'] \
		   or self.config_page['projectname'] in ('kutoppen','elias','odd'):
			boxes.sm_misc = ('sm_misc', 'Shot Data')
			boxes.sm_shoot = ('sm_shoot', 'Shoot')
			boxes.sm_vfx = ('sm_vfx', 'Vfx')

		elif config_projects.link_asset_seq or config_projects.link_asset_shot:
			boxes.sm_misc = ('sm_misc', 'Shot Data')

##		if self.config_page['projectname'] in ('elias','kutoppen', 'solan3'):
##			boxes.qube = ('qube', 'Qube (beta)')
		boxes.tasks = ('tasks', 'Tasks')

		# Restore box order from prefs
		# This should be done by main SideBar class, so box order is restored
		# on all pages. Or is it already?
		boxOrder = self.appPrefs_sidebarSavedSettings.get(c.sidebar_boxOrder, [])
		boxCollapse = self.appPrefs_sidebarSavedSettings.get(c.sidebar_boxCollapsed, [])

		if any([x not in boxOrder for x in boxes]):
			# New box has been added since last time prefs were saved.
			# Just restore defaults - anything else is too much hassle
			self._log.info('Restore box order old/new: %i/%i items - old: %s - new: %s'
		                   % (len(boxOrder), len(boxes.keys()),
		                      sorted(map(str, boxOrder)), sorted(boxes.keys())))
			boxOrder = boxes.keys()

		for code in boxOrder:
			if code not in boxes:
				# Box most likely has been removed from gui since last time prefs were saved
				pass
			else:
				code, title = boxes[code]
				self._add_box(code, title, boxCollapse = code in boxCollapse)

	def _boxConfig2018(self):
		self._debug2('')
		DADDY = self.DADDY
		pageConf = self.config_page
		pageConf['stopMotion'] = pageConf['project']['technique'] == 'Stop Motion'

		from qshot.lib.dicts import odict

		bx18 = odict()

		if pageConf['stopMotion']:
			import qshot.entities.shot.page.shot_sidebar_sm_quicksearch as quicksearch
			bx18['quickfilters'] = {'boxClass': quicksearch.Box_SmQuickFilters,
			                        'boxTitle': 'solan2_quickfilters'}

		import qshot.gui.pages.sidebar_seqlist as sb
		bx18['seqlist'] = {'boxClass': sb.Box_SeqList,
		                   'boxTitle': 'Sequence'}

		if pageConf['stopMotion'] \
		   or pageConf['projectname'] in ('kutoppen','elias','odd'):
			bx18['sm_misc']  = {'boxClass': _Box_ShotData, 'boxTitle': 'Shot Data'}
			bx18['sm_shoot'] = {'boxClass': _Box_SmShoot,  'boxTitle': 'Shoot'}
			bx18['sm_vfx']   = {'boxClass': _Box_SmVfx,    'boxTitle': 'Vfx'}

		elif config_projects.link_asset_seq or config_projects.link_asset_shot:
			bx18['sm_misc'] = {'boxClass': _Box_ShotData, 'boxTitle': 'Shot Data'}

##		if pageConf['projectname'] in ('elias','kutoppen', 'solan3'):
##			boxes.qube = ('qube', 'Qube (beta)')

		bx18['tasks'] = {'boxClass': sidebar.Box_TaskFilters,
		                 'entity_type': DADDY.page_type,
		                 'projectname': DADDY._projectname,
		                 'objectName': DADDY._WIDGETNAMEX+'/TaskBox',
		                 'superClass': 'sidebar.Box',
		                 'boxTitle': 'Shot Data'}

		boxCollapse = self.appPrefs_sidebarSavedSettings.get(c.sidebar_boxCollapsed, [])
		for code, conf in bx18.items():
			conf['boxCode'] = code
			conf['boxCollapse'] = code in boxCollapse
		return bx18

	def _add_box(self, code, title, boxCollapse):
		self._debug2('')
		tm = time.time()
		DADDY, pageConfig = self.DADDY, self.config_page
		if code == 'quickfilters':
			# 2016-09-04 moved quicksearch
			import qshot.entities.shot.page.shot_sidebar_sm_quicksearch as quicksearch
			box = quicksearch.Box_SmQuickFilters(DADDY, 'solan2_quickfilters', pageConfig)
			box.signal_box_changed_2015.connect(DADDY._smQuickSearch_setTaskStatus)

		if code == 'seqlist':
			import qshot.gui.pages.sidebar_seqlist as sb
			box = sb.Box_SeqList(DADDY, 'seqlist', pageConfig)
		elif code == 'sm_misc':
			box = _Box_ShotData(DADDY, 'sm_misc', pageConfig)
		elif code == 'sm_shoot':
			box = _Box_SmShoot(DADDY, 'sm_shoot', pageConfig)
		elif code == 'sm_vfx':
			box = _Box_SmVfx(DADDY, 'sm_vfx', pageConfig)
		elif code == 'qube':
			##box = Box_Qube(DADDY, 'qube', pageConfig)
			return
		elif code=='tasks':
			box = sidebar.Box_TaskFilters(DADDY, DADDY.page_type,
			                              DADDY._projectname,
			                              objectName = DADDY._WIDGETNAMEX+'/TaskBox')

		self.boxes[code] = box
		acc = DADDY.accordions[code] = \
		    self.accordion_widget.addItem(code, title, box, boxCollapse)

		if code=='tasks':
			acc.setContentsMargins(0,0,0,0)
			acc.layout().setContentsMargins(5,0,0,0)
		else:
			acc.setContentsMargins(0,0,0,0)
			acc.layout().setContentsMargins(0,0,0,0)

		PRTIME('build_sidebar', DADDY.objectName(),
		       'Sidebar added box '+code, tm, True)


class SideBar(sidebar.SideBar):
	page_type = 'Shot'
	_guiClass = SideBarGui
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Shot)')

	def __init__(self, *args, **kwargs):
		tm = time.time()
		self._debug2('shot_sidebar.SideBar.__init__')
		super(SideBar, self).__init__(*args, **kwargs)
		self._debug('')
		self._debug2('shot_sidebar.SideBar.__init__ DONE')
		PRTIME('build_sidebar', self.objectName(), 'Sidebar DONE', tm)

	def _setupBoxSignals(self):
		super(SideBar, self)._setupBoxSignals()
		if 'tasks' in self.boxes and 'quickfilters' in self.boxes:
			self.boxes['tasks'].signal_box_changed_2015.connect(
			    lambda *x: self.boxes['quickfilters'].clearStatusFilters(blockSignals=True))

	def _smQuickSearch_setTaskStatus(self, status, blockSignals=False):
		self._debug('')
		# 2016-09-04 moved quicksearch
		import qshot.entities.shot.page.shot_sidebar_sm_quicksearch as quicksearch
		quicksearch._sidebar_setTaskStatus(self, status, blockSignals)

	def _change_task_status2(self, steps_statuses,
	                         blockSignals=False): # @2qr21
		"""
		Only used by task_status window - changes the task filter settings
		depending on what is selected in the task grid."""
		self._debug2('')
		self.boxes['seqlist'].clearSelection(blockSignals=True)
		self.boxes['tasks'].clearSelection(blockSignals=True)
		for step, status in steps_statuses.items():
			self.boxes['tasks'].setValues(step, None, status)
		if not blockSignals:
			self._emit_filters_changed('_change_task_status2')


class _Box_SmShoot(sidebar_box2.Box_FilterRows):
	"""Filterbox for stop motion projects"""
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar._Box_SmShoot')
	_refactorStuff_sep2017 = True

	def __init__(self, parent, name, config_page, **kwargs):
		self.dconfig = dconfig.getPageConfig(config_page['projectname'])
		super(_Box_SmShoot, self).__init__(parent, name, config_page, **kwargs)

	def _getFilterRowConfigs(self): #
		weeks = [str(i) for i in range(1, 15)]
		weeks.append('666')
		import qshot.entities.shot.shot_help as hlp
		def tip(key):
			return hlp.COLUMNS.get(key, '')

		# BUG @934820: Several args implemented but dont work properly yet
		# (checkableCombo, negate/showOperatorButton) - gui elelemnts should be hidden

		config = [{'code':'sched_anim', 'label':'Animator',   'values': self.dconfig.ANIMATORS},
		          {'code':'sched_dop',  'label':'DOP',        'values': ['Morten.s','Janne','Morten.S/Janne','Alvaro']},
		          {'code':'shoot_week', 'label':'Shoot Week', 'values': [str(i) for i in range(1, 52)]},

		          {'code':'rotate',     'label':'Rotate',     'values':  ['0','180'],
		           'checkableCombo': False, 'anyNoneClauses': False, 'negate': False},

		          {'code':'subshots',     'label':'SubShots',
		           'values':  ['Not Parent/SubShot',
		                       'Parent',
		                       'SubShots',
		                       'Not SubShot',
		                       'Parent+SubShots'],
		           'checkableCombo': False, 'anyNoneClauses': False, 'negate': False},

		          {'code': 'shoot_started', 'label': 'Shoot Start',
		           'widgetType': 'date', 'tip': tip('shoot_started'),
		           'start': dt.date(2014,8,1),  'end': dt.date(2018,2,1)},

		          {'code': 'shoot_finished', 'label': 'Shoot Finish',
		           'widgetType': 'date', 'tip': tip('shoot_finished'),
		           'start': dt.date(2014,8,1),  'end': dt.date(2018,2,1)}
		          ]
		self._applyRowDefaults(config)
		return config


class _Box_ShotData(sidebar_box2.Box_FilterRows):
	"""Filterbox for stop motion projects"""
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar._Box_ShotData')
	_refactorStuff_sep2017 = True

	def __init__(self, parent, name, config_page, **kwargs):
		self.dconfig = dconfig.getPageConfig(config_page['projectname'])
		super(_Box_ShotData, self).__init__(parent, name, config_page, **kwargs)
		self._project = parent.config_page['project']
		self._project_id = parent.config_page['project']['id']

	def build(self):
		self._debug2('')
		# Text search combo
		self._buildTextSearchWidget()
		self.mainLayout.addWidget(Separator(self))

		# Tags
		import qshot.api.cache as api_cache
		project_id = self.parent().config_page.project['id']
		self._buildTagsRow(api_cache, project_id)
		self.mainLayout.addWidget(Separator(self))

		# Misc search combos
		super(_Box_ShotData, self).build()

	def _getFilterRowConfigs(self):
		"""Config for what combos to show in box"""
		prj = self.config_page['project']
		if prj['code']=='kutoppen':
			filterRowConfigs = []
		elif prj['code']=='elias':
			filterRowConfigs =  [
				{'code':'sm_puppet', 'label':'Chars', 'operator': ['contains','not_contains'],
			     'values': self.dconfig.PUPPETS2 }]
		elif prj['technique'] == 'Stop Motion':
			filterRowConfigs =  [
				{'code':'location'       , 'label':'Set'          , 'operator': ['contains','not_contains'],     'values': self.dconfig.SETS2 },
				{'code':'sm_puppet'      , 'label':'Puppet'       , 'operator': ['contains','not_contains'],     'values': self.dconfig.PUPPETS2 },
				{'code':'sm_prop_anim'   , 'label':'Prop'         , 'operator': ['contains','not_contains'],     'values': self.dconfig.PROPS2 },
				{'code':'sm_puppet_count', 'label':'Pup. Count'   , 'operator': ['is','is_not'],                 'values': map(str, range(0,15)) },
				#{'code':'sm_passes'     , 'label':'Layers'       , 'operator': ['contains','not_contains'],     'values': self.dconfig.LAYERS },
				{'code':'time_of_day'    , 'label':'Time of Day'  , 'operator': ['is','is_not'],                 'values': self.dconfig.TIME_OF_DAY },
			]
		else:
			filterRowConfigs = [
				{'code': 'sm_puppet',      'label': 'Char',        'operator': ['contains','not_contains'],     'values': self.dconfig.PUPPETS2},
				{'code': 'sm_prop_anim',   'label': 'Prop',        'operator': ['contains','not_contains'],     'values': self.dconfig.PROPS2},
				{'code': 'location',       'label': 'Set',         'operator': ['contains','not_contains'],     'values': self.dconfig.SETS2}]
		self._applyRowDefaults(filterRowConfigs)
		return filterRowConfigs

	def _buildTextSearchWidget(self):
		self.textSearchColumns = q.QComboBox()
		self.textSearchColumns.setFocusPolicy(Qt.NoFocus)
		for name, code in self.dconfig.TEXTSEARCH_COLUMNS:
			self.textSearchColumns.addItem(name)
		row = self._add_label_widget_pair('Search Text', self.textSearchColumns)

		# text search ClearableLineEdit
		self.textSearch = qLineEdit.ClearableLineEdit(self)
		self.textSearch.setPlaceholderText('Text search')
		self.textSearch.setDelay(0.3)
		self.textSearch.textEditDone.connect(lambda *x: self.onChanged())
		self.mainLayout.addWidget(self.textSearch)
		self.widgets.append(self.textSearch)

		def onChangeSearchColumn(*x):
			self._debug('')
			if self.textSearch.text():
				self.onChanged()
		self.textSearchColumns.currentIndexChanged.connect(onChangeSearchColumn)

		for widget in (row, row.label, self.textSearch, self.textSearchColumns):
			tip = qshot.help.shot_sidebar_shotdata_textsearch
			widget.setToolTip(tip)
			widget.setStatusTip(qshot.help.strip_html(tip))

	def _buildTagsRow(self, api_cache, project_id):
		_tagFiltersHack(self, api_cache, project_id)


	def getGuiValues(self):
		"""Gathers up all data from gui that is needed in order to save/restore
		settings and build filters"""
		# Get the ClearableCombo values
		values = super(_Box_ShotData, self).getGuiValues()

		# get additional values for textSearch, textSearchColumns, tagstr
		import qshot.gui.pages.sidebar_filters as sbf
		return sbf.Box_SmShotData__getGuiValues(self, values)

	def getCondition(self, caller='?'): # kuken A
		return sidebar_filters_compat.Box_SmShotData__getCondition(self, caller)

	def clearSelection(self, blockSignals=False):
		sidebar_box2.Box2.clearSelection
		textSearch = qth.getValue(self.textSearchColumns)
		super(_Box_ShotData, self).clearSelection(blockSignals)
		# Restore value in TextSearch combo
		qth.setComboValue(self.textSearchColumns, textSearch, True)

	def applyBoxSettings(self, blockSignals=True):
		super(_Box_ShotData, self).applyBoxSettings(blockSignals)


class _Box_SmVfx(sidebar_box2.Box2):
	"""Filterbox for stop motion projects"""
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar._Box_SmVfx')

	def __init__(self, parent, name, config_page, **kwargs):
		self.dconfig = dconfig.getPageConfig(config_page['projectname'])
		super(_Box_SmVfx, self).__init__(parent, name, config_page, **kwargs)

	def build(self):
		self._debug2('')
		super(_Box_SmVfx, self).build()
		import qshot.sm.gui.ui.search_vfx_box_ui as ui

		Frame = q.QWidget()
		self.mainLayout.addWidget(Frame)
		self.gui = ui.Ui_Form()
		self.gui.setupUi(Frame)
		self.gui.f_sm_mattepaint.setInsertPolicy(q.QComboBox.NoInsert)

		self.statefulWidgets = {
		    'sm_mattepaint': [self.gui.f_sm_mattepaint, None],
		    'sm_vfx': [self.gui.f_sm_vfx, '']
		}
		self.widgets = []

		self.gui.f_sm_mattepaint.fill(self.dconfig.MATTEPAINT, firstEmpty=True)

		# todo: either override all widgets, or make a single
		# setValueSignalFactoryThingamaboob function for all widget types
		for name, widget in self.gui.__dict__.items():
			if isinstance(widget, q.QCheckBox):
				widget.clicked.connect(lambda *x: self.onChanged())
				if name.startswith('f_'):
					name = name[2:]
				self.statefulWidgets[name] = [widget, False]
				self.widgets.append(widget)

			if isinstance(widget, q.QRadioButton):
				widget.clicked.connect(lambda *x: self.onChanged())

		self.gui.f_sm_mattepaint.valueChanged.connect(
		    lambda *x: self.onChanged())

		self.gui.combo_comparison.currentIndexChanged.connect(
		    lambda *x: self.onChanged())

		self.gui.f_sm_vfx.setDelay(0.3)
		self.gui.f_sm_vfx.textEditedDelayed.connect(
		    lambda *x: self.onChanged())

		self.gui.f_sm_vfx.setPlaceholderText('Vfx Comments')
		self.gui.f_sm_mattepaint.lineEdit().setPlaceholderText('Matte Paintings')

		self.widgets.append(self.gui.f_sm_vfx)
		self.widgets.append(self.gui.f_sm_mattepaint)

		self._buildDebugBar()

	def getCondition(self, caller='?'):
		import qshot.gui.pages.sidebar_filters as sbf
		return sbf.Box_SmVfx__getCondition(self, caller)

	def operator(self):
		if self.gui.rb_match_any.isChecked():
			return 'any'
		return 'all'

	def setOperator(self, operator, blockSignals=False):
		if operator is None:
			return
		kw = qshot.api.Keywords
		self.gui.rb_match_all.blockSignals(blockSignals)
		self.gui.rb_match_any.blockSignals(blockSignals)

		if operator==kw.all_:
			self.gui.rb_match_all.setChecked(True)

		if operator==kw.any_:
			self.gui.rb_match_any.setChecked(True)

		self.gui.rb_match_all.blockSignals(True)
		self.gui.rb_match_any.blockSignals(True)

	def comparision(self):
		return self.gui.combo_comparison.currentText()

	def setComparision(self, comparision, blockSignals=False):
		if comparision not in ('is','is not'):
			if comparision is None:
				comparision = 'is'
				raise Exception('DEBUG WARNING: comparision is None') # 2015-05-24
			else:
				raise ValueError("comparision not in ('is','is not')")
		qth.setComboValue(self.gui.combo_comparison, comparision, blockSignals)

	def getGuiValues(self):
		"""Gathers up all data from gui that is needed in order to save/restore
		settings and build filters"""
		import qshot.gui.pages.sidebar_filters as sbf
		return sbf.Box_SmVfx__getGuiValues(self)

	def applyBoxSettings(self, blockSignals=True): # _Box_SmVfx
		statefulWidgets = self.statefulWidgets
		settings = QtCore.QSettings(*qshot.__id__)\
		    .value('widgets///'+self.objectName(), {})
		if settings:
			self.setOperator(settings.get('operator'), True)
			self.setComparision(settings.get('comparision'), True)

			for name, (widget, default) in self.statefulWidgets.items():
				if name in settings['clauses']:
					qth.setValue(widget, settings['clauses'][name], True, True)
				else:
					qth.setValue(widget, default, True, True)

			if not blockSignals:
				self.onChanged()
				raise ArithmeticError('wasnt supposed to happen')


def _tagFiltersHack(self, api_cache, project_id):
	# put this where it belongs:
	## if hasattr(self, 'TAGS_2016_vfx'):
	##     TAGS_2016_vfx = self._getTAGS_clearableComboFilters(self.TAGS_2016_vfx)
	##     if TAGS_2016_vfx:
	##         entries.append(TAGS_2016_vfx)
	import qshot.api.cache as api_cache
	tags = api_cache.Tags.get('Shot', self.config_page.project['id'])

	if self.config_page.projectname=='solan3':
		tagstrings = [{'code': t, 'id': t}
		              for t in tags if not t.lower().startswith('vfx')]
	else:
		tagstrings = [{'code': t, 'id': t} for t in tags]

	rowConfig = dict(code = 'tagstr',
	                 label = 'Tags',
	                 operator = ['is','is_not'],
	                 values = tagstrings,
	                 active = True,
	                 viewWidth = None,
	                 anyNoneClauses = True,
	                 checkableCombo = True)
	self._applyRowDefaults(rowConfig)

	# Alvaro's vfx request
	self.TAGS_2016 = self._buildComboWidget(rowConfig)

	if self.config_page.projectname=='solan3': # dbconfig
		vfx_tagstrings = [{'code': t, 'id': t}
	                  for t in tags if t.lower().startswith('vfx')]

		rowConfigVfx = rowConfig.copy()
		rowConfigVfx.update({'code': 'tagstr',
		                     'label': 'Vfx',
		                     'values': vfx_tagstrings,
		                     'operator': ['is','is_not'],
		                     'viewWidth': None})

		self.TAGS_2016_vfx = self._buildComboWidget(rowConfigVfx)


if __name__ == '__main__':
	print sorted([x for x in globals().copy()\
				  if not x.startswith('_')
				  and any([x.startswith(char) for char in list('ABCDEFGHIHJKLMNOPQRSTUVWXYZ')])
				  and callable(globals()[x])])

if __name__ == '__main__':
	import qshot
	sidebar._demo(SideBar, qshot.sdict(**{'projectname': 'solan3',
	                                      'project': {'code':'solan3','id':1000,
	                                                  'technique':'Stop Motion'},
	                                      'name':'solan3',
	                                      'page_type':'Shot'}),
		          )
# bitnami exo user/qvisten123 - root/Qvisten123
