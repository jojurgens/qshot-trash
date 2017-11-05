WRAP_WIN32_OBJECTS = True


from task import *
from lib import *
from util import *
from lib import _log, _log_dict
from object_types import MsTask

##import time
##import traceback
##import pythoncom
##import win32com.client
##import _property_mixin
##
##
### NOTES:
##"""
##Filter Object (Project)
##https://msdn.microsoft.com/en-us/vba/project-vba/articles/filter-object-project
##
##Represents a filter in Project. The Filter object is a member of the
##Filters collection. Using the Filter Object The following example applies a
##critical task filter to the active project.
##
##ActiveProject.TaskFilters("Critical").Apply
##"""
##
### Lookup Qshot column names to corresponding internal Project column name
##COLUMN_MAPPING = {
##    'step':      'Text4',
##    'entity_id': 'Text1',
##    'qs_task_id':   'Text2',
##    'qs_task_code':   'Text5'
##}
##
##
##DATE_FORMAT = '%Y-%m-%d %H:%M'
###DATE_FORMAT2 = '%Y-%m-%d'
##
##class _Pickled_CDispatch(object):
##	def __init__(self, data):
##		self.__dict__ = data
##		self.__dict__['changes'] = {}
##
##	def __setattribute__(self, key, value):
##		self.changes[key] = value
##		self.__dict__[key] = value
##
##
##class MsTask(_property_mixin.MsPropertyMixin):
##	_date_format = '%m/%d/%y %H:%M:%S' # 2014-2-5 9:00:00 AM # USE REPR!
##	def __init__(self, task, date_format=DATE_FORMAT):
##		self.date_format = date_format
##		#self._task = task
##		self.obj = task
##		self.entity_type = 'Asset'
##		self._cached = {}
##
##	def __getstate__(self):
##		data = self.__dict__.copy()
##		data['_PICKLED'] = True
##		data['obj'] = self.obj._pickleable
##		if 'qs_task' in data:
##			data['qs_task'] = self.qs_task.extract()
##			data['qs_task']['ms_task'] = data
##		return data
##
##	def __setstate__(self, memo):
##		memo['obj'] = _Pickled_CDispatch(memo['obj'])
##		self.__dict__.update(memo)
##
##
##	def _get_cached_attr(self, key, datatype=None):
##		attr = '_'+key.lower()
##		if not hasattr(self, attr):
##			value = getattr(self.obj, key)
##			self.obj.__dict__.setdefault('_pickleable', {})
##			self.obj._pickleable[key] = value
##			if datatype:
##				if key=='Text2' and datatype in (int, long, float) and value=='':
##					# I put the task ids in a text column on Kutoppen, silly me
##					value = None
##				else:
##					value = datatype(value)
##			elif 'PyTime' in repr(value):
##				value = pytime_to_datetime(value)
##			attr = '_'+key.lower()
##			setattr(self, attr, value)
##			setattr(self, attr, value)
##			self._cached[key] = (value, datatype)
##			return value
##		return getattr(self, attr)
##
####	def _set_cached_attr(self, key, value, datatype):
####		attr = '_'+key.lower()
####		setattr(self, attr, value)
##
##
##	def _get_date(self, key):
##		value = self._get_cached_attr(key, int)
##		return value
##
##	_marker = object()
##	def get(self, key, datatype=None, use_cache=True, default=_marker):
##		if not use_cache and hasattr(self, '_'+key.lower()):
##			delattr(self, '_'+key.lower())
##		value = self._get_cached_attr(key)
##		return value
##	__getitem__ = get
##
##	def set(self, key, value):
##		if key in self.obj._prop_map_get_.keys():
##			setattr(self.obj, key, value)
##			if key in self.__dict__.keys():
##				self.__dict__[key] = value
##		else:
##			raise AttributeError("MsProject.Task has no attribute named '%s'"%key)
##	__setitem__ = set
##
####	@property
####	def Active(self):
####		return self._get_cached_attr('Active')
####
####	@property
####	def Name(self):
####		return self._get_cached_attr('Name')
####
####	@property
####	def Work(self):
####		return self._get_cached_attr('Work')
####	@Work.setter
####	def Work(self, value):
####		if value is None:
####			value = 0
####		self.obj.Work = value
####
####
####	@property
####	def ActualWork(self):
####		return self._get_cached_attr('ActualWork')
######	@ActualWork.setter
######	def ActualWork(self, value):
######		if value is None:
######			value = 0
######		self.obj.ActualWork = value
######
######
####	@property
####	def RemainingWork(self):
####		return self._get_cached_attr('RemainingWork')
######	@RemainingWork.setter
######	def RemainingWork(self, value):
######		if value is None:
######			value = 0
######		self.obj.RemainingWork = value
####
####
####	@property
####	def Start(self):
####		return None
####		return self._get_date('Start')
####
####	@property
####	def Finish(self):
####		return None
####		return self._get_date('Finish')
##
##	@property
##	def ResourceNames(self):
##		value = self._get_cached_attr('ResourceNames')
##		# qvisten hacks
##		if 'verlie' in value:
##			value = 'Morten Overlie'
##		if 'Tangseth' in value:
##			value = 'Oyvind Tangseth'
##		return value
##
##
####	# qvisten/qshot specific methods:
####	@property
####	def taskname(self):
####		self._code = '%s_%s' % (self.Name, self.step)
####		return self._code
##
##	@property
##	def qs_task_id(self): # qshot specific
##		return self._get_cached_attr(COLUMN_MAPPING['qs_task_id'], int)
##
##	@qs_task_id.setter
##	def qs_task_id(self, value):
##		setattr(self.obj, COLUMN_MAPPING['qs_task_id'], value)
##
##	@property
##	def qs_task_code(self): # qshot specific
##		return self._get_cached_attr(COLUMN_MAPPING['qs_task_code'], int)
##
##	@qs_task_code.setter
##	def qs_task_code(self, value):
##		setattr(self.obj, COLUMN_MAPPING['qs_task_code'], value)
##
##
##	def get_step(self, name_only=True): # qshot specific
##		step = self._get_cached_attr(COLUMN_MAPPING['step'])
##		#if step in STEPS:
##		#	step = STEPS[step]
##		#self._step = step
##		if name_only:
##			return step.split(' ')[-1]
##		return step
##
##	#@step.setter
##	#def step(self, value):
##	#	colname = COLUMN_MAPPING['step']
##	#	setattr(self.obj, colname, step)
##
##	@property
##	def entity(self): # qshot specific
##		data = {'entity_type': self.entity_type,
##		        'code':        self.Name,
##		        'id':          self._get_cached_attr(COLUMN_MAPPING['entity_id'], int)}
##		self._entity = data
##		return data
##
##	@property
##	def task(self): # qshot specific
##		data = {'entity_type': 'Task',
##		        'code':         self.taskname,
##		        'id':           self.qs_task_id}
##		self._task = data
##		return data
##
##
##	@property
##	def work_hours(self):
##		hours = round(self.Work / 60, 2)
##		self._work_hours = hours
##		return hours
##
##	@property
##	def work_days(self):
##		hours = round(self.Work / 60 / 7.5,  2)
##		self._work_days = hours
##		return hours
##
####	@property
####	def Text10(self):
####		return getattr(self.obj, 'Text10')
####	@Text10.setter
####	def Text10(self, value):
####		setattr(self.obj, 'Text10', value)
####
####	@property
####	def ID(self):
####		return int(self.obj.ID)
####
####	@property
####	def Priority(self):
####		return int(self.obj.Priority)
####	@Priority.setter
####	def Priority(self, value):
####		self.obj.Priority = value
##
##
##class ConnectionError(Exception):
##	"""Failed to connect to MS Project"""
##	pass
##
##class ActiveDocumentError(Exception):
##	"""Could not find an active document in MS Project"""
##	pass
##
##def connect(verbosity=3, start_time=None):
##	"""
##	Connect to MsProject, using ``win32com``.
##	Returns the MsProject application as ``<COMObject MSProject.Application>``,
##	and the currently active project file as ``<COMObject <unknown>>``
##	(``application.ActiveProject``).
##	"""
##	tm = time.time()
##	_log('', 1, 'Connect to MsProject', verbosity, start_time, -2)
##	try:
##		application = win32com.client.Dispatch('MSProject.Application')
##	except Exception as err:
##		raise ConnectionError('Could not connect to Project application - ' + repr(err))
##	try:
##		project = application.ActiveProject
##	except Exception as err:
##		msg = ('\nCould not find any active Project document. Usually, this'
##		       '\nmeans that either no document is loaded in Project, or a'
##		       '\ndialog box is currently open in it.'
##		       '\nPlease make sure that you have loaded am mpp file, and that'
##		       '\nProject isnt busy doing something else')
##		print msg
##		raise ActiveDocumentError('Could not find any active Project document - ' + repr(err))
##	#_log('', 1, 'Connected to MsProject', verbosity, start_time, -2)
##	print 'connected', round(time.time()-tm, 3)
##	return application, project
##
##
##def pytime_to_datetime(value):
##	"""
##	The pywin32 extensions package includes an external PyTime type to
##	handle time values coming back from COM objects. It was built before the
##	Python standard library had the datetime types. If your datetime value
##	is "sane" (ie is anywhere between 1970 and 2038) you can use the
##	datetime's .from_timestamp constructor method. If not, you'll have to
##	use PyTime's individual properties to construct the datetime object.
##
##	http://timgolden.me.uk/python/win32_how_do_i/use-a-pytime-value.html
##
##	This function can be called on all values. It wil silently return the
##	original value if it is *not* a PyTime instance, so type checking is not
##	necessary.
##	"""
##	if 'PyTime' in repr(value):
##		#value = dt.datetime.strptime(str(value), self.date_format)
##		value = dt.datetime.fromtimestamp(int(value))
##	return value
##
##def _log(prefix, level, text, verbosity, start_time=0, stack=-2):
##	tb = traceback.extract_stack()
##	line = tb[stack][1]
##
##	if level <= verbosity:
##		if start_time:
##			print '[{0}] {1:>3}  {2:>5}: {3}'\
##			      .format(prefix, tb[-3][1], round(time.time()-start_time, 2), text)
##		else:
##			print '[%s] %s' % (prefix, text)
##
##
##def _log_dict(level, data, verbosity):
##	if level <= verbosity:
##		print '-'*100
##		for k in sorted(data.keys()):
##			_log('', 2, '{0:>16} - {1}'.format(k, data[k]), verbosity)
##		print '-'*100
##
##class ProjectStuff(object):
##	"""Just a collection of some useful stuff. Will be organized la"""
##
##
####if __name__=='__main__':
####	application, project = connect()
####	for t in project.tasks:
####		t.duration = day2sec(1)
####
####	# fails: https://msdn.microsoft.com/en-us/vba/project-vba/articles/taskgroups-object-project
####	project.TaskGroups2.Add("sdsd", "ResourceNames")
####	project.TaskGroups2("sdsd").GroupCriteria(1).Ascending = False
####
####	print task_count()
####	task = add('My Task', before=1, duration=2, resourcenames='Bobby Bang')
####	for i in range(10):
####		tm = time.time()
####		task.Name
####		print round(time.time()-tm, 3)
##
##
##def create_qshot_task(qstask):
##	ass = t.asset
##	usr = t.users
##	usernames = []
##	for usr in t._users:
##		usernames.append(usr.ms_project_name or '<%s>' % usr.shortname)
##	usernames = ';'.join(usernames)
##
##	args = {
##        'name':              ass.code,
##        colname('Step'):     t.step,
##        'Priority':          '',
##        'ResourceNames':     usernames,
##        colname('Status'):   t.status,
##        colname('Bid Days'): t.bid_days,
##        colname('Worked'):   t.worked,
##        colname('Asset Type'):   ass.type,
##        #colname('Days Adjust'):   t.days_adjust,
##    }
##	mstask = add(**args)
##	return mstask
##
##if __name__=='__main__':
##	application, project = connect()
##
##	import qshot.api as api
##	from qshot.apps.ms_project_sync.config import colname
##	tasks = api.find('Task', [['code','startswith', ['klara','mosk']],
##	                          ['projectname', 'is', 'kutoppen']])
##	assets = tasks.fetch_assets()
##	raw_input('sldkl')
##	ms_tasks = {}
##	for t in tasks:
##		ms_tasks.setdefault(ass.code, {})
##		ms_tasks[ass.code][t.step] = task
##
##	def set_predecessor(tasks, task, predecessor):
##		if task in tasks and predecessor in tasks:
##			tasks[task].Predecessors = tasks[predecessor].WBS
##
##	for assname, tasks in ms_tasks.items():
##		set_predecessor(tasks, 'model', 'design')
##		set_predecessor(tasks, 'look', 'model')
##		set_predecessor(tasks, 'shapes', 'model')
##		set_predecessor(tasks, 'rig', 'model')
##
####	# MsProject, you stupid shit
####	application.SelectAll()
####	for t in application.ActiveSelection.Tasks:
####		print t.Name
####		if not t.Name:
####			t.Delete()