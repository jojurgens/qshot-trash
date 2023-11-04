from __future__ import print_function

import qshot
from qshot import api
import qshot.qt.qthelpers as qth
from  qshot.qt import QtGui, QtCore, Qt
import qshot.qt.QtGui as q
import qshot.api.query_custom as query_custom
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
from qshot.qt.widgets import lineEdit2 as lineEdit
from qshot.qt.widgets.separator import Separator
import qshot.entities.shot.form.config.old as shotform_config_old
import qshot.entities.shot.form.config as shotform_config

from qshot import loggers
LOG = loggers.getLogger(__name__)


class Box_ShotData(sidebar_box2.ComboFilterBox):
	""" Allows users to filter shots based on various criteria such as
	assets, tags, and text search. The class extends ``ComboFilterBox`` and
	provides additional functionalities specific to shot data filtering.

	**ChatGPT docs**. Not verified! Thse comments are for the Qshot 4 version of this widget, which is slighty better.

	Constructs filter widgets, gathering user input from these widgets, and
	builds the corresponding filter conditions to be used in querying shot
	data. The filters can include asset types, specific assets, tags, and
	text-based search criteria.

	Data Flow when Constructing Filters:
	- When ``getCondition`` is called, it first collects gui values with ``getGuiValues``.
	  It then uses these values to construct the filter conditions.
	- Filters are divided into asset conditions and other filters in ``_getClearableComboFilters``.
	- Asset conditions are constructed to include or exclude specific assets.
	- Other filters include tags and text search criteria.
	- The final filter condition is a combination of asset conditions and other filters,
	  which can then be used to query the shot data.

	Note:
	- This class retains support for features like text search, which might not
	  be frequently used currently.
	- Some functionalities are project-specific, with hacks and configurations based
	  on project codes (e.g., 'hakkebakke', 'kutoppen2', etc.).
	"""
	_log = loggers.getLogger('qshot.gui.SIDEBAR.Box_ShotData')

	def __init__(self, *args, **kwargs):
		projectname = kwargs['config_page']['projectname']
		if projectname in (qshot.KARDEMOMMEBY, 'momme'): # this was failing on Kardemomme Gallery page
			self.shotform_conf = shotform_config.getPageConfig(projectname)
		else:
			self.shotform_conf = shotform_config_old.getPageConfig(projectname)
		super(Box_ShotData, self).__init__(*args, **kwargs)
		self._project = self.config_page['project']
		self._project_id = self.config_page['project']['id']
		self.setToolTip('%s (ComboRows) - %s' % (self, __file__))
		self._textSearchColumnNames = self.shotform_conf.TEXTSEARCH_COLUMNS

	def buildBox(self):
		"""Builds the UI components for the Box_ShotData.

		- Calls the superclass ``buildBox`` to set up the basic UI.
		- Builds the tags row by calling ``_buildTagsRow`` and inserts it into the main layout.
		- If text search is enabled, builds the text search widget by calling ``_buildTextSearchWidget``.
		"""
		self._log.nag('')
		super(Box_ShotData, self).buildBox()
		# Text search combo
##		if not (self.config_page['project']['code'] == 'sabeltann'
##		        and self.config_page['page_type']=='Shot'):
##			self._buildTextSearchWidget()
			#self.mainLayout.addWidget(Separator(self))

		# Tags
		project_id = self.parent().config_page.project['id']
		self._buildTagsRow()
		self.mainLayout.insertWidget(0, self.TAGS_2016)

	def _getFilterRowConfigs(self):
		"""Constructs the configuration for filter rows (combination boxes) to be displayed in the UI.

        - Fetches all assets associated with the project using the AssetCache2
        - and organizes assets them by type (char, prop, set, etc).
        - Constructs ``filterRowConfigs``, a list of dicts representing a filter row configuration.
            - Each configuration includes codes, labels, operators, and values (the assets themselves).
        - For 'kardemommeby', a 'Slates' filters is added.
        - Disables any/none clauses for asset searches as they are too hard on the
          asset search functionality.
        - Applies default settings to each filter row configuration using ``_applyRowDefaults``.
        - Returns the final ``filterRowConfigs``, which includes all the configurations
          for the filter widgets to be displayed.

        Note:
        - Applies project-specific hacks to limit the number of combos displayed for
          certain projects (e.g., 'hakkebakke', 'kutoppen2', 'knutsen2').

        The final ``filterRowConfigs`` may include entries like *'assets:Char',
        'assets:Crowd'*, etc., each with associated assets and configurations.
		It also includes all the individual assets, which is kind'a lame when you think about it::

            [ {
                 'anyNoneClauses': False,
                 'checkableCombo': True,
                 'code': 'assets:Char',
                 'editableCombo': False,
                 'label': 'Char',
                 'operator': ['contains', 'not_contains'],
                 'showClearButton': True,
                 'showOperatorButton': True,
                 'values': [
                     {'code': '_charDefault', 'entity_type': 'Asset', 'fetched': datetime.datetime(2024, 9, 30, 0, 58, 36, 668296),
                     'id': 13647, 'project': ProjectEntity(id=1476), 'project_id': 1476, 'projectname': '_charDefault',
                     'subtype': 'ignore', 'type': 'Char'}
                     ...
                   ],
                 'widgetType': 'combo',
                 'width': 135
              },
              {
			     'anyNoneClauses': False,
                 'checkableCombo': True,
                 'code': 'assets:Crowd',
            ...
            ]
		"""
		prj = self.config_page['project']
		if prj['code']=='kutoppen':
			filterRowConfigs = []
		elif prj['code']=='elias':
			filterRowConfigs =  [
				{'code':'sm_puppet', 'label':'Chars', 'operator': ['contains','not_contains'],
			     'values': self.shotform_conf.PUPPETS2 }]
		elif prj['code']=='sabeltann':
			filterRowConfigs = [
				{'code': 'sm_puppet',       'label': 'Char',        'operator': ['contains','not_contains'],     'values': self.shotform_conf.PUPPETS2},
				{'code': 'sm_prop_anim',    'label': 'Prop',        'operator': ['contains','not_contains'],     'values': self.shotform_conf.PROPS2},
				{'code': 'location',        'label': 'Set',         'operator': ['contains','not_contains'],     'values': self.shotform_conf.SETS2},
				{'code': 'assets:setdress', 'label': 'SetDress',    'operator': ['contains','not_contains'],     'values': self.shotform_conf.SETDRESS},
				{'code': 'assets:vehicles', 'label': 'Vehicles',    'operator': ['contains','not_contains'],     'values': self.shotform_conf.VEHICLES},
				{'code': 'assets:vfx',      'label': 'Vfx',         'operator': ['contains','not_contains'],     'values': self.shotform_conf.VFX}]
		elif prj['technique'] == 'Stop Motion':
			slatenames = qshot.api.execute_query('Select code FROM Slate'
												 ' WHERE projectname="Kardemommeby"'
												 ' AND status NOT IN ("purg", "purged")'
												 ' AND retired=0')
			slatenames = sorted([x['code'] for x in slatenames])
			filterRowConfigs =  [
				{'code':'location'       , 'label':'Set'          , 'operator': ['contains','not_contains'],     'values': self.shotform_conf.SETS2 },
				{'code':'sm_puppet'      , 'label':'Puppet'       , 'operator': ['contains','not_contains'],     'values': self.shotform_conf.PUPPETS2 },
				{'code':'sm_prop_anim'   , 'label':'Prop'         , 'operator': ['contains','not_contains'],     'values': self.shotform_conf.PROPS2 },
				#{'code':'sm_puppet_count', 'label':'Pup. Count'   , 'operator': ['is','is_not'],                 'values': map(str, range(0,15)) },
				#{'code':'sm_passes'     , 'label':'Layers'       , 'operator': ['contains','not_contains'],     'values': self.shotform_conf.LAYERS },
				{'code':'time_of_day'    , 'label':'Time of Day'  , 'operator': ['is','is_not'],                 'values': self.shotform_conf.TIME_OF_DAY },
				#{'code':'same_as'        , 'label':'Same As'      , 'operator': ['is','is_not'],                 'values': self.shotform_conf.SAME_AS},
				{'code':'slatenames'     , 'label':'Slates'       , 'operator': ['contains','not_contains'],      'values': slatenames, 'checkableCombo': False, 'editableCombo': True},
			]
			if prj['code']==qshot.KARDEMOMMEBY:
				filterRowConfigs[1]['label'] = 'Char'
		else:
			filterRowConfigs = []
			assets = api.cache.AssetCache2.get(prj['id'])
			assets_by_type = {}
			for ass in assets:
				assets_by_type.setdefault(ass['type'].capitalize(), [])
				assets_by_type[ass['type'].capitalize()].append(ass)

			other = [] # hack
			for typ in sorted(assets_by_type.keys()):
				if ((prj['code']=='kutoppen2' and str(typ).lower() in ('colourkeys', 'elements', 'mattpaint', 'mattepaint'))
					or (prj['code']=='knutsen2' and str(typ).lower() in ('2d_anim', 'mattepaint'))):
					# Quick hack to not get too many combos on some projects
					## SELECT projectname, type, COUNT(id) FROM asset WHERE projectname IN ('sabeltann', 'kutoppen2', 'knutsen2', 'kardemommeby') GROUP BY projectname, type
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

		for entry in filterRowConfigs:
			# Searching for records with or without given values is too hard on Asset search
			entry['anyNoneClauses'] = False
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

	def _buildTagsRow(self):
		"""
		Builds the tags row in the UI for filtering shots based on tags.

		- Retrieves tags using ``TagCacheOld.get_tags`` for the current page type and project.
		- Constructs ``tagstrings``, a list of dicts containing tag codes and IDs.
		- Defines ``rowConfig``, a configuration dict for the tags filter row.
			- Includes settings like code, label, operators, values, and widget behaviors.
		- Applies default settings to ``rowConfig`` using ``_applyRowDefaults``.
		- Builds the tags combo widget (``self.TAGS_2016``) using ``_buildComboWidget``.
		- For project 'solan3', implements a separate filter combo for tags starting with 'vfx_'.
			- Filters the tags to include only those starting with 'vfx'.
			- Copies and updates ``rowConfig`` to create ``rowConfigVfx`` for the VFX tags.
			- Builds the VFX tags combo widget (``self.TAGS_2016_vfx``) using ``_buildComboWidget``.
		"""
		from qshot.api import cache as api_cache
		tags = api_cache.TagCacheOld.get_tags(
			self.config_page['page_type'],
			self.config_page.project['id']
		)

		if self.config_page.projectname=='solan3':
			# Alvaro's Vfx tags hack
			tagstrings = [{'code': t, 'id': t}
				          for t in tags if not t.lower().startswith('vfx')]
		else:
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
		"""
		Gathers all data from the GUI necessary to save or restore settings and to build filters.

		- Calls the superclass ``getGuiValues`` to retrieve values from ClearableCombo widgets.
		- If text search is enabled and the ``textSearch`` widget exists:
			- Adds 'textSearch' and 'textSearchColumns' entries to the ``values`` dict.
			- Captures the text entered by the user and the selected search column.
		- If the 'f_tagstr' attribute exists (tags filter widget):
			- Retrieves the selected tags.
			- For project 'solan3', combines tags from both ``TAGS_2016`` and ``TAGS_2016_vfx``.
			- Constructs a 'tagstr' entry in ``values``, including code, operator, and selected values.
		- Returns the ``values`` dict containing all GUI values needed for filters.
		"""
		# FixMe: There's a lot of overlap between getGuiValues, getCondition and _getClearableComboFilters

		# Get the ClearableCombo values
		values = super(Box_ShotData, self).getGuiValues()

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
		        'operator': 'contains' if self.f_tagstr.operator=='is' else 'not_contains', # blaaarrggh
		        'value': tags}
		return values

	def clearSelection(self, blockSignals=False):
		"""
		Clears the current selection in all filter widgets.

		- If text search is enabled and the ``textSearchColumns`` widget exists:
			- Saves the current value of ``textSearchColumns`` before clearing.
		- Calls the superclass ``clearSelection`` to clear all selections.
		- Restores the value of ``textSearchColumns`` to maintain the selected search column after clearing other selections.
		"""
		if hasattr(self, 'textSearchColumns'):
			textSearch = qth.getValue(self.textSearchColumns)
		super(Box_ShotData, self).clearSelection(blockSignals)
		if hasattr(self, 'textSearchColumns'):
			# Restore value in TextSearch combo
			qth.setComboValue(self.textSearchColumns, textSearch, True)

	def getCondition(self, caller='?'):
		"""
        Constructs the filter conditions based on the current GUI selections to be used in querying shot data.

        - Checks if the new API2 asset query system should be used via ``_API2_ASSETQUERY``.
            - If not, delegates to the legacy ``getCondition`` method from ``legacy``.
        - Initializes an empty list ``entries`` to collect filter conditions.
        - Calls ``_getClearableComboFilters`` to separate asset conditions and other filters.
            - ``asset_condition`` contains conditions related to assets.
            - ``other_filters`` contains other conditions.
        - Appends ``asset_condition`` and ``other_filters`` to ``entries`` if they exist.
        - If text search is enabled and ``textSearch`` widget exists:
            - Retrieves the search text and selected column code.
            - Constructs a filter condition based on the search text.
        - If tags filters (``TAGS_2016`` and ``TAGS_2016_vfx``) are present:
            - Retrieves tag filter conditions using ``_getClearableComboFilters_tags``.
            - Appends them to ``entries``.
        - Constructs the final ``filters`` dict if there are any conditions in ``entries``.
            - Includes the operator ('all') and the collected conditions.
        - Returns the ``filters`` dict representing the combined filter conditions.

        Examples:
        - Filters with one asset and one tag selected might look like:
            {
                'conditions': [
                    {
                        'conditions': [['id', 'is', [13240]]],
                        'join_path': 'assets.Asset',
                        'operator': 'all',
                    },
                    ['tagstr', 'is', ['BATCH01']],
                ],
                'operator': 'all',
            }
        - Filters with text search might look like:
            {'conditions': [['sm_notes', 'contains', 'pinky_cursed\n']], 'operator': 'all'}
		"""
		# FixMe: There's a lot of overlap between getGuiValues, getCondition and _getClearableComboFilters
		LOG.nag('')
		entries = []

		# Get filters for assets
		__guiValues = self.getGuiValues()
		asset_entries, other_filters = self._getClearableComboFilters(caller)
		if other_filters:
			entries.extend(other_filters)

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
				   """

		# While _getClearableComboFilters gives us this:
		"""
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
		  """

		# This format might be better (but need to modify setting prefs as well then):
		"""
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

		if asset_entries and caller=='hasFilters':
			# Just return som dummy data to assert that filters are active
			return {'foo': 'barf'}
		elif asset_entries and caller!='save_settings>setToolTip':
			# should have and/or toggle here
			LOG.nag('Asset filter hack - call query_custom.filter_shots_by_assets')
			entries = query_custom.filter_shots_by_assets(filters=asset_entries,
														  project_id=self._project_id,
														  previous_result=None,
														  caller=caller)

		# filter refactor $2017-07-11-multiChoiceCombo
		if hasattr(self, 'textSearch'):
			searchText = self.textSearch.text()
			if searchText:
				name = qth.getValue(self.textSearchColumns)
				code = [c for n,c in self._textSearchColumnNames if n==name][0]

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

		##if filters and caller not in ('hasFilters','save_settings>setToolTip'):
		##	print('Box_SmShotData.filters:')
		##	import pprint
		##	pprint.pprint(filters)
		return filters

	def _getClearableComboFilters(self, caller=''):
		# FixMe: There's a lot of overlap between getGuiValues, getCondition and _getClearableComboFilters
		# Removed a lot of redundant code; last seen in 931da36ed15d69fad13457882163d2f0ddff2656
		_dont_log = caller in ('hasFilters','save_settings>setToolTip')
		if not _dont_log: LOG.nag('')

		def getClearableComboFilters(self):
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
					if (code in ('sm_puppet', 'sm_prop_anim', 'location') or code.startswith('assets:')):
						# Fixed Hugo's request (no idea what it was, 2017-07-11)
						if operator in ('is', 'contains'):
							##assets_contains.extend(values)
							asset_filters.append(['assets', 'contains', values])
						else:
							##assets_not_contains.extend(values)
							asset_filters.append(['assets', 'not_contains', values])
					else:
						other_filters.append(entry)

		if not _dont_log:
			if asset_filters:
				LOG.nag('ShotData asset filters: %s' % asset_filters)
			if other_filters:
				LOG.nag('ShotData other filters: %s' % other_filters)
		return asset_filters, other_filters

	def appPrefs_boxApplyState(self, *args, **kwargs): # self._appPrefsPassToBox, self.objectName()
		super(Box_ShotData, self).appPrefs_boxApplyState(*args, **kwargs)

	def _getClearableComboFilters_tags(self, widget):
		"""
		Processes a tags ClearableCombo widget to extract filter conditions for tags.

		- Logs the action using ``LOG.nag``.
		- Determines the operator from the widget, defaulting to 'is' if not present.
		- Retrieves the selected tags using ``getValue``.
		- Returns an empty list if no tags are selected.
		- Extracts the 'code' from each selected tag to create a list of tag codes.
		- Constructs a ``values`` dict with 'tagstr' as the key and a list of [operator, value].
		- Iterates over the ``values`` dict to create a list of entries.
			- Each entry is a list containing code, operator, and value.
		- Returns the first entry (since only one is expected for tags).

		Note:
		- The method includes a comment 'bug hack boom' indicating that returning ``entries[0]`` may be a workaround or temporary fix.
		"""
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
