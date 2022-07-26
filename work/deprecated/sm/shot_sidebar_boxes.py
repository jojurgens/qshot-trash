from qshot.qsix import range2
# 2021-04 Deleted old Shot SM filter boxes - _Box_SmShoot _Box_SmVfx Box_Take_Shoot Box_Take_Camera
class _Box_SmShoot(sidebar_box2.ComboFilterBox):
	"""Filterbox for stop motion projects"""

	def __init__(self, parent, name, config_page, **kwargs):
		self.shotform_config = shotform_config_old.getPageConfig(config_page['projectname'])
		super(_Box_SmShoot, self).__init__(parent, name, config_page, **kwargs)
		self.setToolTip('%s (ComboRows) - %s' % (self, __file__))

	def _getFilterRowConfigs(self): #
		weeks = [str(i) for i in range2(1, 15)]
		weeks.append('666')
		# Broken - fix later...
		import qshot.gui.tooltips
		def tip(key):
			return hlp.COLUMNS.get(key, '')

		# BUG @934820: Several args implemented but dont work properly yet
		# (checkableCombo, negate/showOperatorButton) - gui elelemnts should be hidden

		config = [{'code':'sched_anim', 'label':'Animator',   'values': self.shotform_config.ANIMATORS},
		          {'code':'sched_dop',  'label':'DOP',        'values': ['Morten.s','Janne','Morten.S/Janne','Alvaro']},
		          {'code':'shoot_week', 'label':'Shoot Week', 'values': [str(i) for i in range2(1, 52)]},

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


class _Box_SmVfx(sidebar_box2.Box2):
	"""Filterbox for stop motion projects"""

	def __init__(self, parent, name, config_page, **kwargs):
		self.shotform_config = shotform_config_old.getPageConfig(config_page['projectname'])
		super(_Box_SmVfx, self).__init__(parent, name, config_page, **kwargs)

	def buildBox(self):
		self._log.nag('')
		super(_Box_SmVfx, self).buildBox()
		import qshot.entities.shot.form_old.ui.search_vfx_box_ui as ui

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

		self.gui.f_sm_mattepaint.fill(self.shotform_config.MATTEPAINT, firstEmpty=True)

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
		import qshot.gui.sidebar.sidebar_filters as sbf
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
		import qshot.gui.sidebar.sidebar_filters as sbf
		return sbf.Box_SmVfx__getGuiValues(self)

	def __applyBoxSettings(self, blockSignals=True): # _Box_SmVfx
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
			
			
# sidebar filters
def Box_SmVfx__getGuiValues(self):
	values = {}
	for name, widget in self.gui.__dict__.items():
		name = name.replace('f_','')
		if isinstance(widget, q.QCheckBox):# and widget.isChecked():
			values[name] = widget.isChecked()
	values['sm_vfx'] = self.gui.f_sm_vfx.text()
	values['sm_mattepaint'] = self.gui.f_sm_mattepaint.currentText()

	data = {
        'enabled':     True,
        'comparision': self.comparision(), # comparision
        'operator':    self.operator(), # operator
        'clauses':     values # conditions
    }
	return data


def Box_SmVfx__getFiltersSHITBANG(self, caller='?'):
	fittebjelke = self.getGuiValues()
	mattepaint = fittebjelke['clauses'].pop('sm_mattepaint')
	searchText = fittebjelke['clauses'].pop('sm_vfx')
	comparision = fittebjelke['comparision']
	entries = []

	for name, value in fittebjelke['clauses'].items():
		if value:
			entries.append(([name, comparision, True]))

	if searchText == '/':
		entries.append(['sm_vfx', 'is', '$NULL']) # i3ww-a21
	elif searchText == '*':
		entries.append(['sm_vfx', 'is_not', '$NULL']) # i3ww-a21
	elif searchText:
		entries.append(['sm_vfx', 'contains', searchText])

	if mattepaint:
		entries.append(['sm_mattepaint','is',mattepaint])

	return entries

def Box_SmVfx__getCondition(self, caller='?'):
	entries = Box_SmVfx__getFiltersSHITBANG(self, caller)
	kw = qshot.api.Keywords
	condition = {
        kw.operator: self.operator(),
        kw.conditions: entries,
        '_hello': self.objectName()+'/e214'
    }

	if entries:
		return condition
	else:
		return {}
	
	
	
# TAKE SIDEBAR




class Box_Take_Shoot(sidebar_box2.ComboFilterBox):
	_settings_name = 'Solane/Take.shoot'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.Box_Take_Shoot')

	def _getFilterRowConfigs(self):
		projectname = self.config_page['projectname']
		config = [
		    {'code':'main',         'label':'Main Take', 'values': [True,False], },
		    #{'code':'shoot_week',   'label':'Shoot Week', 'values': [str(i) for i in range(1, 52)]},
		    {'code':'machine',      'label':'Machine', 'values': shotform_config_old.get_shoot_machines(projectname)},
		    {'code':'moved',        'label':'Moved', 'values': [True,False]},
		    {'code':'local_purged', 'label':'Loc. Purged', 'values': [True,False]}
		]
		self._applyRowDefaults(config)

		return config


class Box_Take_Camera(sidebar_box2.ComboFilterBox):
	_settings_name = 'Solane/Take.camera'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.ComboFilterBox')

	def _getFilterRowConfigs(self):
		projectname = self.config_page['projectname']

		config = [
			    {'code':'lighting_camera', 'label':'DOP',      'values': shotform_config_old.get_stuff(projectname, 'lighting_camera')},
			    {'code':'camera',          'label':'Camera',   'values': shotform_config_old.get_stuff(projectname, 'camera')},
			    {'code':'lens',            'label':'Lens',     'values': shotform_config_old.get_stuff(projectname, 'lens')},
			    {'code':'aperture',        'label':'Aperture', 'values': shotform_config_old.get_stuff(projectname, 'aperture')},
			    {'code':'exposure',        'label':'Exposure', 'values': ['1','2','3','4','5','6']}
			]
		self._applyRowDefaults(config)

		return config