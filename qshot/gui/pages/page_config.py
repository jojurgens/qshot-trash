__all__ = ['PageConfig', 'DefaultPageConfig']

import types
import qshot
from qshot.qsix import basestring
from qshot import constants as c
import qshot.sql.model
import qshot.config
if qshot.TYPE_CHECKING:
	from typing import Optional

_projects_with_takes = [
	'solan', 'solan2', 'solan3', 'knerten4', 'knerten5', 'kardemommeby',
	'hakkebakke_pilot', 'hakkebakke', 'goretex_lucywalker',
	'hakkebakke_purgatory', 'solan3_purgatory']

has_sidebar = ['Asset', 'Cut', c.DEADLINE_PAGETYPE, 'Element', 'Movie',
               'Note', 'Playlist', 'Project', 'Sequence', 'Shot', 'Take',
               'Task', 'Version']

has_subtabs = [
	'Asset', 'Assetfile', 'Computer', c.DEADLINE_PAGETYPE,
	'Element', 'Movie', 'Note', 'Playlist', 'Project', 'PublishFile',
	'QClock', c.PLAYLIST_PAGETYPE, 'Render', 'Sequence', 'Shot',
	'Skattefunn', 'Slate', 'SmLightSetup', 'User', 'Version',
	'TaskWork', 'Task'
]

has_notes = ['Asset', 'Sequence', 'Shot', 'Take', 'Version',
			 'Task', 'Note', 'Assetfile', 'Slate', 'Render',
			 c.PLAYLIST_PAGETYPE, 'Element', c.DEADLINE_PAGETYPE]


auto_load = ['Asset', 'Candidate',  'Config', 'Note',  'PublishEvent', 'PublishFile',
			 'Render', 'Sequence', 'Task', 'Work']

from qshot.apps.qproject import ENTITY_TYPES as _admin_types
auto_load.extend([x for x in _admin_types if x not in auto_load])
del _admin_types

show_all_when_no_filters = ['Asset', 'Computer', 'SmLightSetup', 'Element',
							'TaskWork', 'TaskGroupDefault']
page_without_filters = ['Sequence']


has_movie       = ['Movie', 'Cut', 'Task', c.PLAYLIST_PAGETYPE, c.DEADLINE_PAGETYPE]
has_text_search = ['Project', 'Asset', 'Shot', 'Task', 'Note', 'Version',
				   'Slate', c.DEADLINE_PAGETYPE, 'Computer', 'TaskGroup', 'TaskWork']
has_add_entity  = ['Shot', 'User','Asset','Sequence','Take', 'Task']
has_edit_entity = ['Take']
has_open_dir    = ['Asset', 'Sequence', 'Take', 'Shot', 'Version', 'Slate',
                   c.PLAYLIST_PAGETYPE]
has_tabs        = ['Shot']
has_retire      = ['Asset', 'Shot', 'Version', 'Take', 'TaskWork', 'Task']

if qshot.USERNAME in qshot.config.Permissions.retire_sequence:
	has_retire.append('Sequence')
has_editMenu    = ['Shot']

grid_enableDrag = ['Asset', 'Assetfile', 'Version', 'Shot', 'Note', 'Movie',
				   'PublishFile', 'Take', 'Slate', 'Element']
grid_acceptDrop = ['Asset', 'Assetfile', 'Sequence','Shot', 'Movie', 'Project',
				   'PublishFile', 'User', 'Slate', 'Element',
				   'TaskWorkPivot', 'TaskGroupDefault']
grid_acceptEntityDrop = {
	# What kind of entity types can be dropped into various pages
	'Slate': ['Shot', 'Sequence', 'Slate'],
	'Shot': ['Asset'],
	'Playlist': ['Shot', 'Version'],
	'PlayItem': ['Shot', 'Version'],
}
grid_thumbnailRatio = {
	'default': 1,
	'Project': 1.7777777,
	'PublishEvent': 1.7777777,
	'PublishFile': 1.7777777,
	'Shot': 1.7777777,
	'Scene': 1.7777777,
	'Sequence': 1.7777777,
	'Version': 1.7777777,
	'Take': 1.7777777,
	'Movie': 1.7777777,
	'Cut': 1.7777777
}

subtabs_tearoff = []
##subtabs_explorer = ('Project', 'Asset', 'Sequence',  'Shot', 'Task', 'Take',
##					'Movie', 'Version', 'Slate', 'Assetfile', 'Render',
##					c.PLAYLIST_PAGETYPE, 'Element', c.DEADLINE_PAGETYPE)
subtabs_explorer = ('Project', 'Asset', 'Shot', 'Task',
					'Movie', 'Version', 'Slate', 'Assetfile', 'Render',
					c.PLAYLIST_PAGETYPE, 'Element', c.DEADLINE_PAGETYPE)
subtabs_versions = ('Shot', 'Task', 'Take', 'Movie', c.DEADLINE_PAGETYPE)
subtabs_gallery  = ('Project', 'Asset', 'Sequence', 'Task', 'Shot', 'Assetfile',
					'Slate', 'SmLightSetup')
subtabs_tasks    = ('Asset','Shot', 'Take', 'Version', 'Movie', 'Assetfile',
					'Task', 'Sequence', 'User', c.PLAYLIST_PAGETYPE, 'Element',
                    c.DEADLINE_PAGETYPE)
subtabs_linked_asset_shot = ('Asset', 'Shot')
subtabs_info     = ('Shot', 'Asset', 'Sequence', 'Version', 'Task', c.DEADLINE_PAGETYPE,
					'Movie', 'Slate',  c.PLAYLIST_PAGETYPE, 'Element') # 'TaskWork',
##if qshot.USERNAME in qshot.config.SUPERUSERS:
##	subtabs_work     = ('Asset', 'Sequence', 'User', 'Task')
##else:
subtabs_work = []


CONFIGS = {}
for _k, _v in globals().copy().items():
	if (
		not _k.startswith('_')
		and not isinstance(_v, types.ModuleType)
		and _k not in ('absolute_import', 'basestring')
	):
		CONFIGS[_k] = _v
CONFIGS['HAS_NOTES'] = has_notes


class PageConfig(qshot.sdict):
	_defaultValues = {
		'sidebar_width': 280,
	}
	#_log = loggers.getLogger(__name__+'.PageConfig')

	def __init__(self, owner, config_page_passed, subTab,
				 gridConfig, config_global, config_overrides, pageArguments=None):

		# Just grab some shit from parent page
		self.page_type = owner.page_type
		self.project = owner.project
		self.projectname = owner.projectname
		self.objectName2018 = owner.objectName2018
		self.config_global = owner.config_global

		config_page_passed = config_page_passed or {}

		pageArguments_novalue = {}
		for k, v in pageArguments.copy().items():
			if v is None:
				pageArguments_novalue[k] = v
				pageArguments.pop(k)
			else:
				self[k] = v

		self.classes = config_overrides.get(c.PAGE_CLASSES, {})
		self.is_subtab = subTab

		pageConfig = config_overrides.get('pageConfig2017', {})
		self._getGridConfig(pageConfig, config_overrides, owner, gridConfig)
		del(owner, config_overrides, subTab, gridConfig)

		for k, v in pageConfig.items():
			if k not in self:
				self[k] = v

		# ..............................................................................
		# Apply entity_type specific overrides
		for k, ent_types in CONFIGS.items():
			if k not in self:
				override = pageArguments.pop(k, None)
				if override is None:
					self[k] = self.page_type in ent_types
				else:
					self[k] = override

		if config_page_passed:
			# `config_page_passed` happens when passing custom args from
			#  `qshot.gui.pages.tabs.tabpanel.PagePanel._pageArgs()`
			self.__dict__.update(config_page_passed)


		# Repeat the above, just so that type hinting and autocomplete works better.
		# Will refactor this eventually
		self.auto_load                   = self.auto_load                   # type: bool
		self.grid_acceptDrop             = self.grid_acceptDrop             # type: bool
		self.grid_acceptEntityDrop       = self.grid_acceptEntityDrop       # type: bool
		self.grid_enableDrag             = self.grid_enableDrag             # type: bool
		self.grid_thumbnailRatio         = self.grid_thumbnailRatio         # type: bool
		self.has_add_entity              = self.has_add_entity              # type: bool
		self.has_editMenu                = self.has_editMenu                # type: bool
		self.has_edit_entity             = self.has_edit_entity             # type: bool
		self.has_movie                   = self.has_movie                   # type: bool
		self.has_notes                   = self.has_notes                   # type: bool
		self.has_open_dir                = self.has_open_dir                # type: bool
		self.has_retire                  = self.has_retire                  # type: bool
		self.has_sidebar                 = self.has_sidebar                 # type: bool
		self.has_subtabs                 = self.has_subtabs                 # type: bool
		self.has_tabs                    = self.has_tabs                    # type: bool
		self.has_text_search             = self.has_text_search             # type: bool
		self.page_without_filters        = self.page_without_filters        # type: bool
		self.show_all_when_no_filters    = self.show_all_when_no_filters    # type: bool
		self.subtabs_explorer            = self.subtabs_explorer            # type: bool
		self.subtabs_gallery             = self.subtabs_gallery             # type: bool
		self.subtabs_info                = self.subtabs_info                # type: bool
		self.subtabs_linked_asset_shot   = self.subtabs_linked_asset_shot   # type: bool
		self.subtabs_tasks               = self.subtabs_tasks               # type: bool
		self.subtabs_versions            = self.subtabs_versions            # type: bool
		self.subtabs_work                = self.subtabs_work                # type: bool
		self.subtabs_tearoff             = self.subtabs_tearoff             # type: bool
		# ..............................................................................
		if self.page_type=='TaskWorkPivot':
			self.has_subtabs = not config_page_passed.get('foo-barf-ding-dang-dong')

		for k, v in self._defaultValues.items():
			if k not in self:
				self[k] = v

		for k in pageArguments_novalue:
			if k not in self:
				#print('Trying to get missing PageConfig value: %s' %  k)
				self[k] = None
		del(pageArguments_novalue)

		self.has_right_sidebar = any([
			#self.has_details,
			self.has_notes,
			self.has_movie,
			self.side_tabs,
			getattr(self, 'rightTabs2023', None),
			self.subtabs_info,
			self.has_right_sidebar
		])

	def __repr__(self):
		return '<PageConfig (%s/%s) at %s>' % (self.page_type, self.projectname,
											   hex(id(self)).upper().replace('X', 'x'))

	def _getGridConfig(self, pageConfig, config_overrides, owner, gridConfig):
		self.gridConfig = qshot.sdict(**config_overrides.get('gridConfig2017', {}))
		self.gridConfig['gridConfig-HELLO'] = 'kedoe2'

		if gridConfig:
			self.gridConfig.update(gridConfig)

		self._setGridConfig('instaLoadThumbnails', self.is_subtab)
		self._setGridConfig('enableDragXXX', self.page_type in grid_enableDrag)
		self._setGridConfig('acceptDropXXX', self.page_type in grid_acceptDrop)
		self._setGridConfig('acceptEntityDrop', grid_acceptEntityDrop.get(self.page_type, []))
		self._setGridConfig('thumbnailRatio', grid_thumbnailRatio.get(self.page_type, 1))
		if qshot.DEBUGMODE:
			self._addCustomColumns()
		else:
			try:
				self._addCustomColumns()
			except:
				qshot.report_exception()


	def _addCustomColumns(self):
		# .....................................................................
		# 2022-00 Add custom columns. I have no idea where to put this, so just using
		# gridConfig for now, since that means less refactor crap, and we need
		# to wait for the other qgrid branches to be merged in before doing it
		# properly

		assert c.CUSTOM_COLUMNS # ide helper
		self.gridConfig[c.CUSTOM_COLUMS_ENABLED] \
		    = self.page_type in qshot.sql.model._HAS_CUSTOM_COLUMNS

		if self.gridConfig[c.CUSTOM_COLUMS_ENABLED]:
			from qshot.api import ColumnSchemaCache
			self.gridConfig[c.CUSTOM_COLUMNS_GRIDCONFIG] = []
			if self.project['code']=='qvisten_assets':
				return
			schemas = ColumnSchemaCache.get(self.page_type, self.project['code'])
			if schemas:
				for schema in schemas:
					if not schema.gui_visible:
						continue
					code = schema.code.split('/')[-1]
					##if code not in columnNames:
					entry = {
						'code': code,
						'nicename': schema.name,
						'datatype': schema.datatype,
						'editable': schema.datatype!='assetlist',
						'hidden': not schema.default_visible,
						'private': not schema.gui_visible,
						'columnGroup': schema.category or 'Custom Columns',
						'customColumnSchema': schema.__dict__
					}
					if schema.datatype=='str':
						entry.update({
							'wordwrap': True,
							'html': qshot.config.experimental.custom_columns_html,
							'helloes': 308392
						})
					self.gridConfig[c.CUSTOM_COLUMNS_GRIDCONFIG].append(entry)
					if schema.datatype=='list':
						entry['cellContextMenuArgs'] = {'shitBallz': 123}
				##if schema.datatype=='assetlist':
				##	c.CUSTCOL_CLOTHSIM
				##	clothInsertIndex = [i for i, x in enumerate(self._columns_config)
				##	                    if isinstance(x, tagEditor.AssetColumn)][0]
				##	col = tagEditor.AssetColumn(code=code,
				##	                            editable=False,
				##	                            nicename=prop.name,
				##	                            **entry[-1])
				##	self._columns_config.insert(clothInsertIndex, col)
				##else:
				##	self._columns_config.insert(insertIndex, entry)
				##insertIndex += 1


	def _setGridConfig(self, key, value):
		if key not in self.gridConfig:
			if key=='thumbnailRatio' and not value:
				value = 1
			self.gridConfig[key] = value

class DefaultPageConfig(qshot.sdict):
	def __init__(
			self,
			has_sidebar = False,
			side_tabs = None,     # type: Optional[list]
			has_right_sidebar = False,
			has_retire = False,
			sidebar_width = 300,
			auto_load = False,
			rightTabs2023 = None, # type: Optional[ list[tuple[str, dict]] ]
			mainTabs2023 = None,  # type: Optional[ list[dict] ]
			addDataPanel = False,
			subtabs_tearoff = False
		):
		self.has_sidebar       = has_sidebar
		self.has_right_sidebar = has_right_sidebar
		self.sidebar_width     = sidebar_width
		self.auto_load         = auto_load
		self.rightTabs2023     = rightTabs2023 or []
		self.side_tabs         = side_tabs or []
		self.mainTabs2023      = mainTabs2023 or []
		self.subtabs_tearoff   = subtabs_tearoff
		self.has_retire        = has_retire

		if mainTabs2023:
			if not isinstance(mainTabs2023, (tuple, list)):
				raise qshot.ArgumentError('mainTabs2023 wrong format')
			if not all([isinstance(x, dict) for x in mainTabs2023]):
				raise qshot.ArgumentError('mainTabs2023 wrong format')

		if rightTabs2023:
			if not isinstance(rightTabs2023, (tuple, list)):
				raise qshot.ArgumentError('rightTabs2023 wrong format')
			for x in rightTabs2023:
				if (
					not len(x) == 2
					and not isinstance(x[0], basestring)
					and not isinstance(x[1], dict)
				):
					raise qshot.ArgumentError('rightTabs2023 wrong format')

		if addDataPanel:
			from qshot.gui.form import datatree
			dataPanelConf = ('Data', {
				'class': datatree.DataTreeWidget,
				'code':  'datatree',
				'name':  'Data',
				'icon':  "qicons.actions.edit_document",
			})
			if isinstance(addDataPanel, int):
				self.rightTabs2023.insert(addDataPanel, dataPanelConf)
			else:
				self.rightTabs2023.append(dataPanelConf)
