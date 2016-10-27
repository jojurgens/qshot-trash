import time
import traceback
import pythoncom
import win32com.client


# Lookup Qshot column names to corresponding internal Project column name
COLUMNS = {
    'step': 'Text4',
    'entity_id': 'Text1',
    'task_id': 'WBS'
}


DATE_FORMAT = '%Y-%m-%d %H:%M'
#DATE_FORMAT2 = '%Y-%m-%d'

class MsTask(object):
	_date_format = '%m/%d/%y %H:%M:%S' # 2014-2-5 9:00:00 AM # USE REPR!
	def __init__(self, task, date_format=DATE_FORMAT):
		self.date_format = date_format
		#self._task = task
		self.obj = task
		self.entity_type = 'Asset'
		self._cached = {}

	def __getstate__(self):
		data = self.__dict__.copy()
		del(data['obj'])
		return data

	def __setstate__(self, memo):
		#obj = self.__class__(self, task=None, entity_type=None)
		self.__dict__.update(memo)


	def _get_cached_attr(self, key, datatype=None):
		attr = '_'+key.lower()
		if not hasattr(self, attr):
			value = getattr(self.obj, key)
			if datatype:
				value = datatype(value)
			elif 'PyTime' in repr(value):
				##value = dt.datetime.strptime(str(value), self.date_format)
				# The pywin32 extensions package includes an external PyTime
				# type to handle time values coming back from COM objects.
				# It was built before the Python standard library had the datetime
				# types. If your datetime value is "sane" (ie is anywhere between
				# 1970 and 2038) you can use the datetime's .from_timestamp
				# constructor method. If not, you'll have to use PyTime's individual
				# properties to construct the datetime object.
				# http://timgolden.me.uk/python/win32_how_do_i/use-a-pytime-value.html
				value = dt.datetime.fromtimestamp(int(value))
			attr = '_'+key.lower()
			setattr(self, attr, value)
			setattr(self, attr, value)
			self._cached[key] = (value, datatype)
			return value
		return getattr(self, attr)

##	def _set_cached_attr(self, key, value, datatype):
##		attr = '_'+key.lower()
##		setattr(self, attr, value)


	def _get_date(self, key):
		value = self._get_cached_attr(key, int)
		return value


	def get(self, key, datatype=None, use_cache=True):
		if not use_cache and hasattr(self, '_'+key.lower()):
			delattr(self, '_'+key.lower())

		value = self._get_cached_attr(key)

		if 'PyTime' in repr(value):
			#value = dt.datetime.strptime(str(value), self.date_format)
			"""The pywin32 extensions package includes an external PyTime type to
			handle time values coming back from COM objects. It was built before the
			Python standard library had the datetime types. If your datetime value is
			"sane" (ie is anywhere between 1970 and 2038) you can use the datetime's
			.from_timestamp constructor method. If not, you'll have to use PyTime's
			individual properties to construct the datetime object.
			http://timgolden.me.uk/python/win32_how_do_i/use-a-pytime-value.html
			"""
			value = dt.datetime.fromtimestamp(int(value))
		return value
	__getitem__ = get

	def set(self, key, value):
		if key in self.obj._prop_map_get_.keys():
			setattr(self.obj, key, value)
			if key in self.__dict__.keys():
				self.__dict__[key] = value
		else:
			raise AttributeError("MsProject.Task has no attribute named '%s'"%key)
	__setitem__ = set

	@property
	def Active(self):
		return self._get_cached_attr('Active')

	@property
	def Name(self):
		return self._get_cached_attr('Name')

	@property
	def Work(self):
		return self._get_cached_attr('Work')
	@Work.setter
	def Work(self, value):
		if value is None:
			value = 0
		self.obj.Work = value


	@property
	def ActualWork(self):
		return self._get_cached_attr('ActualWork')
##	@ActualWork.setter
##	def ActualWork(self, value):
##		if value is None:
##			value = 0
##		self.obj.ActualWork = value
##
##
	@property
	def RemainingWork(self):
		return self._get_cached_attr('RemainingWork')
##	@RemainingWork.setter
##	def RemainingWork(self, value):
##		if value is None:
##			value = 0
##		self.obj.RemainingWork = value


	@property
	def Start(self):
		return None
		return self._get_date('Start')

	@property
	def Finish(self):
		return None
		return self._get_date('Finish')

	@property
	def ResourceNames(self):
		value = self._get_cached_attr('ResourceNames')
		# qvisten hacks
		if 'verlie' in value:
			value = 'Morten Overlie'
		if 'Tangseth' in value:
			value = 'Oyvind Tangseth'
		return value


	# qvisten/qshot specific methods:
	@property
	def taskname(self):
		self._code = '%s_%s' % (self.Name, self.step)
		return self._code

	@property
	def task_id(self): # qshot specific
		return self._get_cached_attr(COLUMNS['task_id'], int)

	@property
	def step(self): # qshot specific
		step = self._get_cached_attr(COLUMNS['step'])
		if step in STEPS:
			step = STEPS[step]
		self._step = step
		return step

	@property
	def entity(self): # qshot specific
		data = {'entity_type': self.entity_type,
		        'code':        self.Name,
		        'id':          self._get_cached_attr(COLUMNS['entity_id'], int)}
		self._entity = data
		return data

	@property
	def task(self): # qshot specific
		data = {'entity_type': 'Task',
		        'code':         self.taskname,
		        'id':           self.task_id}
		self._task = data
		return data


	@property
	def work_hours(self):
		hours = round(self.Work / 60, 2)
		self._work_hours = hours
		return hours

	@property
	def work_days(self):
		hours = round(self.Work / 60 / 7.5,  2)
		self._work_days = hours
		return hours


##	@property
##	def Text10(self):
##		return getattr(self.obj, 'Text10')
##	@Text10.setter
##	def Text10(self, value):
##		setattr(self.obj, 'Text10', value)
##
##	@property
##	def ID(self):
##		return int(self.obj.ID)
##
##	@property
##	def Priority(self):
##		return int(self.obj.Priority)
##	@Priority.setter
##	def Priority(self, value):
##		self.obj.Priority = value


def connect(verbosity=3, start_time=None):
	_log('', 1, 'Connect to MsProject', verbosity, start_time, -2)
	try:
		application = win32com.client.Dispatch('MSProject.Application')
	except:
		raise RuntimeError('Coul not connect to Project application')
	try:
		project = application.ActiveProject
	except:
		raise RuntimeError('Could not find active project document')
	_log('', 1, 'Connected to MsProject', verbosity, start_time, -2)
	return application, project


def _log(prefix, level, text, verbosity, start_time=0, stack=-2):
	tb = traceback.extract_stack()
	line = tb[stack][1]

	if level <= verbosity:
		if start_time:
			print '[{0}] {1:>3}  {2:>5}: {3}'\
			      .format(prefix, tb[-3][1], round(time.time()-start_time, 2), text)
		else:
			print '[%s] %s' % (prefix, text)


def _log_dict(level, data, verbosity):
	if level <= verbosity:
		print '-'*100
		for k in sorted(data.keys()):
			_log('', 2, '{0:>16} - {1}'.format(k, data[k]), verbosity)
		print '-'*100