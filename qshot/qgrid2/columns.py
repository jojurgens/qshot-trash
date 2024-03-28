
"""
``ColumnConfig`` and ``ColumnConfig2`` contains a list of columns to display
in the grid. This is a bit messy, as we're in the middle of a refactor here.
Sorry.

**args**

``self args`` can contain overrides to the column config, so that we can
specify various settings in a list, rather than having to write everything
out iin detail. These include:

  * gridConfig
  * no_grouping
  * defaultColumnWidths
  * hideColumns2016 (columns_hide)
  * tooltips

``gridConfig`` can contain additional overrides. Obviously this all needs to be cleaned up.
"""
from __future__ import print_function, absolute_import
from qshot.qsix import basestring, long, unicode
__all__ = [
	'ColumnConfig', 'ColumnConfig2',  'ColumnConfig3',
	'_EmptyCellValues', 'Column', 'ColumnList', 'EMPTY_CELL',
	'_SHOW_PRIVATE_COLUMNS'
]

import qshot
from qshot import constants as const
from qshot.qt import QtGui, QtCore, Qt
from qshot import sdict
import qshot.lib.helpers as h
from qshot.lib.dicts import DictMixin
from . import config as qgconf
from .constants import PRIVATE_COLUMN
from .stuff import data_setters
from .config import COLUMNS_RESTORE_DEFAULTS
from qshot.sql.schema import SCHEMA

from qshot import loggers
_CRAZY_LOGGING = False
_COLWIDTH = qgconf.DEFAULT_COLUMN_WIDTH
_SHOW_PRIVATE_COLUMNS = False


if qshot.TYPE_CHECKING:
	from typing import Union, Any, Optional
	from qshot.qt.QtCore import QModelIndex

class ColumnArgs(sdict):
	"""Refactor hack - all ``ColumnConfig.args`` properties will be an instance of
	this, rather than just a dict, so that we can track the contents better"""
	def __init__(self, **kwargs):
		for key, typ in [('columns_hide',list),
		                 ('defaultColumnWidths', list),
		                 ('no_grouping', list),
		                 ('tooltips', dict)]:
			if key not in kwargs:
				if typ==list:
					kwargs[key] = []
				else:
					kwargs[key] = {}
		super(ColumnArgs, self).__init__(kwargs)

class ColumnConfig(object):
	def do_that_thing(self, auditing=True):
		self.columns = []
		check_dupes = []
		default_widths = self.args.get('defaultColumnWidths', {})
		width_overrides = None
		gridConfig = getattr(self, 'gridConfig', {}) or {}
		if gridConfig.get(const.CUSTOM_COLUMNS_GRIDCONFIG):
			self._addCustomColumns(self.gridConfig[const.CUSTOM_COLUMNS_GRIDCONFIG])

		for entry in self._columns_config:
			# Column config can be a tuple or a full ColumnConfig instance.
			# We'll handle those separately.
			# Todo: Avoid duplicate column names in columnOrder preference setting
			if isinstance(entry, (list,tuple)):
				if len(entry)==5:
					code, name, datatype, editable, config = entry
					if config is None:
						config = {}
					elif isinstance(config, bool):
						config = {'hidden': config}
				else:
					code, name, datatype, editable, hidden, config = entry
					if hidden:
						config['hidden'] = hidden

				if code in check_dupes:
					qshot.RAISE_HELL('Duplicate entries for column %s' % code)
					continue
				check_dupes.append(code)

				config = config or {}

				entry = self._create_column_entry(code, name, datatype,
												  default_widths,
				                                  editable=editable,
												  **config)

				if (entry['width'] == 0
					and entry['code'] != qgconf.firstColName
					and not entry[PRIVATE_COLUMN]):
					entry['width'] = _COLWIDTH
			else:
				if isinstance(entry, dict):
					entry = Column(**entry)
				elif not isinstance(entry, Column):
					raise TypeError(str(entry))

				code = entry.code
				if code in check_dupes:
					qshot.RAISE_HELL('Duplicate entries for column %s' % code)
					continue

				if entry.code in default_widths:
					entry.width = default_widths[entry.code]

				if (entry['width'] == 0
					and entry['code'] != qgconf.firstColName
					and not entry[PRIVATE_COLUMN]):
					entry['width'] = _COLWIDTH

			self.applyOverrides(entry)
			self.columns.append(entry)

		if auditing and 'created_by_str' not in [col['code'] for col in self.columns]:
			self._add_auditing_columns(None, default_widths, width_overrides)

		for col in self.columns:
			if entry['code'] == qgconf.firstColNameDeprecated:
				qshot.RAISE_HELL('Column named %s' % qgconf.firstColNameDeprecated)
			if col.get(PRIVATE_COLUMN):
				col['hidden'] = True

		check_dupes = dict((col['code'],[]) for col in self.columns)
		for col in self.columns:
			check_dupes[col['code']].append(col)
		for col in check_dupes.values():
			if len(col)>1:
				msg = 'Duplicate entries for column %s' % col[0]['code']
				qshot.RAISE_HELL(msg)

		self.columns_by_name = dict([(col['name'], col) for col in self.columns])
		self.setColumnColors()
		self.setHeaderToolTips()

	def _addCustomColumns(self, columns, insertIndex=None):
		assert const.CUSTOM_COLUMNS # ide helper
		if not insertIndex:
			if getattr(self, '_insertCustomColumnsAfter', ''):
				for i, x in enumerate(self._columns_config):
					code = x[0] if isinstance(x, (list, tuple)) else x['code']
					if code==self._insertCustomColumnsAfter:
						insertIndex = i+1
						break
			else:
				insertIndex = len(self._columns_config)

		for col in columns:
			if col['datatype']=='list':
				from qshot.gui.widgets.value_widgets import CustomListMenu
				col['cellContextMenu'] = CustomListMenu
				col['showMenuOnDoubleClick'] = True
			elif col['datatype'] in ('int', 'float'):
				# Group numbers nicely
				# FixMe: avoid using this on columns that contain years
				col['dataSetter'] = data_setters.prettyNumberGrouping

			if col['datatype']=='assetlist':
				import qshot.gui.widgets.tagEditor as tagEditor
				qshot.constants.CUSTCOL_CLOTHSIM

				clothInsertIndex = [i for i, x in enumerate(self._columns_config)
				                    if isinstance(x, tagEditor.AssetColumn)][0]

				col = tagEditor.AssetColumn(**col)
				self._columns_config.insert(clothInsertIndex, col)
			else:
				self._columns_config.insert(insertIndex, col)

			insertIndex += 1

	def _add_auditing_columns(self, DEPRECATE_datatype=None,
	                          defaultWidths=None, widthOverrides=None,
	                          private=False):#, insertAfter=None):
		columns = []
		colummn_names = [c['code'] for c in self.columns]
		for code, name, datatype in [
		    ('created_by_str',    'Created by',  'userlist'),
		    ('created_at',        'Created on',  'date'),
		    ('updated_by_str',    'Updated by',  'userlist'),
		    ('updated_at',        'Updated on',  'date')]:
			if code not in colummn_names:
				entry = self._create_column_entry(code = code,
												  name = name,
												  datatype = datatype,
												  defaultWidths = defaultWidths,
												  editable = False,
												  hidden = True,
												  auditing = True,
												  private = private,
												  columnGroup = 'Auditing')
				columns.append(entry)
				self.columns.append(entry)

		thumbData = self._thumbnailDataColumn()
		columns.append(thumbData)
		self.columns.append(thumbData)
		return columns

	def _create_column_entry(self,
							 code, # type: str
							 name = '',
							 datatype = 'str',
							 defaultWidths = None,
							 widthOverrides = False,
							 editable = False,
							 **kwargs):
		if 'args' not in vars(self):
			self.args = {'no_grouping': []}
		defaultWidths = defaultWidths or {}
		if widthOverrides:
			raise DeprecationWarning('widthOverrides')
		col = {
		    'code':     code,
		    'name':     code,
		    'grouping': code not in self.args.get('no_grouping', {}),
		    'nicename': self.get_nicename(name, code),
		    'datatype': datatype,
		    'editable': editable,
		    'width':    defaultWidths.get(code, _COLWIDTH)
		}
		if code in self.args.get('hideColumns2016', []):
			if 'hidden' in kwargs:
				raise qshot.exc.ArgumentError('hidden specified in both self.args and column config')
			col['hidden'] = True

		col.update(kwargs)
		h.dict_update(col, {PRIVATE_COLUMN: False, 'hidden': False})
		return col

	def applyOverrides(self, entry):
		# Deprecate this?
		# 2016-02-03 passing overrides in a new, maybe cleaner way
		if not getattr(self, 'gridConfig', None):
			return
		if not self.gridConfig.get('columnOverrides')\
		   and not self.gridConfig.get('columnOverrideAlways'):
			return

		overrides = self.gridConfig.get('columnOverrides', [])
		overrides = overrides.copy()
		overrides.update(self.gridConfig.get('columnOverrideAlways', {}))

		##code = entry['code']
		##if 'hiddenOverride' in overrides and code in overrides['hiddenOverride']:
		##	entry['hidden'] = True
		##if 'privateOverride' in overrides and code in overrides['privateOverride']:
		##	entry['hidden'] = True
		##	entry[PRIVATE_COLUMN] = True

	def get_nicename(self, name, code=''): # not touched
		if not name:
			name = code
			name = ' '.join([x.capitalize() for x in name.split('_')])
		elif not code:
			name = ' '.join([x.capitalize() for x in name.split('_')])

		if (name!='.' and hasattr(self, 'gridConfig')
		    and self.gridConfig and self.gridConfig.get('doubleTallHeader')):
			if ' ' in name:
				tokens = name.split(' ')
				name = tokens[0] + '\n' + ' '.join(tokens[1:])
		return name

	def setColumnColors(self):
		pass

	def setHeaderToolTips(self):
		if hasattr(self, 'entity_type'):
			from qshot.gui.tooltips import ColumnTips
			tipclass = getattr(ColumnTips, self.entity_type, None)
			if tipclass:
				for name, col in self.columns_by_name.items():
					tip = tipclass.get(name)
					if tip:
						col['headerToolTip'] = tip

	def _thumbnailDataColumn(self, returnConfig=False):
		from qshot.qt.color import Color2

		def _tableRow(k, v, color='lightgrey'):
			return ('<tr><td><b><font color={color}>{k}:</font></b></td><td>'
					'<font color={color}>{v}</font></td></tr>').format(k=k, v=v, color=color)

		def _dataSetter_thumbnailData(item, rowObject, colConfig, rowData):
			thumb = rowData.get('thumbnail', {})
			if thumb and thumb not in ('not_extracted', 'deferred'):
				thumb = thumb.copy()
				lines = []
				for key, label, default in (('source', 'source', ''),
											('thumbnail_path', 'th_path', ''),
											('filmstrip_path', 'fs_path', ''),
											('thumbnail_created_at', 'th_date', ''),
											('filmstrip_created_at', 'fs_date', ''),
											('JSON', 'json', False)):
					if thumb.get(key):
						lines.append(_tableRow(label, thumb.get(key)))
				return {
					'value': rowData.get('_thumbnail'),
					'sort': thumb['thumbnail_path'].lower().replace('\\', '/'),
					'display': ''.join(lines)
				}
			else:
				return EMPTY_CELL

		if returnConfig:
			conf = ('_thumbnail', 'Thumbnail Data', 'str',  qshot.DEBUGMODE,
					{'dataSetter': _dataSetter_thumbnailData,
					 'hidden': True,
					 'html': True,
					 'textColor': Color2('lightgrey'),
					 'columnGroup': 'Auditing'})
		else:
			conf = self._create_column_entry(code = '_thumbnail',
											 name = 'Thumbnail Data',
											 datatype = 'str',
											 defaultWidths = None,
											 editable = qshot.DEBUGMODE,
											 hidden = True,
											 columnGroup = 'Auditing',
											 dataSetter = _dataSetter_thumbnailData,
											 html = True, auditing = True)
		return conf


class ColumnConfig2(ColumnConfig):
	_insert_tasks_after_column = None
	_autoSchema = False
	table = None
	_default_columns_settings = {}

	# Some kind of unfinished refactor. Not sure what the difference is

	def __init__(self, project, gridConfig):
		self.project, self.gridConfig = project, gridConfig
		if self._autoSchema:
			self._makeColumnsFromSchema(project, gridConfig)
		else:
			self.settings = self.args = self._setColumnArgs()
			self._columns_config = self.getColumnsData()
			if self._insert_tasks_after_column:
				# qshot specific; maybe this shouldn't be here
				self.insert_task_columns(insert_after=self._insert_tasks_after_column)
			self.do_that_thing()
			self.addExtraStuff()
			self.setHeaderToolTips()

	def addExtraStuff(self):
		pass

	def getSettingsData(self):
		return {}

	def _setColumnArgs(self):
		settings = self.getSettingsData()
		if 'gridConfig' in settings:
			raise Exception("'gridConfig' in settings")
		settings['gridConfig'] = self.gridConfig
		return ColumnArgs(**settings)

	def findColumn(self, name):
		for i, col in enumerate(self._columns_config):
			if isinstance(col, (list,tuple)):
				if col[0]==name or col[1]==name:
					return i, col
			elif col.code==name or col.nicename==name:
				return i, col

	def insertColumns(self, columns, before='', after=''):
		if before:
			index, x = self.findColumn(before)
			index -= 1
		else:
			index, x = self.findColumn(after)
			index += 1
		for c in columns:
			self._columns_config.insert(index, c)
			index += 1

	def _makeColumnsFromSchema(self, project, gridConfig):
		self.schema = SCHEMA[self.table.__tablename__]

		docstrings = {}
		for colname, col in self.table.columns().items():
			docstrings[colname] = col.doc

		settings = self._default_columns_settings
		labels   = settings.get('labels', {})
		editable = settings.get('editable', [])
		order    = settings.get('order', [])[:]
		widths   = settings.get('widths', settings.get('width', {}))
		hidden   = settings.get('hidden', [])

		labels.update({
			'created_by_str': 'Created By',
			'updated_by_str': 'Created By',
			'created_at':     'Created On',
			'updated_at':     'Created On',
		})

		# Add the rest of the columns
		# If `order` has actually been defined, we'll hide any columns that are not
		# listed there. Otherwise, we'll show everything
		# FIXME: This is totally confusing!
		#ordnung_muss_sein = order != [] and hidden == []
		actualOrder = (order or [])[:]
		for k in sorted(self.schema.keys()):
			if k=='_thumbnail':
				order.insert(0, '_thumbnail')
			elif k=='_thumbnail2':
				continue
			else:
				if k not in order:
					order.append(k)
					#if ordnung_muss_sein:
					#	hidden.append(k)

		# SqlAlchemy column types to QGrid datatypes
		datatypes = {
			'Boolean':  'bool',
			'DateTime': 'datetime',
			'Date':     'date',
			'Integer':  'int',
			'String':   'str',
			'Text':     'str',
			'Unicode':  'str',
			'VARCHAR':  'str'
		}
		defaultHide = (
			'id',
			'fm',
			'created_by_id',
			'updated_by_id'
		)
		defaultAuditColumns = (
			'created_by_str',
			'updated_by_str',
			'created_by_id',
			'updated_by_id',
			'sync_date',
			'sync_status',
			'id',
			'fm',
		)
		firstColumns = []
		middleColumns = []
		lastColumns = []
		for colname in order:
			if colname=='_thumbnail2':
				continue
			if colname not in self.schema:
				# The column has probably been deleted since last time prefs were saved
				continue
			if colname=='retired' and not qshot.DEBUGMODE:
				continue
			colschema = self.schema[colname]
			if colschema['type']=='RelationshipProperty':
				continue
			label = labels.get(colname)
			if not label:
				label = self.get_nicename(colname)

			audit = (
				colname in settings.get('audit', {})
				or colname in  defaultAuditColumns
				or colname.endswith('_id') and colname not in actualOrder
			)
			entry = self._create_column_entry(
				code              = colname,
				name              = label,
				hidden            = colname in hidden or colname in defaultHide,
				width             = widths.get(colname, 60),
				datatype          = datatypes[colschema['type']],
				editable          = editable==[] or colname in editable, # stupid
				headerToolTip     = docstrings.get(colname, ''),
				columnGroup       = 'Auditing' if audit else None,
			)
			if colname in settings.get('delegates', {}):
				entry['cellDelegateClass'] = settings['delegates'][colname]
			elif settings.get('defaultDelegate'):
				entry['cellDelegateClass'] = settings['defaultDelegate']

			if colname == '_thumbnail':
				entry['code']     = 'thumbnail'
				entry['datatype'] = 'thumbnail'
				entry['name'] = 'Thumbnail'

			if colname in ('code', 'name', 'id') or colname in actualOrder:
				firstColumns.append(entry)
			elif colname=='_thumbnail':
				firstColumns.insert(0, entry)
			elif audit:
				lastColumns.append(entry)
			else:
				middleColumns.append(entry)

		self._columns_config = firstColumns + middleColumns + lastColumns
		self.args = {}
		self.do_that_thing()


class ColumnConfig3(ColumnConfig2):

	def __init__(self, project, gridConfig):
		self.project, self.gridConfig = project, gridConfig
		self.settings = self.args = self._setColumnArgs()
		self._columns_config = self.getColumnsData()
		if self._insert_tasks_after_column:
			# qshot specific; maybe this shouldnt be here
			self.insert_task_columns(insert_after=self._insert_tasks_after_column)
		self.createColumnEntries()
		#self.do_that_thing()
		self.addExtraStuff()
		self.setColumnColors()
		self.setHeaderToolTips()

	def createColumnEntries(self, auditing=True):
		self.columns = []
		check_dupes = []
		default_widths = self.args.get('defaultColumnWidths')
		width_overrides = None
		for entry in self._columns_config:
			# Column config can be a tuple or a full ColumnConfig instance.
			# We'll handle those separately.
			# Todo: Avoid duplicate column names in columnOrder preference setting
			if isinstance(entry, (list,tuple)):
				if len(entry)==5:
					code, name, datatype, editable, hidden = entry
					config = {}
				else:
					code, name, datatype, editable, hidden, config = entry
				if code in check_dupes:
					print('Duplicate entries for column %s' % code)
					continue
				check_dupes.append(code)

				config = config or {}
				entry = self._createEntry(code, name, datatype, editable, hidden,
				                          default_widths, width_overrides, **config)

				if (entry['width'] == 0
					and entry['code'] != qgconf.firstColName
					and not entry[PRIVATE_COLUMN]):
					entry['width'] = _COLWIDTH
			else:
				if isinstance(entry, dict):
					entry = Column(**entry)
				elif not isinstance(entry, Column):
					raise TypeError(str(entry))

				code = entry.code
				if code in check_dupes:
					qshot.RAISE_HELL('Duplicate entries for column %s' % code)
					continue

				if entry.code in default_widths:
					entry.width = default_widths[entry.code]

				if entry.width == 0 and entry.code != qgconf.firstColName:
					entry.width = _COLWIDTH

			self.applyOverrides(entry)
			self.columns.append(entry)

		if auditing and 'created_by_str' not in [c['code'] for c in self.columns]:
			self._add_auditing_columns(None, default_widths, width_overrides)

		for col in self.columns:
			if col.get(PRIVATE_COLUMN):
				col['hidden'] = True

		check_dupes = dict((c['code'],[]) for c in self.columns)
		for c in self.columns:
			check_dupes[c['code']].append(c)
		for c in check_dupes.values():
			if len(c)>1:
				print(c)
				raise ArithmeticError('Duplicate entries for column %s' % c[0]['code'])
		self.columns_by_name = dict([(c['name'], c) for c in self.columns])


	def _createEntry(self, code, name, datatype, editable, hidden,
	                 defaultWidths, widthOverrides, **kwargs):
		if 'args' not in vars(self):
			self.args = {'no_grouping': []}
		defaultWidths = defaultWidths or {}
		if widthOverrides:
			raise DeprecationWarning('widthOverrides')
		col = {
		    'code':     code,
		    'name':     code,
		    'grouping': code not in self.args['no_grouping'],
		    'nicename': self.get_nicename(name, code),
		    'datatype': datatype,
		    'editable': editable,
		    'width':    kwargs.get('width', defaultWidths.get(code, _COLWIDTH)),
		    'hidden':   hidden
		}
		col.update(kwargs)
		h.dict_update(col, {PRIVATE_COLUMN: False, 'hidden': False})
		return col


class _EmptyCellValues(object):
	_shared_state  = {'value': '',
	         'display': '',
	         'group': 'None',
	         'sort': 'zzzzz',
	         'pixmap': None,
	         'called': 0,
	         'hello':'03dsldfk30i'}

	def __init__(self):
		self.__dict__ = self._shared_state
		if self.called > 1:
			raise RuntimeError('Only call once')
		self.called += 1

	def __getitem__(self, key):
		return self._shared_state [key]

	def __contains__(self, key):
		return key in self._shared_state

	def get(self, what, default=''):
		return default

EMPTY_CELL = _EmptyCellValues()

class Column(DictMixin):
	_empty = EMPTY_CELL
	_IS_COLUMN_CLASS = True
	_global_defaults = {
	    # Key                      Type         Default    Help
	    # ===================      =======      =======    ============================================================
	    'code': '',                # str                   The column's internal name.
	    'name': '',                # str                   The column's display name.
	    'nicename': '',            # str                   Same as ``code``, but it *should* be the same as ``nicename``.
	    'datatype': 'str',         # str                   *str, int, float, bool* - any others? Rename to dataType.
	    'editable': False,         # bool       False      Make column editable.
	    'copyText': True,          # bool       False      Show readOnly editor on none-editable columns.
	    'grouping': True,          # bool       True       Grouping enabled for this column.
	    'columnGroup': None,       #                       Put in submenu in column/grouping menus
	    'hidden': False,           # bool       False      Column is hidden by default.
	    'alwaysVisible': False,    # bool       False      Always show column.
	    PRIVATE_COLUMN: False,     # bool       False      Column is invisible.

	    'width': _COLWIDTH,        # int           50      Width of column.
	    'forceWIdth': _COLWIDTH,   # int         None      Override saved column width.

	    'saveWidth': True,         # bool       True       Save column width to preferences.
	    'saveWidthMinimum': None,  # int                   Enforce minimum column width when saving widths.
	    'headerToolTip': '',       # str                   Tooltip to display in column header. Individual tooltips for each cell are set when showCellTooltip is True.
	    'showCellTooltip': False,  # bool       False      Show cells's text in tooltip when mouse is over it
	    'singleClick': False,      # bool       False      Edit on single mouse click
	    'multiEdit': True,         # bool       True       Allow setting value for cells in multiple rows (str, int, float, or custom implementation)

	    # formatting
	    'cellClass': None,         # ...
	    'cellDelegateClass': None, # ...
	    'textColor': None,         # mixed                 Rgb values for text color, or an instance of ``qgrid.color.Color``
	    'backgroundColor': None,   # mixed                 Rgb values for background color, or an instance of ``qgrid.color.Color``
	    'icon': '',                #                       Seems to be used, but shouldn't it be headerIcon?
	    'align': 'left',           # str        left       Horizontal text alignment.
	    'html': False,             # bool       False      Use a html delegate for painting the cells.
	    'wordwrap': False,         # bool       False      Draw the text in a QTextDocument with wordwrap.
	    'lineBreaks': False,       # bool       False      Allow line breaks when editing the cell's value.
	    'image_ratio': 1.0,        # float      1.0        Aspect ratio when displaying thumbnails. For example 1.77777 for images in 16:9 format
	    'hoverImage': None,        # str                   Path to image to display when mouse is over cell.
		'headerIcon': None,        # QPixMap               QPixmap for icon to show in the column header
		'headerIconPath': None,    # str                   Path to icon to show in the column header

	    'isGroupingRow': False,    # bool       False      Internal use only.
	    'cellContextMenu': None,   # class                 Class to use for context menu.
	    'cellContextMenuArgs': None, # dict                Args that will be passed to context menu.
	    'draggable': False,        # bool       False      Allow dragging row when grabbing this column. Dragging must be enabled on the view
	    'fontConfig': {},          # dict                  qfont, bold
	    'setters': {},             # dict                  Only used once?
	    'showMenuOnDoubleClick': False, # bool  False      Show context menu when double clicking cell

	    'colorOverrides2019': None, # dict                 not in use?
	    'auditing': None,           # bool?     False?     Put in auditing columnGroup. Why do we need an arg for this?
	    'groupHack': None,          # ?                    Don't remember. Probably not in use
	    'hideZero': False,          # bool      False      Don't display 0 in int and float columns
	    'step': None,               # ?                    Task columns only. Not sure if we need it
	    'offsetLeft': None,         # int                  Delegate offset value. Hardly used
	    'offsetTop': None,          # int                  Delegate offset value. Hardly used
	    'cellDelegateArgs': None,   # bool                 Additional args passed to custom delegates
	    'isFileName': False,        # bool      False      PathCell only - but might wanna use it
	    'cellProgressBar': False,   # bool      False      Seq status colums. Not sure if this is used
	    'includeInExport': True,    # bool      True       Include columns when exporting to Excel
		'customColumnSchema': None, # dict
		'htmlHeaders': None, # dict
	}
	# Undocumented:
	# cellContextMenu_args customColumn dataGetter dataSetter delegate forceVisible
	# showMenuOnSingleClick showTooltip toolTipSetter2019 tooltip validateColumn
	# visible yet_another_color_config showMenuOnSingleClickWhenMultipleSelected

	_emptyPlaceholder = {
			'value': '',
			'display': '',
			'edit': '',
			'group': 'none',
			'sort': 'zzzzz',
			'pixmap': None,
	        'hello': '30iedw3i3',
		    'cellValuePlaceholder': True}

	_pixmaps = {}

	"""
	More things only used in a few places (silly names to make them easier to find)
	* columnIsDraggable
	"""
	_defaults = {}
	def __init__(self,
	             code = None,
	             nicename = None,
	             datatype = None,
	             editable = None,
	             gridConfig = None,
	             **kwargs):
		#for k in kwargs:
		#	if (k not in self._global_defaults
		#	    and k not in ('tooltip', 'dataGetter', 'dataSetter', 'toolTipSetter2019',
		#	                  'validateColumn', 'forceVisible', 'visible', 'colorRefactor2023'
		#	                  'cellContextMenu_args', 'showTooltip', 'customColumn',
		#	                  'delegate', 'yet_another_color_config', 'showMenuOnSingleClick')):
		#		qshot.RAISE_HELL('Unknown argument to Column: %s' % k)
		if datatype == 'image':
			qshot.RAISE_HELL('deprecated column datatype: image')
			datatype = 'thumbnail'

		kwargs.update({'code':code, 'nicename':nicename, 'datatype':datatype, 'editable':editable, 'gridConfig':gridConfig})
		self.gridConfig = gridConfig

		selfdict = self.__dict__
		for k, v in kwargs.items():
			# Can't do self.__dict__.update(kwargs), because passed callables
			# aren't included for some reason
			selfdict[k] = v

		if self._defaults:
			for k,v in self._defaults.items():
				if k not in selfdict or selfdict[k] is None:
					selfdict[k] = v

		for k,v in self._global_defaults.items():
			if k not in selfdict or selfdict[k] is None:
				selfdict[k] = v

		self._CODE = self.code
		self.code = self.code or self.name
		self.name = self.code # idiot
		self.htmlHeaders = self.htmlHeaders or {}

		if not self.nicename:
			self.nicename = self._get_nicename(self.code)

		if self.textColor:
			if isinstance(self.textColor, (list,tuple)):
				from qshot.qt.color import Color2
				self.textColor = Color2(self.textColor)

	def __repr__(self):
		return "<%s('%s') at %s>" % (self.__class__.__name__,
				                     self.code,
				                     str(hex(id(self)).upper().replace('X', 'x'))[0:-1])

	def _get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

	def _customHeaderActions(self, headerMenu):
		"""Insert extra actions at the top of the header contextMenu"""
		pass

	def cachedPixmap(self, image):
		if str(image) not in self._pixmaps:
			self._pixmaps[str(image)] = image.getQPixmap()
		return self._pixmaps[str(image)]



class ColumnList(DictMixin):
	_log = loggers.getLogger('qshot.qgrid.ColumnList')
	_log.setLevel(qgconf.LOGLEVELS['qshot.qgrid.ColumnList'])

	def __init__(
		    self,
		    columns=None, # type: list[dict] | ColumnConfig | ColumnConfig2 | ColumnConfig3
		    columnOrder=None, # COLUMNS_RESTORE_DEFAULTS
		    gridConfig=None # type: dict
		):
		self._log.debug('')

		if COLUMNS_RESTORE_DEFAULTS:
			self._columnsVersion = getattr(columns, '_columnsVersion', None)
			self._restorePrefs = getattr(columns, '_restorePrefs', None)

		if isinstance(columns, (ColumnConfig, ColumnConfig2, ColumnConfig3)):
			columns = columns.columns

		if columns[0].get('code') != ' ':
			columns.insert(0, {
				'code': qgconf.firstColName,
				'datatype': 'str',
				'groupHack': True,
				'name': 'fUck',
				'nicename': ' ',
				'hidden': qgconf.firstColAutoHide,
				'width': qgconf.firstColIndentation
			})
		self.gridConfig = gridConfig


		self._columns_ = []
		for i, c in enumerate(columns):
			if isinstance(c, dict):
				c = Column(gridConfig=gridConfig, **c)
			# wtf: This messes up thumb aspect ratio on shot page ???!!!
			# Reverted from commit 9b783b8ad4f864bf9bbd89f0971ee11082ea4158
			# "QGrid Columns: Fixed private columns; made all silly Version mov columns private; fixed some duplicate columns issues"
			if c.get('private') and not _SHOW_PRIVATE_COLUMNS:
				continue
			c.num = i
			self._columns_.append(c)

			headerToolTip = c['headerToolTip'] or c.get('tooltip')
			if headerToolTip:
				if '<br>' not in headerToolTip and '<p>' not in headerToolTip:
					headerToolTip = headerToolTip.replace('\n','<br>')
				if not headerToolTip.strip().startswith('<b>%s' % c['nicename']):
					c['headerToolTip'] = '<b>%s</b><br>%s' % (c['nicename'], headerToolTip)
			else:
				c['headerToolTip'] = '<b>%s</b>' % c['nicename']

			# add debug info to the header tooltip
			if qgconf.HEADER_DEBUG_TOOLTIPS:
				c['headerToolTip'] += self._addDebugTooltip(c)

			if c['datatype'] in ('int','float'):
				# todo: datatype percent - float/int editor with percent - maybe percent delegate?
				c['align'] = 'right'

		# *****************************************
		if not COLUMNS_RESTORE_DEFAULTS:
			# re-order columns if needed
			if columnOrder:
				self.setColumnOrder(columnOrder)

			# set colnumber after reordering
			for i, c in enumerate(self._columns_):
				c['num'] = i
		# *****************************************

		attrs = dir(self)
		for col in self._columns_:
			if col['name'] in attrs:
				raise ValueError(
					"The name of the database column '%s' clashes with an attribute or"
					"method on the class `%s`" % (col['name'], self.__class__.__name__)
				)

		self.__dict__.update({col['name']: col for col in self._columns_})

	def __getattr__(self, key):
		if isinstance(key, int):
			return self._columns_[key]
		elif key in self.__dict__:
			return self.__dict__[key]
		raise AttributeError(key)
	__getitem__ = __getattr__

	def __iter__(self):
		return iter(self._columns_)

	def setColumnsVisibility(self, columnsHidden, columnsVisible, restoreDefaults=False):
		self._log.debug('')

		if columnsHidden:
			for name in columnsHidden:
				if hasattr(self, name):
					colconf = getattr(self, name)
					if not colconf.alwaysVisible:
						getattr(self, name)['hidden'] = True

		if columnsVisible:
			for name in columnsVisible:
				col = getattr(self, name, None)
				if col:
					if col[PRIVATE_COLUMN]:
						col['hidden'] = True
					else:
						getattr(self, name)['hidden'] = False

	def setColumnsWidth(self, columnsWidth):
		# for each entry, check that column actually exists; may be left over from old prefs
		self._log.debug('')
		for name, width in columnsWidth.items():
			columnConfig = getattr(self, name, None) # type: Column
			if columnConfig:
				if hasattr(columnConfig, 'forceWidth'):
					columnConfig.width = columnConfig.forceWidth
				else:
					columnConfig.width = width

	def setColumnOrder(self, columnOrder):
		"""Called by ColumnList.__init__"""
		tawopiHack = '1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16'.split(' ')
		if all([x in columnOrder for x in tawopiHack]):
			return
		# type: list[str] -> None
		self._log.debug('')
		by_name = dict([(c['name'], c) for c in self._columns_])
		ordered = []
		found = []
		for name in columnOrder:
			if name not in by_name:
				# col has been saved in last session, but not found in current config
				# most likely, it has been removed from the ColumnConfig
				pass
			else:
				if name in found:
					#qshot.RAISE_HELL('Duplicate entry in columnOrder')
					continue
				ordered.append(by_name[name])
				found.append(name)

		# add newly created columns that don't exist in the saved list
		for c in self._columns_:
			if c['name'] not in columnOrder:
				ordered.insert(c['num'], c)

		for i, c in enumerate(self._columns_):
			c['num'] = i

		self._columns_ = ordered

	def isHidden(self, name):
		self._log.debug('')
		if not isinstance(name, basestring):
			raise TypeError('Expected string, got '+str(type(name)).split("'")[1])
		return self._getColumn(name)['hidden']

	def isVisible(self, name):
		self._log.debug('')
		return not self.isHidden(name)

	def hide(self, name):
		# renaming this method, as theres a fairly good chance an actual column has this name
		qshot.RAISE_HELL('Please use `hideColumn`')
		self.hideColumn(name)

	def hideColumn(self, name):
		self._log.nag('')
		col = self._getColumnWithDefault(name, None)
		if col:
			col['hidden'] = True # emit
		return col

	def show(self, name):
		# renaming this method, as theres a fairly good chance an actual column has this name
		qshot.RAISE_HELL('Please use `showColumn`')
		self.showColumn(name)

	def showColumn(self, name):
		self._log.debug('')
		col = self._getColumn(name)
		col['hidden'] = False # emit
		return col

	def getVisible(self):
		self._log.nag2('')
		return [c for c in self._columns_ if not c['hidden']]

	def getHidden(self):
		self._log.nag2('')
		return [c for c in self._columns_ if c['hidden']]

	def getAll(self):
		self._log.debug('')
		return self.getColumns(hidden=False)

	def getColumns(self, hidden=False):
		self._log.nag('')
		colNames = self.getColumnNames(hidden=hidden)
		columns = []
		for col in colNames:
			if not hasattr(self, col):
				qshot.RAISE_HELL('Missing column config: %s' % col)
			else:
				columns.append(self.__dict__[col])
		return columns

	def getColumnNames(self, hidden=True):
		if _CRAZY_LOGGING: self._log.nag2('')

		if hidden:
			names = [c['name'] for c in self]
		else:
			names = [c['name'] for c in self._columns_ if not c['hidden']]
		return names

	def getColumnWidths(self):
		'''Returns list of tuples containing (column number, name, width)'''
		self._log.nag('')
		return [(i, c['name'], c.get('width')) for i, c in enumerate(self._columns_)]

	def _getColumn(self, identifyer):
		# type: (Union[QModelIndex, int, str]) -> Column
		return self.get(identifyer, secret='foo')

	def _getColumnWithDefault(self, identifyer, default=qshot.NULL):
		# type: (Union[QModelIndex, int, str], Optional[str, int, float, bool, qshot.NULL]) -> Column
		return self.get(identifyer, default, secret='foo')

	def get(self, identifyer, default=qshot.NULL, secret=''):
		# type: (QModelIndex | int | str) -> Column
		##if _CRAZY_LOGGING: self._log.nag2(x)
		x = identifyer
		if not secret:
			print('Use _getColumn')
		if isinstance(x, QtCore.QModelIndex):
			num = x.column()
		elif isinstance(x, (int, long)):
			num = x
		elif isinstance(x, basestring):
			try:
				num = self.getColNum(x)
			except Exception as err:
				if default is qshot.NULL:
					raise err
				else:
					# Does returning a default here make any sense at all?
					qshot.RAISE_HELL('Default waaat')
					return default
		else:
			if default is qshot.NULL:
				raise TypeError('Expected column number (int) or name (string), got %s'\
								% str(type(x)).split("'")[1].split("'")[0])
			else:
				return default

		if num > len(self._columns_)-1 and default != -1:
			return self._columns_[default]
		return self._columns_[num]

	def find(self, key, value):
		self._log.debug('')
		return [c for c in self if c[key]==value]

	def findOne(self, key, value):
		cols = [c for c in self if c.get(key)==value]
		if len(cols)>1:
			raise Exception("More than one column matches filter criteria: '%s'=='%s'")
		if cols:
			return cols[0]

	def getColName(self, colNum):
		if _CRAZY_LOGGING: self._log.debug('')
		if not isinstance(colNum, int):
			raise TypeError('Expected int, got %s' % str(type(colNum)).split("'")[1])
		return self.getColumnNames()[colNum]

	def getColNum(self, colName, errors='strict'):
		if _CRAZY_LOGGING: self._log.nag2(colName)
		if not isinstance(colName, basestring):
			raise TypeError('Expected string, got %s' % str(type(colName)).split("'")[1])
		for i, name in enumerate(self.getColumnNames()):
			if name==colName:
				return i
		if errors=='ignore':
			return None
		else:
			raise qshot.exc.ArgumentError("No column named %s found" % colName)

	def _addDebugTooltip(self, c):
		def _tr(label, value):
			colon = ['',':'][label!='']
			return (u'<tr><td align=right valign=top><b>{label}{colon}</b></td>'
				    u'<td> </td><td>{value}</td></tr>').format(**locals())

		table = []
		classname = str(c.__class__).split("'")[1]
		for k, v in c.__dict__.items():
			if (k not in ('CODE','tooltip','gridConfig','headerToolTip','name')
			    and (Column._global_defaults.get(k) != unicode(v)
			         and k not in ('datatype','editable'))):
				if v in (None, False):
					continue
				strvalue = unicode(v)
				if '<class' in strvalue:
					v = strvalue.split("'")[1]
				elif '<function ' in strvalue:
					v = 'function '+strvalue.split('<function ')[1].split(' ')[0]
				table.append(_tr(k, v))
		if hasattr(c, 'dataSetter'):
			table.append(_tr('dataSetter', classname+'.dataSetter'))

		tip = ((u'<br>-------------------------------------------'
		        u'<br><b>{cls}</b> <font color=grey> - #934830</font>'
		        u'<table>{table}</table>')
		       .format(cls=classname, table='\n'.join(table)))
		return tip