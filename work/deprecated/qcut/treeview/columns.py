from __future__ import print_function
from ._import_modules import *
from qshot.qsix import unicode
from qshot.qsix import basestring

class Columns(object):
	def __init__(self,
	             columns=None,
	             data=None,
		         columnOrder=None,
	             columnHide=None,
	             columnHideOverride=None,
		         **kwargs):
		'''
		:param list columns:
		  A list of columns to display. If None, the column list is extracted
		  from ``data``. Overrides ``columnOrder``
		:param list data:
		  The model's data. The column information is extracted from here, unless
		  ``columns`` is passed.
		:param list/dict columnConfig:
		   Bunch of settings. ``columnOrder`` and ``columnHide`` arguments override
		   equivalent ``order`` and ``hide`` attributes here.
		:param list columnOrder:
		  List of columns in the order they are displayed. Overridden by the
		  ``columns`` argument. Any columns found in ``data`` that are not
		  listed here, are appended to the end of the list in alphabetical order.
		:param list columnHide:
		  Columns that will be hidden when gui is launched. Wildcards supported.
		:param list columnHideOverride:
		  Overrides hiding specific columns that are listed (with wildcards) in ``columnHide``.
		'''
		if columns:
			raise Exception('nigger')
		self.DATA = data
		self._columnOrder = columnOrder or []
		self._columnHide = columnHide or []
		#columns = columns or self._columnOrder # LAME LAME LAME
		#self._columnHideOverride = columnHideOverride or []

		# decrepate bunch of this shit
		self._displayOrder = None
		self._columnList = []
		self._internalKeys = list(self.__dict__.keys())
		self._internalKeys.append('_internalKeys')

		if not columns and not columnOrder and data:
			columns = self.getColumnsFromModel()
		elif not columns:
			# showing empty TreeView
			columns = dict([(c, {'name':c}) for c in columnOrder])
		import time

		# apply that funky shit
		TM = time.time()
		for k, col in columns.items():
			#tm = time.time()
			typ = self.guessType(k)
			#print k.ljust(15), str(typ).ljust(15), time.time()-tm
			col.update({
			    'hidden': k in self._columnHide,
			    'visible': k not in self._columnHide,
			    'type': typ
			})
		#print 'TOTAL', time.time()-TM

		self.__dict__.update(columns)

		self._displayOrder = self.getColumnNames()

		for i, k in enumerate(self._displayOrder):
			if not hasattr(self, k):
				continue
			self._columnList.append(self[k])
		1

	def __getattr__(self, key):
		if isinstance(key, int):
			return self._columnList[i]
		elif key in self.__dict__:
			return self.__dict__[key]
		raise KeyError('%s (%s)' % (key, self.__class__.__name__))
	__getitem__ = __getattr__

	def _typeName(self, value):
		return str(type(value)).split("'")[1].split("'")[0]

	def guessType(self, name):
		rows = self.DATA.ROWS
		for row in rows:
			if row[name]['value'] is None:
				continue
			if isinstance(row[name]['value'], list):
				return list
			elif isinstance(row[name]['value'], tuple):
				return tuple
			elif isinstance(row[name]['value'], dict):
				return dict
			elif isinstance(row[name]['value'], unicode):
				return unicode
			elif isinstance(row[name]['value'], int):
				return int
			elif isinstance(row[name]['value'], float):
				return float
		return str

	def getColNum(self, colName):
		if not isinstance(colName, basestring):
			raise TypeError('Expected string, got %s' % self._typeName(colName))
		for i, name in enumerate(self.getColumnNames(hidden=True)):
			if name==colName:
				return i
		raise ColumnError("No column named %s found" % colName)

##			else:
##				if RAISE_ON['missing_column']:
##					raise ValueError("No column named %s found" % colName)
##				else:
##					return -666


	def get(self, x):
		'''When given a column number *or* name, returns *both* the number and the name'''
		if isinstance(x, int):
			colNum = x
			colName = self.getColName(x)
		elif isinstance(x, basestring):
			colNum = self.getColNum(x)
			colName = x
		else:
			raise TypeError('Expected column number (int) or name (string), got %s'\
						    % str(type(x)).split("'")[1].split("'")[0])
		return colNum, colName

	def applyPrefs(self, prefs):
		'''Apply preferences stored by QSettings, for column visibility,
		width, etc. This takes precendence over default values.'''
		try:
			self.prefs = prefs
			self.defaults = {
				'columnsHidden': self._columnHide[:]}

			if prefs['columnsHidden']:
				for k in prefs['columnsHidden']:
					# todo: Force hiding
					if k not in self._columnHide:
						self._columnHide.append(k)
				for k in prefs['columnsVisible']:
					#if k=='audio_offset':
					#	continue
					# todo: Force hiding
					if k in self._columnHide:
						self._columnHide.remove(k)
		except Exception as err:
			print('error 838', err)


	def getColName(self, colNum):
		if not isinstance(colNum, int):
			raise TypeError('Expected int, got %s' % self._typeName(colNum))
		return self.getColumnNames(hidden=True)[colNum]

	def isVisible(self, colName):
		#col = isinstance(col, basestring) and col or self.getColName(col)
		if isinstance(colName, int):
			print('Warning: isVisible expects string, got '+self._typeName(colName))
			colName = self.getColName(colName)
		if not isinstance(colName, basestring):
			print('Expected string, got '+self._typeName(colName))

		return colName not in self._columnHide

	def isHidden(self, colName):
		return (True, False)[self.isVisible(colName)]

	def getVisible(self):
		return self.getColumns(hidden=False)

	def getHidden(self):
		return self._columnHide

	def getAll(self):
		return self.getColumns(hidden=False)

	def getList(self):
		return self._columnList

	def getColumns(self, hidden=False):
		colNames = self.getColumnNames(hidden=hidden)
		columns = []
		for c in colNames:
			if c not in self.__dict__:
				print('Missing column config:',c)
				continue
			columns.append(self.__dict__[c])
		return columns

	def getColumnNames(self, hidden=False):
		# Optimze calls to this, gets called a lot
		# Should be able to auto set some property
		colNames = self._columnOrder \
			and self._columnOrder or sorted(self.__dict__.keys())
		colNames = [c for c in colNames if c not in self._internalKeys]
		#columnsOrdered = []self._columnOrder[:] # copy!

		if hidden:
			return colNames#[c for c in colNames if c not in columnsOrdered]
		else:
			return [c for c in colNames if c not in self._columnHide]
		#if c not in colNames and

		return columnsOrdered

	def getColumnsFromModel(self):
		if not self.DATA.ROWS:
			return []
		modelColumns = sorted(self.DATA.ROWS[0].keys())
		columns = {}
		for c in modelColumns:
			columns[c] = {
				'name': c,
				'type': type(c)
			}
		return columns