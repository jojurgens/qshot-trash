import os, sys, time, datetime
from ._import_modules import *
from ._import_modules import _QBrush
from . import _import_modules as CONFIG
import UserList
from qshot.qsix import unicode
from qshot.qsix import basestring

class DisplayData(object):
	'''Convert list of keys/values to list of dicts for each entry,
	containing all required formatting info etc.

	We try to handle as much as possible of the formatting in this class, rather
	than in the model's ``data`` method. ``Model.data`` is called tens of
	thousands of times, so performing lots of function calls and data lookups
	there will slow the display down. For example, there is no need to figure
	out the font or text color of a cell every time it is refreshed by
	``Model.data``; we might as well set that here while parsing the data that
	will be displayed.


	:prama str idField:
	  Name of a field containing a unique value, used to identify each row.
	  For example the primary key for a database record. Optional.
	'''
	def __init__(self, data, idField='', **kwargs):
		self.timing = {
		    'setText': 0,
		    'setAlign': 0,
		    'setThumbnail': 0,
		    'setTextColor': 0,
		    'setBackgroundColor': 0,
		    'setTooltip': 0,
		    'timecodes': []
		}
##		empty = False
##		if not data:
##			# no data passed. Gui will be empty, but still we need to add a fake row
##			# to avoid lots of errors elsewhere. This really needs to be improved
##			data = [dict([(k,'') for k in kwargs['columnOrder']])]
##			empty = True

		self._data_orig = data
		try:
			data = deepcopy(data) # do we need to do this. probably decrepate
		except:
			pass # dont care. Decrepate: Should be handled outside! Maybe not
		self._args = kwargs

		for i, row in enumerate(data):
			row = row.copy()
			for k in row: # blahhhrggh, refactor this, bitch
				if isinstance(row[k], dict):
					keys = list(row[k].keys())
					if any([ (row[k].get('cell') and 'value' in keys),
						     (keys==['image']),
						     ('image' in keys and 'value' in keys) ]):
						# By default when cell entry is a dict, we'll just show it's value.
						# Except if entry is a properly formatted DisplayDict cell entry,
						# in which case we'll just use that
						pass
					else:
						row[k] = {TEXTKEY: row[k]}
				else:
					row[k] = {TEXTKEY: row[k]}

				defaults = {
			        'name': k,
			        TEXTKEY: '',
				    'value_display': '',
				    'value_edit': '',
				    'value_sort': '',
			        'editable': True,
			        'font': None,
			        'image': None,
			        'tooltip': None,
			        'backgroundColor': None,
			        'textColor': None,
				    'isGroupingRow': False,
			        'align': None# _QVariant(Qt.AlignLeft | Qt.AlignVCenter)
			    }
				for dk in defaults.keys():
					if dk not in row[k]:
						row[k][dk] = defaults[dk]

				self.setText(k, row)

			#if self._args:# and not empty:
			self.setThumbnail(row)
			self.setTooltip(row)
			self.setBackgroundColor(row)
			self.setTextColor(row)
			self.setAlign(row)

			data[i] = row

		#UserList.UserList.__init__(self, data)
		self.data = data
		self.COLS = data
		self.ROWS = data


	# couple of list like methods. Don't overdo it.
	def __len__(self):
		return len(self.ROWS)

	def __iter__(self):
		for row in self.ROWS:
			yield row

	def getKeyed(self, key):
		'''Returns data list as dict, keyed by ``key``.

		For example:

		  >> data = Data([{'a': 'a1', 'b': 'b1'}, {'a': 'a2', 'b': 'b2'}])
		  >> data.keyed('a')
		  {'a1': {'a': 'a1', 'b': 'b1'}, 'a2': {'a': 'a2', 'b': 'b2'}}
		'''
		return dict([((s['id']['value'],id(s)), s) for s in data])


	def setText(self, k, row):
		cell = row[k]
		value = cell[TEXTKEY]

		if cell['value_edit'] and cell['value_display']:
			return

		if cell.get('cellType')=='combine': # refactor: separate merged field method run after this
			source_values = []
			cell['value_edit'] = {}
			for col in cell['sourceColumns']: # col = cell['sourceColumns'][0]
				if isinstance(row[col], dict):
					source_values.append(row[col]['value'])
					cell['value_edit'][col] = row[col]['value']
				else:
					source_values.append(row[col])
					cell['value_edit'][col] = row[col]
			cell['value_display'] = cell['format'] % tuple(source_values)
			cell['value_edit'] = cell
			cell['value_sorte'] = source_values
			return

##		if value is None:
##			value = '' # datatype of field?

		if isinstance(value, (list, tuple)):
			#value = ', '.join(value)
			value = str(value)

		elif cell.__class__.__name__=='Path':
			value = unicode(value)

		elif isinstance(value, dict):
			value = unicode(value)

		elif not isinstance(value, basestring):
			cell['value_display'] = unicode(value)
			cell['value_edit'] = value
			return

		cell['value_display'] = value
		cell['value_edit'] = value

		if isinstance(value, basestring):
			cell['value_sort'] = value.lower()
		else:
			cell['value_sort'] = value



	def setAlign(self, row):

		left = Qt.AlignLeft | Qt.AlignVCenter
		center = Qt.AlignCenter | Qt.AlignVCenter
		right =  Qt.AlignRight | Qt.AlignVCenter

		for cell in row.values():# alwasy align numbers to the right
			if cell.get('align'):
				#if cell['align']=='left':
				#	cell['align'] = left
				#if isinstance(cell['align'], _QVariant):
				#	continue
				if cell['align']=='right':
					cell['align'] = right
				elif cell['align'] == 'center':
					cell['align'] = center
				else:
					raise ValueError('align')
			elif isinstance(cell[TEXTKEY], (int, float)) and not cell.get('align'):
				cell['align'] = right


	def setThumbnail(self, row):
		tm = time.time()
		for s in row.values():
			if s['image']:
				icon = QtGui.QIcon()
				pixmap = QtGui.QPixmap(s['image'])#, QtCore.QSize(360, 220))
				#pixmap.scaled(QtCore.QSize(360, 220))
				#pixmap.width(444)
				icon.addPixmap(pixmap, QtGui.QIcon.Normal, QtGui.QIcon.Off)
##				try:
##					pixmap.scaled(16, 16, QtCore.Qt.KeepAspectRatio)
##				except:
##					pass
				s['tooltip'] = unicode(s['image']) # decrepate!
				s['image'] = icon
				s['pixmap'] = pixmap

		self.timing['setThumbnail'] += time.time()-tm


	def setTextColor(self, row):

##		def _CONFIG.qtColors(first, second):
##			# Returns CONFIG.qtColors for standard and dark theme.'''
##			return (_QBrush(_QColor(*first)), _QBrush(_QColor(*second)))

		for cell in row.values():
			col = cell['textColor']
			if col in CONFIG.qtColors:
				cell['textColor'] = ((_QBrush(CONFIG.qtColors[col]),
				                      _QBrush(CONFIG.qtColors[col])))


	def setBackgroundColor(self,row):
		for cell in row.values():
			col = cell['backgroundColor']
			if col in CONFIG.qtColors:
				# TODO: alternate light dark.
				cell['backgroundColor'] = ((_QBrush(CONFIG.qtColors[col]), _QBrush(CONFIG.qtColors[col])),
				                           (_QBrush(CONFIG.qtColors[col]), _QBrush(CONFIG.qtColors[col])))

	def setTooltip(self, row):
		pass

	def setFont(self, row):
		font = _QFont()
		font.setBold(True)


	def hasData(self):
		if len(self._data_orig)==1 \
		   and all([x is None for x in self._data_orig[0].values()]):
			return False
		return True

	def getById(self, id):
		items = [x for x in self.__iter__() if x['id']==id]
		assert len(items)==1
		return items[0]


	def filterDuplicateNames(self, key):
		filtered = {}
		for row in self:
			value = row[key][TEXTKEY]
			filtered.setdefault(value, [])
			filtered[value].append(row)
		dupes = []
		for rows in filtered.values():
			if len(rows)>1:
				dupes.extend(rows)
		return self.__class__(dupes)


	def filterUniqueNames(self, key):
		filtered = {}
		for row in self:
			value = row[key][TEXTKEY]
			filtered.setdefault(value, [])
			filtered[value].append(row)
		unique = []
		for rows in filtered.values():
			if len(rows)==1:
				unique.extend(rows)
		return self.__class__(unique)


	def filterLargerSmaller(self, operation, key, value):
		filtered = []
		for row in self:
			colValue = float(row[key][TEXTKEY])
			if operation=='>' and colValue > value:
				filtered.append(row)
			elif operation=='<' and colValue < value:
				filtered.append(row)
			elif operation=='>=' and colValue >= value:
				filtered.append(row)
			elif operation=='>=' and colValue <= value:
				filtered.append(row)
		return self.__class__(filtered)


