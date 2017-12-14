import time
import pywintypes
import config as appconfig
import qshot.programs.msproject as _msproject
from qshot.programs.msproject import connect, _log, MsTask
import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)

COLUMN_MAPPING = dict((x['qs_key'], x) for x in appconfig.COLUMNS)

class MsProject(object):
	_log = _loggers.register_logger(_LOGNAME+'.TaskList')
	def __init__(self, lazy=False):
		self.verbosity = 3
		self.start_time = 0
		self.Application, self.ProjectFile = None, None
		self.warnings = []
		if not lazy:
			self.load()


	def connect(self):
		"""Connect to MsProject, using ``win32com``"""
		self.Application, self.ProjectFile = _msproject.connect(self.verbosity, self.start_time)


	def load(self, visible_only=True, skip_inactive=appconfig.SKIP_INACTIVE):##, row_range=None):
		"""
		* Call ``get_ms_tasks()`` to get tasks from MsProject
		* Call ``get_qshot_tasks()`` to get database records for tasks and users from qshot
		* Call ``match_tasks()`` to find matches between the two, orphan Qshot tasks and orphan Ms tasks

		This should be refactored so that Qshot fetching is done separately, probably by app

		Sets bunch of properties:

		  * `ms_tasks` (dict) - All ms tasks that have a Qshot task id, as dict keyed by Qshot id
		  * `ms_task_orphans` (list) - Ms task that have no Qshot task id.
		  * `matches` (dict) - Ms and Qs tasks with matching Qshot task ids, as dict keyed by Qshot id
		  * `ms_retired_tasks` (list) - Ms tasks that *do* have a Qshot id, but no match
		     found in Qshot - most likely because the Qshot task has been retired.
		  * `orphans_db` - Qshot tasks with no matching task found in MsProject

		This method is called automatically by ``__init__`` unless ``lazy`` is False
		"""
		# TODO: maybe this should be iteralbel or page'able or something
		if not self.Application:
			self.connect()

##		# get tasks from MsProject
##		self.tasks, self.orphans, self.all_tasks = self.get_ms_tasks()
##
##	def get_ms_tasks(self, filtered=True, skip_inactive=appconfig.SKIP_INACTIVE, row_range=None):
		# TODO: this should be a class on its own
		tm = time.time()
		self.log(1, 'Find Ms tasks')

# row_range is disabled for now
##		if row_range:
##			if not isinstance(row_range, (list, tuple))\
##			   or row_range and len(row_range)!= 2\
##			   or not isinstance(row_range[0], (int,long)) \
##			   or not isinstance(row_range[1], (int,long)):
##				raise TypeError('row_range must be list with 2 ints')

		ms_tasks = {}
		orphans = [] # tasks with no Qshot id
		all_tasks = []
		com_objects = self._get_com_objects(visible_only, skip_inactive)

		for i,obj in enumerate(com_objects):
# row_range is disabled for now
##			# t is a COMObject/CDispatch object
##			if row_range and i < row_range[0]+1:
##				continue
##			elif row_range and i > row_range[1]-2:
##				row_range
##				break
			if not obj:
				raise RuntimeError('task is None')
			if skip_inactive and not obj.Active:
				continue

			mstask = QsMsTask(obj)
			all_tasks.append(mstask)

			task_id = mstask.qs_id
			if task_id in (None, ''):
				self.add_warning('Missing Qshot Task Id: %s (%s, %s)' \
				                 % (mstask.Name, mstask.get_step(), mstask['UniqueID']))
				orphans.append(mstask)
			else:
				if task_id in ms_tasks:
					self.add_warning('Duplicate Qshot Task Id: %s' % task_id)
					ms_tasks[task_id] = None # will probably fail elsewhere but deal with that later
					#raise RuntimeError('More than row has Qshot Task Id %s' % task_id)
				ms_tasks[task_id] = mstask
				mstask.id = task_id

		message = 'Found %i Ms tasks in %s seconds' % (len(ms_tasks), round(time.time()-tm, 1))
		self.log(1, message)
		self.tasks, self.orphans, self.all_tasks = ms_tasks, orphans, all_tasks

	def _get_com_objects(self, visible_only, skip_inactive):
		if visible_only:
			# Project loop through filtered tasks
			# http://answers.microsoft.com/en-us/msoffice/forum/msoffice_project-mso_winother/project-loop-through-filtered-tasks/a364cd55-0b16-4f8c-bc1a-9b6192c96179
			skip_inactive = False
			self.Application.SelectAll()
			selected_tasks = self.Application.ActiveSelection.Tasks
			if not selected_tasks:
				return {}, {}
			tasks = [x for x in self.Application.ActiveSelection.Tasks]
		else:
			tasks = self.ProjectFile.Tasks
		return tasks

	def log(self, level, message):
		_msproject._log('', 1, message, self.verbosity, self.start_time, -4)
		return message

	def add_warning(self, message):
		self.warnings.append(message)
		self._log.warn(message)
		self.log(1, message)

	def load_all_columns(self):
		"""
		Reads all columns in MsProject. Returns dict with all data. Calling
		this method will set all data on the MsTask inxtances as well."""
		columns = [(c['ms_key'], c['qs_key']) for c in appconfig.COLUMNS]
		columns = sorted(set(columns))
		taskdata = []

		for task in self.all_tasks:
			entry = {'qshot': {}}
			for ms_key, qs_key in columns:
				try:
					value = task[ms_key]
				except pywintypes.com_error as err:
					entry.setdefault('errors', [])
					entry['errors'].append((ms_key, qs_key, err.excepinfo[2]))
				else:
					entry[ms_key] = value
					entry['qshot'][qs_key] = value

					entry[ms_key] = value
					entry['qshot'][qs_key] = value
			taskdata.append(entry)
		return taskdata

##		for qs_key, ms_key in _msproject.COLUMN_MAPPING.items():
##			value = task[c['ms_key']]
##			entry[c['ms_key']] = value
##			entry['qshot'][c['qs_key']] = value

	def save_cache(self, filepath):
		self.load_all_columns()
		from qshot import Path
		pickle = Path(filepath)
		data = {
		    'tasks': self.tasks,
		    'orphans': self.orphans
		}
		pickle.write(data=data, pickle=True)
		reread = pickle.read(pickle=True)
		reread


class QsMsTask(_msproject.MsTask):
	booger = True
	def __init__(self, *args, **kwargs):
		_msproject.MsTask.__init__(self, *args, **kwargs)

	@property
	def qs_id(self): # qshot specific
		value = self.__getattr__(COLUMN_MAPPING['id']['ms_key'])
		if value:
			# Georg and his silly text columns...
			return int(self.__getattr__(COLUMN_MAPPING['id']['ms_key']))
		else:
			return None

	@qs_id.setter
	def qs_id(self, value):
		self.setattr(self.obj, COLUMN_MAPPING['id']['ms_key'], value)

	@property
	def qs_task_code(self): # qshot specific
		return self.__getattr__(COLUMN_MAPPING['code']['ms_key'])

	@qs_task_code.setter
	def qs_task_code(self, value):
		self.setattr(self.obj, COLUMN_MAPPING['code']['ms_key'], value)


	def get_step(self, name_only=True): # qshot specific
		step = self.__getattr__(COLUMN_MAPPING['step']['ms_key'])
		#if step in STEPS:
		#	step = STEPS[step]
		#self._step = step
		if name_only:
			return step.split(' ')[-1]
		return step

	#@step.setter
	#def step(self, value):
	#	colname = COLUMN_MAPPING['step']
	#	setattr(self.obj, colname, step)

##	@property
##	def entity(self): # qshot specific
##		data = {'entity_type': self.entity_type,
##		        'code':        self.Name,
##		        'id':          self.__getattr__(COLUMN_MAPPING['entity_id'], int)}
##		self._entity = data
##		return data

	@property
	def task(self): # qshot specific
		data = {'entity_type': 'Task',
		        'code':         self.taskname,
		        'id':           self.qs_id}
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

if __name__=='__main__':
	cachefile = r'C:\qvisten_pipeline\qshot-dev\qshot\apps\ms_project_sync\msproject.pickle'
	msp = MsProject()
	#msp.load_cache()
	msp.load(visible_only=False, skip_inactive=False)
	taskdata = msp.load_all_columns()
	msp.save_cache(r'C:\qvisten_pipeline\qshot-dev\qshot\apps\ms_project_sync\msproject.pickle')