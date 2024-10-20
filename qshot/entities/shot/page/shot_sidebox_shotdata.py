
import sys
import qshot
from qshot import api, constants as c
from qshot.api import query_custom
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
	"""Allows users to filter shots based on assets, tags, and text search.
	Constructs filter widgets, gathers user input from these widgets, and
	builds the filters to be used in querying shot data.

	Data Flow when Constructing Filters:
	- When ``getCondition`` is called, it first collects gui settings with
	``getGuiValues``. It then uses these values to construct the filter conditions.
	- Filters are divided into asset conditions and other filters by ``_getClearableComboFilters``.
	- Asset conditions are constructed to include or exclude specific assets.
	- The final filter  is a combination of asset conditions and
	  other filters (text, tags, etc).
	"""
	_log = loggers.getLogger('qshot.gui.SIDEBAR.Box_ShotData')

	def __init__(self, *args, **kwargs):
		super(Box_ShotData, self).__init__(*args, **kwargs)

		self._project = self.config_page['project']
		self._project_id = self.config_page['project']['id']
		self.setToolTip('%s (ComboRows) - %s' % (self, __file__))

	@property
	def _API2_ASSETQUERY(self):
		"""Determines whether to use the new API2. If disabled, the evil old
		shithack asset query spaghetti will be used."""
		app = qshot.get_app(self)
		return (
			qshot._API2_assetquery
			and qshot._API2_SWITCH
			and (
				app.preferences2018.get('api2', False)
				or qshot.__version__.startswith('4')
			)
		)

	def buildBox(self):
		"""Builds the UI components for the Box_ShotData.

		Most of the stuff is built as usual by the parent class' ``buildBox()`` method.
		This method adds tags row and text search (if enabled).
		"""
		self._log.nag('')
		super(Box_ShotData, self).buildBox()

		self._buildTagsRow()
		self.mainLayout.insertWidget(0, self.TAGS_2016)
		if TEXT_SEARCH:
			self._buildTextSearchWidget()

	# rest of these docstringa re the usual ChatGPT drivel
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

		filterRowConfigs = []
		assets = api.cache.AssetCache2.get(prj['id'])
		assets_by_type = {}
		for ass in assets:
			# For each asset, determine its type and organize assets by type.
			# Apply a quick hack for project 'hakkebakke' to limit the number of combos.
			if prj['code']=='hakkebakke' and ass['type'].lower().startswith('prop'):
				asstype = 'Prop' # dbconfig
			else:
				asstype = ass['type'].capitalize()
			assets_by_type.setdefault(asstype, [])
			assets_by_type[asstype.capitalize()].append(ass)

		other = [] # hack
		for typ in sorted(assets_by_type.keys()):
			if (
				prj['code'] == 'kutoppen2'
				and str(typ).lower() in ('colourkeys', 'elements', 'mattpaint', 'mattepaint') # dbconfig
			) or (
				prj['code'] == 'knutsen2' and str(typ).lower() in ('2d_anim', 'mattepaint') # dbconfig
			):
				# For certain projects and asset types, group them under 'Other' to reduce the number of combos.
				other.extend(assets_by_type[typ])
				other.append('')
			elif typ and 'test' not in typ.lower() and assets_by_type[typ]:
				# For valid asset types, create a filter row configuration.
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
			['Comments',    'sm_notes'],
			['Location',    'location'],
			['Time of Day', 'time_of_day']
		]
		def _buildTextSearchWidget(self):
			"""Builds the text search widget for the UI, allowing users to search text fields within shot data.

			- Creates a combo box (``self.textSearchColumns``) for selecting the column to search.
				- Populates it with options like *'Title', 'Description', 'Comments'*, etc.,
				  mapping to their respective field codes.
			- Creates a row (``_WidgetRow``) to hold the label 'Search Text' and the combo box.
			- Inserts the row into the main layout at the top.
			- Creates a custom line edit (``self.textSearch``) for entering the search text.
				- Sets placeholder text to 'Text search'.
				- Connects the ``funkyTextEditDone`` signal to trigger ``onChanged`` when the user finishes editing.
			- Inserts the text search line edit into the main layout.
			- Appends the line edit to the ``widgets`` list for later reference.
			- Defines ``onChangeSearchColumn`` to handle changes in the selected search column.
				- If there is text in the search line edit, it triggers ``onChanged`` to update filters.
			- Connects the ``currentIndexChanged`` signal of the combo box to ``onChangeSearchColumn``.
			- Sets tooltips and status tips for the widgets involved to provide user guidance.
			"""
			self.textSearchColumns = q.QComboBox()
			self.textSearchColumns.setObjectName(self.objectName()+'/textSearchColumns-82382')
			self.textSearchColumns.setFocusPolicy(Qt.NoFocus)
			for name, code in self._textSearchColumns:
				self.textSearchColumns.addItem(name)

			from qshot.gui.sidebar.sidebar_box2 import _WidgetRow
			row = _WidgetRow(self, 'Search Text', self.textSearchColumns)
			self.mainLayout.insertWidget(0, row)
##			self.widgets.append(widget)

			# text search ClearableLineEdit
			self.textSearch = lineEdit.FunkyLineEdit(self)
			self.textSearch.setPlaceholderText('Text search')

			self.textSearch.funkyTextEditDone.connect(lambda *x: self.onChanged())
			self.mainLayout.insertWidget(1, self.textSearch)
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
		"""Builds the tags row in the UI for filtering shots based on tags.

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
		"""Gathers all data from the GUI necessary to save or restore settings and to build filters.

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
		""" Clears the current selection in all filter widgets.

		- If text search is enabled and the ``textSearchColumns`` widget exists:
			- Saves the current value of ``textSearchColumns`` before clearing.
		- Calls the superclass ``clearSelection`` to clear all selections.
		- Restores the value of ``textSearchColumns`` to maintain the selected search column after clearing other selections.
		"""
		if TEXT_SEARCH and hasattr(self, 'textSearchColumns'):
			textSearch = qth.getValue(self.textSearchColumns)

		super(Box_ShotData, self).clearSelection(blockSignals)

		if TEXT_SEARCH and hasattr(self, 'textSearchColumns'):
			# Restore value in TextSearch combo
			qth.setComboValue(self.textSearchColumns, textSearch, True)

	def getCondition(self, caller='?'):
		"""Constructs the filter conditions based on the current GUI selections to be used in querying shot data.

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
		if not self._API2_ASSETQUERY:
			# Evil old idiot version, deprecating. This does an actual asset query
			# and gets the shot ids we need BEFORE we build the rest of the filters
			return legacy.getCondition(self, caller)

		# FixMe: There's a lot of overlap between getGuiValues, getCondition and _getClearableComboFilters
		LOG.nag('')

		# ToDo: We should probably always have asset in their own box. Would
		# make for cleaner code if we don\t have to mix together asset clauses
		# and other clauses, and we've already moved the tags to a separate box
		entries = []
		asset_condition, other_filters = self._getClearableComboFilters(caller)
		if asset_condition: # eg ``{'conditions': [['id', 'is', [12318]]], 'join_path': 'assets.Asset', 'operator': 'all'}``
			entries.append(asset_condition)
		if other_filters:
			entries.extend(other_filters)
		del asset_condition, other_filters

		# filter refactor $2017-07-11-multiChoiceCombo
		if TEXT_SEARCH and hasattr(self, 'textSearch'):
			searchText = self.textSearch.text()
			if searchText:
				name = qth.getValue(self.textSearchColumns)
				code = [x for n, x in self._textSearchColumns if n==name][0]

				if searchText=='/':
					entries.append([code, 'is_null', None])
				else:
					entries.append([code, 'contains', searchText])

		# filter refactor $2017-07-11-multiChoiceCombo
		if hasattr(self, 'TAGS_2016'):
			TAGS_2016 = self._getClearableComboFilters_tags(self.TAGS_2016)
			if TAGS_2016:
				entries.append(TAGS_2016) # eg ``['tagstr', 'is', ['BATCH01']]``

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

		# Example: Filters with one asset and one tag selected:
		"""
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
		"""
		# Or with text search:
		"""{'conditions': [['sm_notes', 'contains', 'pinky_cursed\n']], 'operator': 'all'}"""
		return filters

	def _getClearableComboFilters_doTheGetting(self):
		"""Retrieves the values from ClearableCombo widgets for constructing filter conditions.

        - Initializes an empty ``values`` dict.
        - Retrieves the filter row names from ``filterRowConfigs``.
        - Iterates over each filter row name:
            - Gets the corresponding widget (``f_<code>``) using ``getattr``.
            - Determines the operator from the widget, defaulting to 'is' if not present.
            - Gets the value selected in the widget using ``getValue``.
            - Converts 'yes'/'no' strings to boolean True/False.
            - Stores the operator and value in the ``values`` dict under the code.
        - Constructs a list of ``entries`` by iterating over the ``values`` dict.
            - Includes entries where the value is not empty or None.
            - Each entry is a list containing code, operator, and value.
        - Returns the ``entries`` list to be used in ``_getClearableComboFilters``.

        Example:
        - ``values`` may look like:
            {
                'assets:Char': [
                    'contains',
                    [{
                        'code': 'lindworm',
                        'id': 13240,
                        'type': 'Char',
                        ...
                    }],
                ],
                'assets:Crowd': ['contains', []],
                ...
            }
		"""
		values = {}
		fikterRowNames = [x['code'] for x in self.filterRowConfigs()] # ['assets:Char', 'assets:Crowd', 'assets:Prop', 'assets:Set', 'assets:Setdress', 'assets:Vehicle', 'assets:Vfx']
		for k in fikterRowNames:
			widget = getattr(self, 'f_'+k) # eg <ClearableComboWidget 'sabeltann2/...clearCombo-Vfx' at 0x2ea6d482088>
			if hasattr(widget, 'operator'):
				operator = widget.operator # eg 'contains'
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
			if value not in ('', None):
				entries.append([k, operator, value])
		return entries

	def _getClearableComboFilters(self, caller=''):
		"""Processes the ClearableCombo widgets to extract filter conditions for assets and other filters.

		- Checks if logging should be suppressed based on the caller.
		- Calls ``_getClearableComboFilters_doTheGetting`` to retrieve entries from the ClearableCombo widgets.
		- Initializes lists for ``asset_include``, ``asset_exclude``, and ``other_filters``.
		- Iterates over the entries:
			- For legacy 'same_as' code (stop motion), processes values to create 'shotgroup_id' filters.
			- For asset-related codes (starting with 'assets:' or specific legacy codes), populates ``asset_include`` or ``asset_exclude`` based on the operator.
			- For other codes, adds the entry to ``other_filters``.
		- Constructs ``asset_condition`` if there are assets to include or exclude:
			- Builds a conditions dict with 'id' filters for included or excluded assets.
			- Sets the join path to 'assets.Asset' and operator to 'all'.
		- Logs the ``asset_condition`` and ``other_filters`` if logging is enabled.
		- Returns ``asset_condition`` and ``other_filters`` to be used in constructing the final filter conditions.
		"""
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
					# stop motion legacy column, deprecating
					if values:
						values = [x['id'] for x in values] if len(values)>1 else values[0]['id']
						other_filters.append(['shotgroup_id', operator, values])
				elif values:
					# stop motion legacy column, deprecating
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
		"""
		Applies the saved state from application preferences to the Box_ShotData.

		- Calls the superclass ``appPrefs_boxApplyState`` to handle the state application.
		- This method may be involved in restoring user settings for the filters.
		"""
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

		for k, (operator, value) in values.items():
			if value not in ('', None):
				entries.append([k, operator, value])
		return entries[0] # bug hack boom


# ToDO: getGuiValues gives us data like this:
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
