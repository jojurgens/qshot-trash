
import sys
import qshot
from qshot import api, constants as c
from  qshot.qt import Qt
import qshot.qt.qthelpers as qth
import qshot.qt.QtGui as q
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
from qshot.qt.widgets import lineEdit2 as lineEdit
import qshot.entities.shot.page.shot_sidebox_shotdata_legacy as legacy

from qshot import loggers
LOG = loggers.getLogger(__name__)
TEXT_SEARCH = False

class Box_ShotData(sidebar_box2.ComboFilterBox):
	_log = loggers.getLogger('qshot.gui.SIDEBAR.Box_ShotData')

	def __init__(self, *args, **kwargs):
		super(Box_ShotData, self).__init__(*args, **kwargs)

		self._project = self.config_page['project']
		self._project_id = self.config_page['project']['id']
		self.setToolTip('%s (ComboRows) - %s' % (self, __file__))

	@property
	def _API2_ASSETQUERY(self):
		app = qshot.get_app(self)
		return (
			qshot._API2_assetquery
			and qshot._API2_SWITCH
			and app.preferences2018.get('api2', False)
		)

	def buildBox(self):
		self._log.nag('')
		super(Box_ShotData, self).buildBox()

		self._buildTagsRow()
		self.mainLayout.insertWidget(0, self.TAGS_2016)

	def _getFilterRowConfigs(self):
		"""Config for what combos to show in box"""
		prj = self.config_page['project']

		filterRowConfigs = []
		assets = api.cache.AssetCache2.get(prj['id'])
		assets_by_type = {}
		for ass in assets:
			# Quick hack to not get too many combos on some projects
			if prj['code']=='hakkebakke' and ass['type'].lower().startswith('prop'):
				asstype = 'Prop'
			else:
				asstype = ass['type']
			assets_by_type.setdefault(asstype.capitalize(), [])
			assets_by_type[asstype.capitalize()].append(ass)

		other = [] # hack
		for typ in sorted(assets_by_type.keys()):
			if (
				prj['code'] == 'kutoppen2'
				and str(typ).lower() in ('colourkeys', 'elements', 'mattpaint', 'mattepaint')
			) or (
				prj['code'] == 'knutsen2' and str(typ).lower() in ('2d_anim', 'mattepaint')
			):
				# Another quick hack to not get too many combos on some projects
				other.extend(assets_by_type[typ])
				other.append('')
			elif typ and 'test' not in typ.lower() and assets_by_type[typ]:
				filterRowConfigs.append({
					'code': 'assets:%s' % typ,
					'label': typ.capitalize(),
					'operator': ['contains','not_contains'],
					'values': sorted(assets_by_type[typ], key=lambda x: x['code'].lower())})
		if other:
			other.pop(-1)
			filterRowConfigs.append({
				'code': 'assets:other',
				'label': 'Other',
				'operator': ['contains','not_contains'],
				'values': other})

		if prj['code'] == 'kardemommeby':
			slatenames = qshot.api.execute_query(
				'Select code FROM Slate'
				' WHERE projectname="Kardemommeby" AND status NOT IN ("purg", "purged")'
				' AND retired=0'
			)
			slatenames = sorted([x['code'] for x in slatenames])
			filterRowConfigs.append({
				'code': 'slatenames',
				'label':'Slates',
				'operator': ['contains','not_contains'],
				'values': slatenames,
				'checkableCombo': False,
				'editableCombo': True
				})

		for entry in filterRowConfigs:
			# Searching for records with or without given values is too hard on Asset search
			entry['anyNoneClauses'] = False
		self._applyRowDefaults(filterRowConfigs)
		return filterRowConfigs

	# Widgets for searching text. Not in use, but we may reimplement this at some point
	if TEXT_SEARCH:
		_textSearchColumns = [
			['Title',       'title'],
			['Description', 'description'],
			['Location',    'location'],
			['Time of Day', 'time_of_day']
		]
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

	def _buildTagsRow(self):
		from qshot.api import cache as api_cache
		tags = api_cache.TagCacheOld.get_tags(
			self.config_page['page_type'],
			self.config_page.project['id']
		)

		tagstrings = [{'code': t, 'id': t} for t in tags]

		rowConfig = dict(
			code = 'tagstr',
			label = 'Tags',
			operator = ['is','is_not'],
			values = tagstrings,
			active = True,
			viewWidth = None,
			anyNoneClauses = False,
			checkableCombo = True
		)
		self._applyRowDefaults(rowConfig)

		# Alvaro's vfx request - separate filter combo for tags starting with "vfx_"
		self.TAGS_2016 = self._buildComboWidget(rowConfig)

		if self.config_page.projectname=='solan3': # dbconfig
			vfx_tagstrings = [{'code': t, 'id': t}
				          for t in tags if t.lower().startswith('vfx')]
			rowConfigVfx = rowConfig.copy()
			rowConfigVfx.update({
				'code': 'tagstr',
				'label': 'Vfx',
				'values': vfx_tagstrings,
				'operator': ['is','is_not'],
				'viewWidth': None
			})

			self.TAGS_2016_vfx = self._buildComboWidget(rowConfigVfx)

	def getGuiValues(self):
		"""Gathers up all data from gui that is needed in order to save/restore
		settings and build filters"""
		# FixMe: There's a lot of overlap between getGuiValues, getCondition and _getClearableComboFilters

		# Get the ClearableCombo values
		values = super(Box_ShotData, self).getGuiValues()

		# get additional values for textSearch, textSearchColumns, tagstr
		if hasattr(self, 'textSearch'):
			if TEXT_SEARCH:
				values['textSearch'] = {
					'code': 'textSearch',
					'operator': 'contains',
					'value': self.textSearch.text()}

				values['textSearchColumns'] = {
					'code': 'textSearchColumns',
					'isFilter': False,
					'value': qth.getComboValue(self.textSearchColumns)}
			else:
				qshot.RAISE_HELL('eh, i thought this was deprecated...')

		if hasattr(self, 'f_tagstr'):
			tags = self.f_tagstr.getValue()
			# Custom hack for Solan3 tags - we have two tag categories there
			if self.config_page.projectname=='solan3': # dbconfig
				tags = self.TAGS_2016.getValue() + self.TAGS_2016_vfx.getValue()

			values['tagstr'] = {
		        'code': 'tagstr',
		        'enabled': True,
		        'negate': False,
		        'operator': 'contains' if self.f_tagstr.operator=='is' else 'not_contains', # blaaarrggh
		        'value': tags}
		return values

	def clearSelection(self, blockSignals=False):
		if TEXT_SEARCH and hasattr(self, 'textSearchColumns'):
			textSearch = qth.getValue(self.textSearchColumns)

		super(Box_ShotData, self).clearSelection(blockSignals)

		if TEXT_SEARCH and hasattr(self, 'textSearchColumns'):
			# Restore value in TextSearch combo
			qth.setComboValue(self.textSearchColumns, textSearch, True)

	def getCondition(self, caller='?'):
		if not self._API2_ASSETQUERY:
			return legacy.getCondition(self, caller)

		# FixMe: There's a lot of overlap between getGuiValues, getCondition and _getClearableComboFilters
		LOG.nag('')

		entries = []
		asset_condition, other_filters = self._getClearableComboFilters(caller)
		if asset_condition:
			entries.append(asset_condition)
		if other_filters:
			entries.extend(other_filters)
		del asset_condition, other_filters

		# filter refactor $2017-07-11-multiChoiceCombo
		if TEXT_SEARCH and hasattr(self, 'textSearch'):
			searchText = self.textSearch.text()
			if searchText:
				name = qth.getValue(self.textSearchColumns)
				code = [x for n, x in self._textSearchColumnNames if n==name][0]

				if searchText=='/':
					entries.append([code, 'is_null', None])
				else:
					entries.append([code, 'contains', searchText])

		# filter refactor $2017-07-11-multiChoiceCombo
		if hasattr(self, 'TAGS_2016'):
			TAGS_2016 = self._getClearableComboFilters_tags(self.TAGS_2016)
			if TAGS_2016:
				entries.append(TAGS_2016)

		if hasattr(self, 'TAGS_2016_vfx'):
			# Alvaro's vfx tag filters
			TAGS_2016_vfx = self._getClearableComboFilters_tags(self.TAGS_2016_vfx)
			if TAGS_2016_vfx:
				entries.append(TAGS_2016_vfx)

		if entries:
			filters = {
				'operator': 'all',
				'-hello/Box_SmShotData.getCondition': ('3iu393wuh9', self.objectName()),
				'conditions': entries
			}
		else:
			filters = {}
		return filters

	def _getClearableComboFilters_doTheGetting(self):
		values = {}
		for k in [x['code'] for x in self.filterRowConfigs()]:
			widget = getattr(self, 'f_'+k)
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

	def _getClearableComboFilters(self, caller=''):
		# FixMe: There's a lot of overlap between getGuiValues, getCondition and _getClearableComboFilters
		# Removed a lot of redundant code; last seen in 931da36ed15d69fad13457882163d2f0ddff2656
		_dont_log = caller in ('hasFilters', 'save_settings>setToolTip')
		if not _dont_log:
			LOG.nag('')

		entries = self._getClearableComboFilters_doTheGetting()
		asset_include = []
		asset_exclude = []
		other_filters = []

		if entries:
			for i, entry in enumerate(entries):
				code, operator, values = entry
				if code=='same_as':
					# stop motion legacy column
					if values:
						values = [x['id'] for x in values] if len(values)>1 else values[0]['id']
						other_filters.append(['shotgroup_id', operator, values])
				elif values:
					if (
						code.startswith('assets:')
						or code in ('sm_puppet', 'sm_prop_anim', 'location') # stop motion legacy
					):
						if operator in ('is', 'contains'):
							asset_include.extend([x['id'] for x in values])
						else:
							asset_exclude.extend([x['id'] for x in values])
					else:
						other_filters.append(entry)

		if asset_include or asset_exclude:
			asset_condition = {
				'conditions': [],
				c.JOIN_PATH: 'assets.Asset',
				'operator': 'all'
			}
			if asset_include:
				asset_condition['conditions'].append(['id', 'is', asset_include])
			if asset_exclude:
				asset_condition['conditions'].append(['id', 'is', asset_exclude])
		else:
			asset_condition = {}

		if not _dont_log:
			if asset_condition:
				LOG.nag('ShotData asset_condition: %s' % asset_condition)
			if other_filters:
				LOG.nag('ShotData other_filters: %s' % other_filters)
		return asset_condition, other_filters


	def appPrefs_boxApplyState(self, *args, **kwargs): # self._appPrefsPassToBox, self.objectName()
		super(Box_ShotData, self).appPrefs_boxApplyState(*args, **kwargs)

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

		for k, (operator, value) in values.items():
			if value not in ('', None):
				entries.append([k, operator, value])
		return entries[0] # bug hack boom


# ToDO:
# getGuiValues gives us data like this:
"""
{'code': 'time_of_day',
'enabled': True,
'operator': 'is',
'value': [{'bobby': None,
		   'checkable': True,
		   'checked': False,
		   'code': u'Evening (semi-dramatic)',
		   'icon': None,
		   'id': None,
		   'name': u'Evening (semi-dramatic)',
		   'shortName': None,
		   'type': None}]}


# While _getClearableComboFilters gives us this:

['time_of_day',
'is',
[{'bobby': None,
  'checkable': True,
  'checked': False,
  'code': u'Evening (semi-dramatic)',
  'icon': None,
  'id': None,
  'name': u'Evening (semi-dramatic)',
  'shortName': None,
  'type': None}]]


# This format might be better (but need to modify setting prefs as well then):

{
'code': x['code'],
'operator': x['operator'],
'value': [y['code'] for y in x['value']],
'enabled': x['enabled']
}

{'code': 'time_of_day',
 'enabled': True,
 'operator': 'is',
 'value': [u'Evening (semi-dramatic)']}
 """
