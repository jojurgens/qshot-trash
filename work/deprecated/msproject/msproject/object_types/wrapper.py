from __future__ import division
import _task_properties
from qshot.qsix import basestring
from qshot.qsix import long
ASSERT_VALUE_WAS_SET = False

DATE_FORMAT = '%Y-%m-%d %H:%M'
#DATE_FORMAT2 = '%Y-%m-%d'

class _Pickled_CDispatch(object):
	def __init__(self, data):
		self.__dict__ = data
		self.__dict__['changes'] = {}

	def __setattribute__(self, key, value):
		self.changes[key] = value
		self.__dict__[key] = value

class WrappedObject(object):
	def __init__(self, obj, column_mapping=None):
		self.__dict__.update({
		    'obj': obj,
		    '_cache': {},
		    '_column_mapping': column_mapping or {}
		})

		self.__dict__['A'] = self.__dict__ # hack, for easier WingIde StackData navigation

	def __getstate__(self):
		data = self.__dict__.copy()
		data['_PICKLED'] = True
		data['obj'] = self.obj._pickleable
		if 'qs_task' in data:
			data['qs_task'] = self.qs_task.extract()
			data['qs_task']['ms_task'] = data
		return data

	def __setstate__(self, memo):
		memo['obj'] = _Pickled_CDispatch(memo['obj'])
		self.__dict__.update(memo)

	def __getattr__(self, colname):#, datatype=None):
		attr = self._cached_name(colname)
		if attr not in self.__dict__:
			value = getattr(self.obj, colname)
			self.obj.__dict__.setdefault('_pickleable', {})
			self.obj._pickleable[colname] = value

##			if datatype:
##				if colname=='Text2' and datatype in (int, long, float) and value=='':
##					# I put the task ids in a text column on Kutoppen, silly me
##					value = None
##				else:
##					value = datatype(value)
##
##			elif 'PyTime' in repr(value):
##				value = pytime_to_datetime(value)

			self.__dict__[attr] = value
			self._cache[attr] = value
			return value
		return self.__dict__[attr]
	__getitem__ = __getattr__

##	def _get_date(self, key):
##		value = self.__getattr__(key, int)
##		return value

	_marker = object()
	def get(self, colname, datatype=None, use_cache=True, default=_marker):
		name = self._cached_name(colname)
		if not use_cache and hasattr(self, name):
			delattr(self, name)
		value = self.__getattr__(colname)
		return value

	__getitem__ = get

	def setattr(self, colname, value):
		"""
		Set a value on the COM object. Note that this is the preferred method
		for setting values - rather than using `setattr(self.obj, 'foo', 'bar')`,
		sinve it will also update the cached attributes data"""
		# Get attr first on com object, so that we get an exception when trying to set none existant column
		getattr(self.obj, colname)
		setattr(self.obj, colname, value)

		if ASSERT_VALUE_WAS_SET:
			# test that value was actually set - this is slow and should be optional
			ms_value = getattr(self.obj, colname)
			if isinstance(ms_value, basestring) and isinstance(value, (int, long)):
				assert ms_value == str(value)
			elif colname=='ResourceNames':
				assert getattr(self.obj, colname).split('[')[0] == value
			else:
				assert getattr(self.obj, colname) == value

		attr = self._cached_name(colname)
		self.__dict__[attr] = value
		self._cache[attr] = value

##	def set(self, key, value):
##		if key in self.obj._prop_map_get_.keys():
##			setattr(self.obj, key, value)
##			if key in self.__dict__.keys():
##				self.__dict__[key] = value
##		else:
##			raise AttributeError("MsProject.Task has no attribute named '%s'"%key)
	__setitem__ = set

	def _cached_name(self, column):
		return '_' + column.lower()


class MsTask(WrappedObject, _task_properties.MsPropertyMixin):
	@property
	def work_hours(self):
		hours = round(self.Work // 60, 2)
		self._work_hours = hours
		return hours

	@property
	def work_days(self):
		hours = round(self.Work // 60 // 7.5,  2)
		self._work_days = hours
		return hours