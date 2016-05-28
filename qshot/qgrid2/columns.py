from qshot import sdict
from _import_modules import *
import qshot.lib.helpers as h
from qshot.lib.dicts import DictMixin
import qshot.loggers
from qshot.lib.dicts import DictMixin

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

class ColumnArgs(sdict):
	"""Refactor hack - all ``ColumnConfig.args`` properties will be an instance of
	this, rather than just a dict, so tha we can track the contents better"""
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

class GridConfig(sdict):
	"""Refactor hack - all ``ColumnConfig.args`` properties will be an instance of
	this, rather than just a dict, so tha we can track the contents better"""
	pass

class ColumnConfig(object):
	def do_that_thing(self, auditing=True):
		self.columns = []
		defaultWidths = self.args.get('defaultColumnWidths')
##		widthOverrides = self.args['gridConfig'].get('columnOverrides', {}).get('width', {})
		widthOverrides = None
		for entry in self._columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}
				entry = self._create_column_entry(code, name, datatype, defaultWidths,
				                                  editable, widthOverrides, **config)
				if config:
					entry.update(config)

				if entry['width'] == 0 and entry['code'] not in ('hack',' ') and not entry['private']:
##					print "ERROR: '%s' column width is 0" % col['code']
					entry['width'] = 50
			else:
				code  = entry.code
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
##				if entry.code in widthOverrides:
##					entry.width = widthOverrides[entry.code]
				if entry.code in defaultWidths:
					entry.width = defaultWidths[entry.code]

				if entry.width == 0 and entry.code not in ('hack',' '):
##					print 'ERROR: %s width is 0' % entry.code
					entry.width = 50

			self.applyOverrides(entry)
			self.columns.append(entry)

		if auditing and 'created_by_str' not in [c['code'] for c in self.columns]:
			self._add_auditing_columns(None, defaultWidths, widthOverrides)

		for col in self.columns:
			#if col['code'] in self.args.get('alwaysHideColumns', {}) \
			if col.get('private'):
				col['hidden'] = True

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])

		self.set_colors()
		self.set_tooltip()


	def _add_auditing_columns(self, DEPRECATE_datatype=None, defaultWidths=None,
	                          widthOverrides=None):#, insertAfter=None):
		colummn_names = [c['code'] for c in self.columns]
		for code, name, datatype in [
		    ('created_by_str',    'Created by',  'userlist'),
		    ('created_at',        'Created on',  'date'),
		    ('updated_by_str',    'Updated by',  'userlist'),
		    ('updated_at',        'Updated on',  'date')]:
			if code not in colummn_names:
				entry = self._create_column_entry(code, name, datatype, defaultWidths,
				                                  False, widthOverrides,
				                                  hidden=True,
				                                  auditing=True,
				                                  columnGroup='Auditing')
			self.columns.append(entry)


	def _create_column_entry(self, code, name, datatype, defaultWidths, editable,
	                         widthOverrides, **kwargs):
		if 'args' not in vars(self):
			self.args = {'no_grouping': []}
		defaultWidths = defaultWidths or {}
		if widthOverrides:
			raise DeprecationWarning('widthOverrides')
		col = {
		    'code':     code,
		    'name':     code,
		    'grouping': code not in self.args['no_grouping'],
		    'nicename': name or self.get_nicename(code),
		    'datatype': datatype,
		    'editable': editable,
		    'width':    defaultWidths.get(code, 50)
		    #'tooltip':  config.get('tooltip', tooltips.get(code, ''))
		}
		if code in self.args.get('hideColumns2016', []):
			if 'hidden' in kwargs:
				raise qshot.ArgumentError('hidden specified in both self.args and column config')
			col['hidden'] = True

		col.update(kwargs)
		h.dict_update(col, {'private': False, 'hidden': False})
		return col


	def applyOverrides(self, entry):
		# 2016-02-03 passing overrides in a new, maybe cleaner way
		if not hasattr(self, 'gridConfig'):
			return
		if not self.gridConfig.get('columnOverrides')\
		   and not self.gridConfig.get('columnOverrideAlways'):
			return

		overrides = self.gridConfig.get('columnOverrides', [])
		overrides = overrides.copy()
		overrides.update(self.gridConfig.get('columnOverrideAlways', {}))

		code = entry['code']
		if 'hiddenOverride' in overrides and code in overrides['hiddenOverride']:
			entry['hidden'] = True
		if 'privateOverride' in overrides and code in overrides['privateOverride']:
			entry['hidden'] = True
			entry['private'] = True

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])

	def set_colors(self):
		pass

	def set_tooltip(self):
		pass
	setToolTip = set_tooltip


class ColumnConfig2(ColumnConfig):
	_insert_tasks_after_column = None

	def __init__(self, projectname='', gridConfig=None, **swallow):
		self.projectname = projectname
		self.gridConfig = gridConfig

##		if hasattr(self, '__settings'):
##			args = ColumnArgs(gridConfig=self.gridConfig, **args)
##			self.args = self._settings = args
##		else:
##			self.args = self._settings = {}

		self.settings = self.args = self._setColumnArgs()
		self._columns_config = self.getColumnsData()
		if self._insert_tasks_after_column:
			# qshot specific; maybe this shouldnt be here
			self.insert_task_columns(insert_after=self._insert_tasks_after_column)
		self.do_that_thing()
		self.addExtraStuff()
		self.setToolTip()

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



	"""
		def __init__(self,
	             code=None,
	             nicename=qshot.NO_VALUE,
	             datatype=qshot.NO_VALUE,
	             editable=qshot.NO_VALUE,
	             gridConfig=None,
	             **kwargs):
		args = dict((k,v) for k,v in locals().items() \
		            if v not in (None,-1,'',qshot.NO_VALUE) \
		            and k in ('code', 'nicename', 'datatype',
		                      'editable', 'gridConfig'))
		#kwargs.update(args)
		self.gridConfig = gridConfig
		self.columnType = self.__class__.__name__
		if self.columnType == 'TaskCodeColumn':
			self


		self.__dict__ = self._global_defaults.copy()
		if 'name' in self._defaults and 'code' not in self._defaults:# goddamn stupidity
			self._defaults['code'] = self._defaults['name']
		elif 'name' in self._defaults and 'code' in self._defaults:
			assert self._defaults['code'] == self._defaults['name']

		self.__dict__.update(self._defaults.copy())

		# Some defaults may override passed values when we just do dict update,
		# so make sure they're set correctly
		if code not in (None,-1,'',qshot.NO_VALUE):
			self.code = code
		self.name = self.code # goddamn stupidity

		if nicename not in (None,-1,'',qshot.NO_VALUE):
			self.nicename = nicename
		elif not self.nicename:
			self.nicename = self._get_nicename(self.code)

		if datatype not in (None,-1,'',qshot.NO_VALUE):
			self.datatype = datatype
		if editable not in (None,-1,'',qshot.NO_VALUE):
			self.editable = editable
		if not hasattr(self, 'code'):
			if not self.name:
				raise qshot.ArgumentError('code/name missing in column definition')
			self.code = self.name

		self._CODE = code
		for k, v in kwargs.items():
			# cant do self.__dict__.update(kwargs), because passed callables
			# aren't included for some reason
			setattr(self, k, v)
	"""


class Column(DictMixin):
	"""
	=====================      =======    =======    ============================================================
	Key                        Type       Default    Help
	=====================      =======    =======    ============================================================
	**code**                   str                   The column's internal name.
	**nicename**               str                   The column's display name.
	**name**                   str                   Same as ``code``, but it *should* be the same as ``nicename``.
	**datatype**               str                   *str, int, float, bool* - any others? Rename to dataType.
	**cellClass**              class                 The cell class to use. Default is ``qgrid.data.cell``.
	**wordwrap**               bool       False      Draw the text as html with wordwrap.
	**lineBreaks**             bool       False      Allow line breaks when editing the cell's value.
	**editable**               bool       False      Make column editable.
	**grouping**               bool       True       Grouping enabled for this column.
	**hidden**                 bool       False      Column is hidden by default.
	**private**                bool       False      Column is invisible.
	#**width**                 int        50         Column width.
	**icon**                   str                   Path to icon to display in each cell. Proably deprecated.
	**tooltip**                str                   Tooltip to display in column header. Individual tooltips for each cell are set by the cell class.
	**backgroundColor**        mixed                 Rgb values for background color, or an instance of ``qgrid.color.Color``
	**textColor**              mixed                 Rgb values for text color, or an instance of ``qgrid.color.Color``
	**singleClick**            bool       False      Edit on single mouse click
	**multiEdit**              bool       True       Allow setting value for cells in multiple rows (str, int, float, or custom implementation)
	**align**                  str        left       Horizontal text alignment.
	**html**                   bool       False      Use a html delegate for painting the cells.
	**image_ratio**            float      1.0        Aspect ratio when displaying thumbnails. For example 1.77777 for images in 16:9 format
	**hoverImage**             str                   Path to image o display when mouse is over cell.
	**headerIcon**             str                   Path to icon to show in the column header
	**isGroupingRow**          bool       False      Internal use only.
	**showTooltip**            bool       False      Show cells's text in tooltip when mouse is over it
	**cellContextMenu**        class                 Class to use for context menu.
	**showMenuOnDoubleClick**  bool       False      Show context menu (if any) when double clicking (or on single click if ``singleClick`` is True)
	**draggable**              bool       False      Allow dragging row when grabbing this column. Dragging must be enabled on the view

	# new
	**font** - only bold
	=====================      =======    =======    ============================================================

	More things only used in a few places (silly names to make them easier to find)
	* columnIsDraggable
    """
	_IS_COLUMN_CLASS = True
	_global_defaults = {
	    'code': '',
	    'name': '',
	    'nicename': '',
	    'datatype': 'text',
	    'cellClass': None,
	    'editable': False,
	    'grouping': True,
	    'columnGroup': None,
	    'hidden': False,
	    'private': False,
	    #'width': 50,
	    'datatype': 'text',
	    'icon': '',
	    'tooltip': '',
	    'backgroundColor': None,
	    'textColor': None,
	    'singleClick': False,
	    'multiEdit': True,
	    'align': 'left',
	    'html': False,

	    'wordwrap': False,
	    'lineBreaks': False,

	    'image_ratio': None,
	    #'image_getter': None,
	    'hoverImage': None,
	    #'headerImage': None, # todo: clean up headerImage, headerIcon
	    'headerIcon': None,
	    'isGroupingRow': False,
	    'showTooltip': False,
	    'cellContextMenu': None,

	    # let's get everything in here at some point
	    'showMenuOnDoubleClick': False,
	    'draggable': False,

	    'font': {}
	}
	"""
	"S:/pipeline/programfiles/rv/rv-win32-x86-3.12.20/bin/rvio.exe"  "C:\qvisten_pipeline\knutvigsen_q111.rv"    -outfps 24  -codec "avc1"  -quality 0.9  -outgamma 0.8  -rthreads 8   -v  -o "C:\qvisten_pipeline\knutvigsen_q111.mov"
	"""
	_defaults = {}
	def __init__(self,
	             code = None,
	             nicename = None,
	             datatype = None,
	             editable = None,
	             gridConfig = None,
	             **kwargs):
		args =  dict((k,v) for k,v in locals().items() \
		            if v and k in ('code', 'nicename', 'datatype',
		                           'editable', 'gridConfig'))
		kwargs.update(args)
		self.gridConfig = gridConfig

		slef = self.__dict__
		for k, v in kwargs.items():
			# cant do self.__dict__.update(kwargs), because passed callables
			# aren't included for some reason
			slef[k] = v

		for k,v in self._defaults.items():
			if k not in slef or slef[k] is None:
				slef[k] = v

		for k,v in self._global_defaults.items():
			if k not in slef or slef[k] is None:
				slef[k] = v

		self._CODE = self.code

		self.code = self.code or self.name
		self.name = self.code # idiot

		if not self.nicename:
			self.nicename = self._get_nicename(self.code)


	def _get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])



class ColumnList(DictMixin):
	__logname = 'qgrid.columns.Columns'
	__debug = qshot.loggers.register_logger(__logname).debug

	def __init__(self, columns=None, data=None, columnOrder=None, gridConfig=None):
		self.__debug('')
		if columns[0].get('code') != ' ':
			columns.insert(0, {'code': ' ',
			                   'datatype': 'str',
			                   'groupHack': True,
			                   'name': ' ',
			                   'nicename': ' ',
			                   'hidden': True,
			                   'width': 30})
		self.gridConfig = gridConfig

		# TODO: Watch out for mismatch, dual entries in columnOrder (rulletrappen description)
		columns = columns or []
		if data:
			print 'ColumnList.data?'
			self.DATA = data or []

		self._columns_ = []#columns
		for i, c in enumerate(columns):
			if isinstance(c, dict):
				c = Column(gridConfig=gridConfig, **c)
				c.FANCY_NEW = False
			else:
				c.FANCY_NEW = True
			c.num = i
			self._columns_.append(c)

			if c.get('tooltip'):
				c['tooltip'] = '<b>%s</b><br>%s' \
			        % (c['nicename'], c['tooltip'].replace('\n','<br>'))
			else:
				c['tooltip'] = '<b>%s</b>' % c['nicename']

			if 'qshot-dev' in __file__:
				# add debug data - but we only want this on the header
				c['tooltip'] += '<br>-------------------------------------------<br><b>%s</b>' % c['code']
				tooltipData = c.__dict__.copy()
				for k in ('FANCY_NEW','CODE','tooltip','gridConfig'):
					tooltipData.pop(k,None)
				c['tooltip'] += '<pre>'+pprint.pformat(tooltipData)+' #3030211'

			if c['datatype'] in ('int','float'):
				# todo: datatype percent - float/int editor with percent - maybe percent delegate?
				c['align'] = 'right'

		# re order columns if needed
		if columnOrder:
			self.setColumnOrder(columnOrder)

		# set col number after reordering
		for i,c in enumerate(self._columns_):
			c['num'] = i

		self.__dict__.update(
		    dict([(c['name'], c) for c in self._columns_]))
		self


	def __getattr__(self, key):
		#self.__debug('')
		if isinstance(key, int):
			raise TypeError('cannot do int shit %s'%i)
			#return self._columnList[i]
		elif key in self.__dict__:
			return self.__dict__[key]
		raise AttributeError(key)
	__getitem__ = __getattr__

	def __iter__(self):
		return iter(self._columns_)


	def setColumnsVisibility(self, columnsHidden, columnsVisible):
		self.__debug('')

		if columnsHidden:
			for name in columnsHidden:
				if hasattr(self, name):
					getattr(self, name)['hidden'] = True

		if columnsVisible:
			for name in columnsVisible:
				col = getattr(self, name, None)
				if col:
					if col['private']:
						col['hidden'] = True
					else:
						getattr(self, name)['hidden'] = False


	def setColumnsWidth(self, columnsWidth):
		# for each entry, check that column actually exists; may be left over from old prefs
		self.__debug('')
		for name, width in columnsWidth.items():
			if hasattr(self, name):
				getattr(self, name)['width'] = width


	def setColumnOrder(self, columnOrder):
		self.__debug('')
		by_name = dict([(c['name'], c) for c in self._columns_])
		ordered = []
		for name in columnOrder:
			if name not in by_name:
				# col has been saved in last session, but not found in current config
				# most likely, it has been removed from the ColumnConfig
				pass
			else:
				ordered.append(by_name[name])

		# add newly created columns that don't exist in the saved list
		for c in self._columns_:
			if c['name'] not in columnOrder:
				ordered.insert(c['num'], c)
		self._columns_ = ordered


	def isHidden(self, name):
		self.__debug('')
		if not isinstance(name, basestring):
			print 'Expected string, got '+str(type(name)).split("'")[1]
		return self.get(name)['hidden']
		#return name not in [c['name'] for c in self.getHidden()]


	def isVisible(self, name):
		self.__debug('')
		return not self.isHidden(name)

	def hide(self, name):
		self.__debug('')
		col = self.get(name)
		col['hidden'] = True # emit
		return col

	def show(self, name):
		self.__debug('')
		col = self.get(name)
		col['hidden'] = False # emit
		return col

	def getVisible(self):
		self.__debug('')
		return [c for c in self._columns_ if not c['hidden']]

	def getHidden(self):
		self.__debug('')
		return [c for c in self._columns_ if c['hidden']]

	def getAll(self):
		self.__debug('')
		return self.getColumns(hidden=False)
	"""
	private columns fail
	def getColumns(self, hidden=False, private=False):
		self.__debug('')
		columns = []
		for c in self._columns_:
			if not hidden and c.hidden:
				continue
			if not private and c.private:
				continue
			columns.append(c)
		return columns

	def getColumnNames(self, hidden=True, private=False):
		self.__debug('')
		return [c['name'] for c in self.getColumns(hidden, private)]
	"""

	def getColumns(self, hidden=False):
		self.__debug('')
		colNames = self.getColumnNames(hidden=hidden)
		columns = []
		for c in colNames:
			if not hasattr(self, c):
				print 'Missing column config:',c
				continue
			columns.append(self.__dict__[c])
		return columns


	def getColumnNames(self, hidden=True):
		self.__debug('')
		if hidden:
			names = [c['name'] for c in self]
		else:
			#[c for c in columns if c.get('visibility',True)]
			names = [c['name'] for c in self._columns_ if not c['hidden']]
		return names


	def getColumnWidths(self):
		'''Returns list of tuples containing (column number, name, width)'''
		self.__debug('')
		return [(i, c['name'], c.get('width')) for i, c in enumerate(self._columns_)]


	def get(self, x):#, default=-1):
		self.__debug('')
		if isinstance(x, QtCore.QModelIndex):
			num = x.column() # fastgrid
		elif isinstance(x, int):
			num = x
		elif isinstance(x, basestring):
			try:
				num = self.getColNum(x)
			except Exception as err:
				if not default:
					raise err
				else:
					return default
		else:
			if default:
				return default
			raise TypeError('Expected column number (int) or name (string), got %s'\
						    % str(type(x)).split("'")[1].split("'")[0])

		if num > len(self._columns_)-1 and default != -1:
			return self._columns_[default]
		return self._columns_[num]

	def find(self, key, value):
		self.__debug('')
		return [c for c in self if c[key]==value]

	def findOne(self, key, value):
		cols = [c for c in self if c.get(key)==value]
		if len(cols)>1:
			raise Exception("More than one column matches filter criteria: '%s'=='%s'")
		if cols:
			return cols[0]


	def getColName(self, colNum):
		self.__debug('')
		if not isinstance(colNum, int):
			raise TypeError('Expected int, got %s' % str(type(colNum)).split("'")[1])
		return self.getColumnNames()[colNum]


	def getColNum(self, colName):
		self.__debug('')
		if not isinstance(colName, basestring):
			raise TypeError('Expected string, got %s' % str(type(colName)).split("'")[1])
		for i, name in enumerate(self.getColumnNames()):
			if name==colName:
				return i
		raise ColumnError("No column named %s found" % colName)



##	def getColumnsFromModel(self):
##		self.__debug('')
##		if not self.DATA.ROWS:
##			return []
##		modelColumns = sorted(self.DATA.ROWS[0].keys())
##		columns = {}
##		for c in modelColumns:
##			columns[c] = {
##				'name': c,
##				'type': type(c)
##			}
##		return columns
##	def _typeName(self, value):
##		self.__debug('')
##		return str(type(value)).split("'")[1].split("'")[0]
##
##	def guessType(self, name):
##		self.__debug('')
##		if not self.DATA:
##			return None
##		rows = self.DATA.ROWS
##		for row in rows:
##			if row[name]['value'] is None:
##				continue
##			if isinstance(row[name]['value'], list):
##				return list
##			elif isinstance(row[name]['value'], tuple):
##				return tuple
##			elif isinstance(row[name]['value'], dict):
##				return dict
##			elif isinstance(row[name]['value'], unicode):
##				return unicode
##			elif isinstance(row[name]['value'], int):
##				return int
##			elif isinstance(row[name]['value'], float):
##				return float
##		return str