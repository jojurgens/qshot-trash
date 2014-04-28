from _import_modules import *
import qshot.loggers

from qshot.lib.dicts import DictMixin

class ColumnConfig(object):
	def do_that_thing(self):
		self.columns = []
		defaultWidths = self.args['defaultColumnWidths']
		widthOverrides = self.args['gridConfig'].get('columnWidth_overrideShitbang', {})

		for entry in self._columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
					'grouping': code not in self.args['no_grouping'],
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
				    'width':    widthOverrides.get(code, defaultWidths.get(code, 50))
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				#if entry.width is None:
				entry.width = widthOverrides.get(entry.code, defaultWidths.get(entry.code, 50))
				self.columns.append(entry)
##				debug = {
##				    'orig': entry.width,
##				    'widthOverrides': widthOverrides.get(code),
##				    'defaults': defaultWidths.get(code)
##				}
##
##				if entry.code in widthOverrides:
##					entry.width = widthOverrides[entry.code]
##				else:
##					entry.width = defaultWidths.get(entry.code, 50)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])


{'SORT_FIELD': 0,
 'code': 153,
 'created_at': 50,
 'created_by_str': 50,
 'due_date': 115,
 'duration_str': 72,
 'estimate_str': 52,
 'hack': 0,
 'id': 40,
 'projectname': 64,
 'sg': 423,
 'start_date': 111,
 'status': 64,
 'step': 74,
 'thumbnail': 39,
 'updated_at': 120,
 'updated_by_str': 75,
 'usernames': 64},

class Column(DictMixin):
	_IS_COLUMN_CLASS = True
	_global_defaults = {
	    'name': '',
	    'nicename': '',
	    'datatype': 'text',
	    'cellClass': None,
	    'editable': False,
	    'grouping': True,
	    'hidden': False,
	    'width': 50,
	    'datatype': 'text',
	    'icon': '',
	    'tooltip': '',
	    'backgroundColor': None,
	    'textColor': None,
	    'singleClick': False,
	    'grouping': True,
	    'align': 'left',
	    'html': False,
	    'wordwrap': False,
	    'image_ratio': None,
	    #'image_getter': None,
	    'hoverImage': None,
	    #'headerImage': None, # todo: clean up headerImage, headerIcon
	    'headerIcon': None,
	    'isGroupingRow': False,
	    'showTooltip': False,
	    'cellContextMenu': None,

	    # let's get everything in here at some point
	    'showMenuOnDoubleClick': False
	}
	_defaults = {}

	def __init__(self, code=None, nicename=-1, datatype=-1, editable=-1, **kwargs):
		args = dict((k,v) for k,v in locals().items() \
		            if v!=-1 and k in ('code', 'nicename', 'datatype', 'editable')) #  backw comp cunt
		kwargs.update(args)

		if not nicename:
			kwargs['nicename'] = self._get_nicename(code)

		self.__dict__ = self._global_defaults.copy()
		self.__dict__.update(self._defaults.copy())
		for k, v in kwargs.items():
			# cant do self.__dict__.update(kwargs), cause passed callables
			# aren't included for some reason
			setattr(self, k, v)

		if not self.code:
			self.code = self.name
		else:
			self.name = self.code

		self.niceName = kwargs.get('nicename', kwargs.get('niceName', self._get_nicename(self.code)))


	def _get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])



class ColumnList(DictMixin):
	__logname = 'qgrid.columns.Columns'
	__debug = qshot.loggers.register_logger(__logname).debug

	def __init__(self, columns=None, data=None, columnOrder=None):
		self.__debug('')
		# TODO: Watch out for mismatch, dual entries in columnOrder (rulletrappen description)
		columns = columns or []
		if data:
			print 'ColumnList.data?'
			self.DATA = data or []

		self._columns_ = []#columns
		for i, c in enumerate(columns):
			if isinstance(c, dict):
				c = Column(**c)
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
				if hasattr(self, name):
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


	def get(self, x, default=-1):
		self.__debug('')

		if isinstance(x, int):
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

		if num > len(self._columns_) and default != -1:
			return default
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