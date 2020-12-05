from __future__ import print_function

import qshot
from qshot import api
import qshot.qt.qthelpers as qth
from  qshot.qt import QtGui, QtCore, Qt
import qshot.qt.QtGui as q
import qshot.lib.debug
import qshot.api.query_custom as query_custom
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
from qshot.qt.widgets import lineEdit2 as lineEdit
from qshot.qt.widgets.separator import Separator
import qshot.entities.shot.form_old.config as shotform_config_old
import qshot.entities.shot.form.config as shotform_config

import qshot.loggers2 as _loggers
LOG = _loggers.getLogger(_loggers.getLogName(__file__))


class Box_SlateData(sidebar_box2.ComboFilterBox):
	_info, _debug, _debug2, _debug3 = _loggers._make_sidebar_loggers('sidebar.Box_SlateData')

	def __init__(self, *args, **kwargs):
		projectname = kwargs['config_page']['projectname']
		#if kwargs['config_page'].get('has_shotform_2020') or projectname=='kardemommeby': # this was failing on Kardemomme Gallery page
		if projectname in (qshot.KARDEMOMMEBY, 'momme'): # this was failing on Kardemomme Gallery page
			self.shotform_conf = shotform_config.getPageConfig(projectname)
		else:
			self.shotform_conf = shotform_config_old.getPageConfig(projectname)
		super(Box_SlateData, self).__init__(*args, **kwargs)
		self._project = self.config_page['project']
		self._project_id = self.config_page['project']['id']
		self.setToolTip('%s (ComboRows) - %s' % (self, __file__))
		self._textSearchColumnNames = self.shotform_conf.TEXTSEARCH_COLUMNS

	def buildBox(self):
		self._log.nag('')
		super(Box_SlateData, self).buildBox()
		# Text search combo
##		if not (self.config_page['project']['code'] == 'sabeltann'
##		        and self.config_page['page_type']=='Shot'):
##			self._buildTextSearchWidget()
			#self.mainLayout.addWidget(Separator(self))

##		# Tags
##		project_id = self.parent().config_page.project['id']
##		self._buildTagsRow()
##		self.mainLayout.insertWidget(0, self.TAGS_2016)

	def _getFilterRowConfigs(self):
		"""Config for what combos to show in box"""
		prj = self.config_page['project']
##		if prj['code']=='kutoppen':
##			filterRowConfigs = []
##		elif prj['code']=='elias':
##			filterRowConfigs =  [
##				{'code':'sm_puppet', 'label':'Chars', 'operator': ['contains','not_contains'],
##			     'values': self.shotform_conf.PUPPETS2 }]
##		elif prj['code']=='sabeltann':
##			filterRowConfigs = [
##				{'code': 'sm_puppet',       'label': 'Char',        'operator': ['contains','not_contains'],     'values': self.shotform_conf.PUPPETS2},
##				{'code': 'sm_prop_anim',    'label': 'Prop',        'operator': ['contains','not_contains'],     'values': self.shotform_conf.PROPS2},
##				{'code': 'location',        'label': 'Set',         'operator': ['contains','not_contains'],     'values': self.shotform_conf.SETS2},
##				{'code': 'assets:setdress', 'label': 'SetDress',    'operator': ['contains','not_contains'],     'values': self.shotform_conf.SETDRESS},
##				{'code': 'assets:vehicles', 'label': 'Vehicles',    'operator': ['contains','not_contains'],     'values': self.shotform_conf.VEHICLES},
##				{'code': 'assets:vfx',      'label': 'Vfx',         'operator': ['contains','not_contains'],     'values': self.shotform_conf.VFX}]
##		elif prj['technique'] == 'Stop Motion':
##			filterRowConfigs =  [
##				{'code':'location'       , 'label':'Set'          , 'operator': ['contains','not_contains'],     'values': self.shotform_conf.SETS2 },
##				{'code':'sm_puppet'      , 'label':'Puppet'       , 'operator': ['contains','not_contains'],     'values': self.shotform_conf.PUPPETS2 },
##				{'code':'sm_prop_anim'   , 'label':'Prop'         , 'operator': ['contains','not_contains'],     'values': self.shotform_conf.PROPS2 },
##				#{'code':'sm_puppet_count', 'label':'Pup. Count'   , 'operator': ['is','is_not'],                 'values': map(str, range(0,15)) },
##				#{'code':'sm_passes'     , 'label':'Layers'       , 'operator': ['contains','not_contains'],     'values': self.shotform_conf.LAYERS },
##				{'code':'time_of_day'    , 'label':'Time of Day'  , 'operator': ['is','is_not'],                 'values': self.shotform_conf.TIME_OF_DAY },
##				{'code':'same_as'        , 'label':'Same As'      , 'operator': ['is','is_not'],                 'values': self.shotform_conf.SAME_AS},
##			]
##			if prj['code']==qshot.KARDEMOMMEBY:
##				filterRowConfigs[1]['label'] = 'Char'
##		else:
		if 1:
			op_is = ['is','is_not']
			op_contains = ['contains','not_contains']
			filterRowConfigs = []
##			assets = api.cache.AssetCache2.get(prj['id'])
			assets = api.execute_query(("SELECT id, code, type from Asset"
									   " WHERE projectname='kardemommeby'"
									   " AND type='set' AND code NOT LIKE 'cg_%'"
									   " AND code NOT LIKE 'tte_%'"
									   " ORDER BY code"))
			for ass in assets:
				ass['name'] = ass['code']

			filterRowConfigs.append({
				'code': 'assetnames',
				'label': 'Sets',
				'operator': op_contains,
				'values': assets})


			prj_id = self.config_page['project']['id']
			filterRowConfigs.append({'code': 'time_of_day','label': 'T. of Day',       'operator': op_is,
									 'values': api.GigaCache.get_columnvalues('Slate', 'time_of_day', prj_id)})
			filterRowConfigs.append({'code': 'moco',      'label': 'MoCo',       'operator': op_is, 'values': ['Yes', 'No']})
			filterRowConfigs.append({'code': 'unit',      'label': 'Unit',       'operator': op_is, 'values': map(str, range(1,5))})
			filterRowConfigs.append({'code': 'shotcount', 'label': 'Shot Count', 'operator': op_is, 'values': map(str, range(1,25))})
			filterRowConfigs.append({'code': 'takecount', 'label': 'Take Count', 'operator': op_is, 'values': map(str, range(1,25))})
			filterRowConfigs.append({'code': 'rotate',    'label': 'Rotate', 'operator': op_is, 'values': ['0', '180']})
##			filterRowConfigs.append({'code': 'lens',      'label': 'Focal Lngth','operator': op_contains,
##									 'values': map(str, [14, 18, 20, 24, 28, 35, 45, 50, 55, 60, 85, 105, 135])})

##			assets_by_type = {}
##			for ass in assets:
##				assets_by_type.setdefault(ass['type'].capitalize(), [])
##				assets_by_type[ass['type'].capitalize()].append(ass)

##			other = [] # hack
##			for typ in sorted(assets_by_type.keys()):
##				if ((prj['code']=='kutoppen2' and str(typ).lower() in ('colourkeys', 'elements', 'mattpaint', 'mattepaint'))
##					or (prj['code']=='knutsen2' and str(typ).lower() in ('2d_anim', 'mattepaint'))):
##					# Quick hack to not get too many combos on some projects
##					## SELECT projectname, type, COUNT(id) FROM asset WHERE projectname IN ('sabeltann', 'kutoppen2', 'knutsen2', 'kardemommeby') GROUP BY projectname, type
##					other.extend(assets_by_type[typ])
##					other.append('')
##				elif typ and 'test' not in typ.lower() and assets_by_type[typ]:
##					filterRowConfigs.append({
##						'code': 'assets:%s' % typ,
##						'label': typ.capitalize(),
##						'operator': ['contains','not_contains'],
##						'values': sorted(assets_by_type[typ], key=lambda x: x['code'].lower())})
##			if other:
##				other.pop(-1)
##				filterRowConfigs.append({
##					'code': 'assets:other',
##					'label': 'Other',
##					'operator': ['contains','not_contains'],
##					'values': other})

##		for entry in filterRowConfigs:
##			# Searching for records with or without given values is too hard on Asset search
##			entry['anyNoneClauses'] = False
		self._applyRowDefaults(filterRowConfigs)
		return filterRowConfigs

	def _buildTextSearchWidget(self):
		self.textSearchColumns = q.QComboBox()
		self.textSearchColumns.setObjectName(self.objectName()+'/textSearchColumns-82382')
		self.textSearchColumns.setFocusPolicy(Qt.NoFocus)
		for name, code in self._textSearchColumnNames:
			self.textSearchColumns.addItem(name)
		row = self._add_label_widget_pair('Search Text', self.textSearchColumns)

		# text search ClearableLineEdit
		self.textSearch = lineEdit.FunkyLineEdit(self)
		self.textSearch.setPlaceholderText('Text search')
		self.textSearch.funkyTextEditDone.connect(lambda *x: self.onChanged())
		self.mainLayout.addWidget(self.textSearch)
		self.widgets.append(self.textSearch)

		def onChangeSearchColumn(*x):
			self._log.debug('')
			if self.textSearch.text():
				self.onChanged()
		self.textSearchColumns.currentIndexChanged.connect(onChangeSearchColumn)

		for widget in (row, row.label, self.textSearch, self.textSearchColumns):
			tip = qshot.gui.tooltips.shot_sidebar_shotdata_textsearch
			widget.setToolTip(tip)
			widget.setStatusTip(qshot.gui.tooltips.strip_html(tip))

##	def _buildTagsRow(self):
##		import qshot.api.cache as api_cache
##		tags = api_cache.TagCache.get_tags(self.config_page['page_type'],
##										   self.config_page.project['id'])
##
##		if self.config_page.projectname=='solan3':
##			# Alvaro's Vfx tags hack
##			tagstrings = [{'code': t, 'id': t}
##				          for t in tags if not t.lower().startswith('vfx')]
##		else:
##			tagstrings = [{'code': t, 'id': t} for t in tags]
##
##		rowConfig = dict(code = 'tagstr',
##			             label = 'Tags',
##			             operator = ['is','is_not'],
##			             values = tagstrings,
##			             active = True,
##			             viewWidth = None,
##			             anyNoneClauses = False,
##			             checkableCombo = True)
##		self._applyRowDefaults(rowConfig)
##
##		# Alvaro's vfx request - separate filter combo for tags starting with "vfx_"
##		self.TAGS_2016 = self._buildComboWidget(rowConfig)
##
####		if self.config_page.projectname=='solan3': # dbconfig
####			vfx_tagstrings = [{'code': t, 'id': t}
####				          for t in tags if t.lower().startswith('vfx')]
####
####			rowConfigVfx = rowConfig.copy()
####			rowConfigVfx.update({'code': 'tagstr',
####				                 'label': 'Vfx',
####				                 'values': vfx_tagstrings,
####				                 'operator': ['is','is_not'],
####				                 'viewWidth': None})
####
####			self.TAGS_2016_vfx = self._buildComboWidget(rowConfigVfx)

	def getGuiValues(self):
		"""Gathers up all data from gui that is needed in order to save/restore
		settings and build filters"""
		# Get the ClearableCombo values
		values = super(Box_SlateData, self).getGuiValues()

		# get additional values for textSearch, textSearchColumns, tagstr
		if hasattr(self, 'textSearch'):
			values['textSearch'] = {
				'code': 'textSearch',
				'operator': 'contains',
				'value': self.textSearch.text()}

			values['textSearchColumns'] = {
				'code': 'textSearchColumns',
				'isFilter': False,
				'value': qth.getComboValue(self.textSearchColumns)}

		if hasattr(self, 'f_tagstr'):
			tags = self.f_tagstr.getValue()
			# Custom hack for Solan3 tags - we have two tag categories there
			if self.config_page.projectname=='solan3': # dbconfig
				tags = self.TAGS_2016.getValue() + self.TAGS_2016_vfx.getValue()

			values['tagstr'] = {
		        'code': 'tagstr',
		        'enabled': True,
		        'negate': False,
		        'operator': 'contains',
		        'value': tags}
		return values

	def clearSelection(self, blockSignals=False):
		if hasattr(self, 'textSearchColumns'):
			textSearch = qth.getValue(self.textSearchColumns)
		super(Box_SlateData, self).clearSelection(blockSignals)
		if hasattr(self, 'textSearchColumns'):
			# Restore value in TextSearch combo
			qth.setComboValue(self.textSearchColumns, textSearch, True)

	def getCondition(self, caller='?'):
		LOG.nag('')
		entries = []

		# Get filters for assets
		asset_entries, other_filters = self._getClearableComboFilters(caller)
		if other_filters:
			entries.extend(other_filters)

##		if asset_entries and caller=='hasFilters':
##			# Just return som dummy data to assert that filters are active
##			return {'foo': 'barf'}
		if asset_entries and caller!='save_settings>setToolTip':
			assnams = [x['code'] for x in asset_entries[0][2]]
			if len(assnams)==1:
				entries.append(['assetnames', 'contains', assnams])
			else:
				entries.append({
					'operator': 'all',
					'hello': 'ksjwdjwsiw-2u',
					'conditions': [['assetnames', 'contains', assn] for assn in assnams]
					})

##			# should have and/or toggle here
##			LOG.nag('Asset filter hack - call query_custom.filter_shots_by_assets')
##			entries = query_custom.filter_shots_by_assets(filters=asset_entries,
##														  project_id=self._project_id,
##														  previous_result=None,
##														  caller=caller)

##		# filter refactor $2017-07-11-multiChoiceCombo
##		if hasattr(self, 'textSearch'):
##			searchText = self.textSearch.text()
##			if searchText:
##				name = qth.getValue(self.textSearchColumns)
##				code = [c for n,c in self._textSearchColumnNames if n==name][0]
##
##				if searchText=='/':
##					entries.append([code, 'is_null', None])
##				else:
##					entries.append([code, 'contains', searchText])

##		# filter refactor $2017-07-11-multiChoiceCombo
##		if hasattr(self, 'TAGS_2016'):
##			TAGS_2016 = self._getClearableComboFilters_tags(self.TAGS_2016)
##			if TAGS_2016:
##				entries.append(TAGS_2016)
##
##		if hasattr(self, 'TAGS_2016_vfx'):
##			# Alvaro's vfx tag filters
##			TAGS_2016_vfx = self._getClearableComboFilters_tags(self.TAGS_2016_vfx)
##			if TAGS_2016_vfx:
##				entries.append(TAGS_2016_vfx)

		if entries:
			for e in entries:
				for x in e[2]:
					if x['code']=='Yes':
						x['code'] = True
					if x['code']=='No':
						x['code'] = False
			filters = {
				'operator': 'all',
				'-hello/Box_SmShotData.getCondition': ('3iu393wuh9', self.objectName()),
				'conditions': entries
			}
		else:
			filters = {}

		if filters and caller not in ('hasFilters','save_settings>setToolTip'):
			print('Box_SmShotData.filters:')
			import pprint
			pprint.pprint(filters)
		return filters

	def _getClearableComboFilters(self, caller=''):
		# Removed a lot of rdundant code; last seen in 931da36ed15d69fad13457882163d2f0ddff2656
		_dont_log = caller in ('hasFilters','save_settings>setToolTip')
		if not _dont_log: LOG.nag('')

		def getClearableComboFilters(self):
			values = {}
			for k in [x['code'] for x in self.filterRowConfigs()]:
				widget = getattr(self, 'f_'+k)
				operator = 'is'
				if hasattr(widget, 'operator'):
					operator = widget.operator
				else:
					operator = 'is'
				value = widget.getValue()
				if value=='yes':
					value = True
				elif value == 'no':
					value = False
				values[k] = [operator, value]

			entries = []
			for k, (operator, value) in values.items():
				if value not in ('',None):
					entries.append([k, operator, value])
			return entries

		entries = getClearableComboFilters(self)

		asset_filters = []
		other_filters = []

		if entries:
			for i, entry in enumerate(entries):
				code, operator, values = entry
				if code=='same_as':
					if values:
						values = [x['id'] for x in values] if len(values)>1 else values[0]['id']
						other_filters.append(['shotgroup_id', operator, values])
				elif values:
##					if (code in ('sm_puppet', 'sm_prop_anim', 'location') or code.startswith('assets:')):
##						# Fixed Hugo's request (no idea what it was, 2017-07-11)
##						if operator in ('is', 'contains'):
##							##assets_contains.extend(values)
##							asset_filters.append(['assets', 'contains', values])
##						else:
##							##assets_not_contains.extend(values)
##							asset_filters.append(['assets', 'not_contains', values])
##					else:
						other_filters.append(entry)

		if not _dont_log:
			if asset_filters:
				LOG.nag('ShotData asset filters: %s' % asset_filters)
			if other_filters:
				LOG.nag('ShotData other filters: %s' % other_filters)
		return asset_filters, other_filters

	def appPrefs_boxApplyState(self, *args, **kwargs): # self._appPrefsPassToBox, self.objectName()
		if qshot.debug.PRINTING.Box_ShotData_applyPrefs and self._appPrefsPassToBox:
			print('\nBox_shotData: <%s> #9389202823' % self.objectName())
			print('-hello/Box2._getSettingsData: %s'
			      % self._appPrefsPassToBox.get('-hello/Box2._getSettingsData'))
			for k, v in self._appPrefsPassToBox.items():
				if isinstance(v, dict):
					print('   {:.<15}{}'.format(k, v['value']))
		super(Box_SlateData, self).appPrefs_boxApplyState(*args, **kwargs)

	def _getClearableComboFilters_tags(self, widget):
		LOG.nag('')

		values = {}
		if hasattr(widget, 'operator'):
			operator = widget.operator
		else:
			operator = 'is'

		value = widget.getValue()
		if not value:
			return []

		value = [x['code'] for x in value]
		if value=='yes':
			value = True
		elif value == 'no':
			value = False
		values['tagstr'] = [operator, value]

		entries = []
		url = []

		for k, (operator, value) in values.items():
			if value not in ('',None):
				entries.append([k, operator, value])
		return entries[0] # bug hack boom
