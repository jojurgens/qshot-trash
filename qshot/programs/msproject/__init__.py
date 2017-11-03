import time
import traceback
import pythoncom
import win32com.client
import _property_mixin


# NOTES:
"""
Filter Object (Project)
https://msdn.microsoft.com/en-us/vba/project-vba/articles/filter-object-project

Represents a filter in Project. The Filter object is a member of the
Filters collection. Using the Filter Object The following example applies a
critical task filter to the active project.

ActiveProject.TaskFilters("Critical").Apply
"""

# Lookup Qshot column names to corresponding internal Project column name
COLUMN_MAPPING = {
    'step': 'Text4',
    'entity_id': 'Text1',
    'task_id': 'Text2'
}


DATE_FORMAT = '%Y-%m-%d %H:%M'
#DATE_FORMAT2 = '%Y-%m-%d'

class _Pickled_CDispatch(object):
	def __init__(self, data):
		self.__dict__ = data
		self.__dict__['changes'] = {}

	def __setattribute__(self, key, value):
		self.changes[key] = value
		self.__dict__[key] = value

class MsTask(object):
class MsTask(_property_mixin.MsPropertyMixin):
	_date_format = '%m/%d/%y %H:%M:%S' # 2014-2-5 9:00:00 AM # USE REPR!
	def __init__(self, task, date_format=DATE_FORMAT):
		self.date_format = date_format
		#self._task = task
		self.obj = task
		self.entity_type = 'Asset'
		self._cached = {}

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


	def _get_cached_attr(self, key, datatype=None):
		attr = '_'+key.lower()
		if not hasattr(self, attr):
			value = getattr(self.obj, key)
			self.obj.__dict__.setdefault('_pickleable', {})
			self.obj._pickleable[key] = value

			if datatype:
				if key=='Text2' and datatype in (int, long, float) and value=='':
					# I put the task ids in a tet column on Kutoppen, silly me
					value = None
				else:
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
		return self._get_cached_attr(COLUMN_MAPPING['task_id'], int)

	@property
	def step(self): # qshot specific
		step = self._get_cached_attr(COLUMN_MAPPING['step'])
		if step in STEPS:
			step = STEPS[step]
		self._step = step
		return step

	@property
	def entity(self): # qshot specific
		data = {'entity_type': self.entity_type,
		        'code':        self.Name,
		        'id':          self._get_cached_attr(COLUMN_MAPPING['entity_id'], int)}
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


class ConnectionError(Exception):
	"""Failed to connect to MS Project"""
	pass

class ActiveDocumentError(Exception):
	"""Could not find an active document in MS Project"""
	pass

def connect(verbosity=3, start_time=None):
	"""
	Connect to MsProject, using ``win32com``.
	Returns the MsProject application as ``<COMObject MSProject.Application>``, 
	and the currently active project file as ``<COMObject <unknown>>``
	(``application.ActiveProject``).
	"""
	_log('', 1, 'Connect to MsProject', verbosity, start_time, -2)
	try:
		application = win32com.client.Dispatch('MSProject.Application')
	except Exception as err:
		raise ConnectionError('Could not connect to Project application - ' + repr(err))
	try:
		project = application.ActiveProject
	except Exception as err:
		msg = ('\nCould not find any active Project document. Usually, this'
		       '\nmeans that either no document is loaded in Project, or a'
		       '\ndialog box is currently open in it.'
		       '\nPlease make sure that you have loaded am mpp file, and that'
		       '\nProject isnt busy doing something else')
		print msg
		raise ActiveDocumentError('Could not find any active Project document - ' + repr(err))
	#_log('', 1, 'Connected to MsProject', verbosity, start_time, -2)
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


COLUMNS = ['ACWP',
           'Active',
           'ActualCost',
           'ActualDuration',
           'ActualFinish',
           'ActualOvertimeCost',
           'ActualOvertimeWork',
           'ActualOvertimeWorkProtected',
           'ActualStart',
           'ActualWork',
           'ActualWorkProtected',
           'Application',
           'Assignments',
           'BCWP',
           'BCWS',
           'Baseline10BudgetCost',
           'Baseline10BudgetWork',
           'Baseline10Cost',
           'Baseline10DeliverableFinish',
           'Baseline10DeliverableStart',
           'Baseline10Duration',
           'Baseline10DurationEstimated',
           'Baseline10DurationText',
           'Baseline10Finish',
           'Baseline10FinishText',
           'Baseline10FixedCost',
           'Baseline10FixedCostAccrual',
           'Baseline10Start',
           'Baseline10StartText',
           'Baseline10Work',
           'Baseline1BudgetCost',
           'Baseline1BudgetWork',
           'Baseline1Cost',
           'Baseline1DeliverableFinish',
           'Baseline1DeliverableStart',
           'Baseline1Duration',
           'Baseline1DurationEstimated',
           'Baseline1DurationText',
           'Baseline1Finish',
           'Baseline1FinishText',
           'Baseline1FixedCost',
           'Baseline1FixedCostAccrual',
           'Baseline1Start',
           'Baseline1StartText',
           'Baseline1Work',
           'Baseline2BudgetCost',
           'Baseline2BudgetWork',
           'Baseline2Cost',
           'Baseline2DeliverableFinish',
           'Baseline2DeliverableStart',
           'Baseline2Duration',
           'Baseline2DurationEstimated',
           'Baseline2DurationText',
           'Baseline2Finish',
           'Baseline2FinishText',
           'Baseline2FixedCost',
           'Baseline2FixedCostAccrual',
           'Baseline2Start',
           'Baseline2StartText',
           'Baseline2Work',
           'Baseline3BudgetCost',
           'Baseline3BudgetWork',
           'Baseline3Cost',
           'Baseline3DeliverableFinish',
           'Baseline3DeliverableStart',
           'Baseline3Duration',
           'Baseline3DurationEstimated',
           'Baseline3DurationText',
           'Baseline3Finish',
           'Baseline3FinishText',
           'Baseline3FixedCost',
           'Baseline3FixedCostAccrual',
           'Baseline3Start',
           'Baseline3StartText',
           'Baseline3Work',
           'Baseline4BudgetCost',
           'Baseline4BudgetWork',
           'Baseline4Cost',
           'Baseline4DeliverableFinish',
           'Baseline4DeliverableStart',
           'Baseline4Duration',
           'Baseline4DurationEstimated',
           'Baseline4DurationText',
           'Baseline4Finish',
           'Baseline4FinishText',
           'Baseline4FixedCost',
           'Baseline4FixedCostAccrual',
           'Baseline4Start',
           'Baseline4StartText',
           'Baseline4Work',
           'Baseline5BudgetCost',
           'Baseline5BudgetWork',
           'Baseline5Cost',
           'Baseline5DeliverableFinish',
           'Baseline5DeliverableStart',
           'Baseline5Duration',
           'Baseline5DurationEstimated',
           'Baseline5DurationText',
           'Baseline5Finish',
           'Baseline5FinishText',
           'Baseline5FixedCost',
           'Baseline5FixedCostAccrual',
           'Baseline5Start',
           'Baseline5StartText',
           'Baseline5Work',
           'Baseline6BudgetCost',
           'Baseline6BudgetWork',
           'Baseline6Cost',
           'Baseline6DeliverableFinish',
           'Baseline6DeliverableStart',
           'Baseline6Duration',
           'Baseline6DurationEstimated',
           'Baseline6DurationText',
           'Baseline6Finish',
           'Baseline6FinishText',
           'Baseline6FixedCost',
           'Baseline6FixedCostAccrual',
           'Baseline6Start',
           'Baseline6StartText',
           'Baseline6Work',
           'Baseline7BudgetCost',
           'Baseline7BudgetWork',
           'Baseline7Cost',
           'Baseline7DeliverableFinish',
           'Baseline7DeliverableStart',
           'Baseline7Duration',
           'Baseline7DurationEstimated',
           'Baseline7DurationText',
           'Baseline7Finish',
           'Baseline7FinishText',
           'Baseline7FixedCost',
           'Baseline7FixedCostAccrual',
           'Baseline7Start',
           'Baseline7StartText',
           'Baseline7Work',
           'Baseline8BudgetCost',
           'Baseline8BudgetWork',
           'Baseline8Cost',
           'Baseline8DeliverableFinish',
           'Baseline8DeliverableStart',
           'Baseline8Duration',
           'Baseline8DurationEstimated',
           'Baseline8DurationText',
           'Baseline8Finish',
           'Baseline8FinishText',
           'Baseline8FixedCost',
           'Baseline8FixedCostAccrual',
           'Baseline8Start',
           'Baseline8StartText',
           'Baseline8Work',
           'Baseline9BudgetCost',
           'Baseline9BudgetWork',
           'Baseline9Cost',
           'Baseline9DeliverableFinish',
           'Baseline9DeliverableStart',
           'Baseline9Duration',
           'Baseline9DurationEstimated',
           'Baseline9DurationText',
           'Baseline9Finish',
           'Baseline9FinishText',
           'Baseline9FixedCost',
           'Baseline9FixedCostAccrual',
           'Baseline9Start',
           'Baseline9StartText',
           'Baseline9Work',
           'BaselineBudgetCost',
           'BaselineBudgetWork',
           'BaselineCost',
           'BaselineDeliverableFinish',
           'BaselineDeliverableStart',
           'BaselineDuration',
           'BaselineDurationEstimated',
           'BaselineDurationText',
           'BaselineFinish',
           'BaselineFinishText',
           'BaselineFixedCost',
           'BaselineFixedCostAccrual',
           'BaselineStart',
           'BaselineStartText',
           'BaselineWork',
           'BudgetCost',
           'BudgetWork',
           'CPI',
           'CV',
           'CVPercent',
           'Calendar',
           'CalendarGuid',
           'CalendarObject',
           'Confirmed',
           'ConstraintDate',
           'ConstraintType',
           'Contact',
           'Cost',
           'Cost1',
           'Cost10',
           'Cost2',
           'Cost3',
           'Cost4',
           'Cost5',
           'Cost6',
           'Cost7',
           'Cost8',
           'Cost9',
           'CostVariance',
           'Created',
           'Critical',
           'Date1',
           'Date10',
           'Date2',
           'Date3',
           'Date4',
           'Date5',
           'Date6',
           'Date7',
           'Date8',
           'Date9',
           'Deadline',
           'DeliverableFinish',
           'DeliverableGuid',
           'DeliverableName',
           'DeliverableStart',
           'DeliverableType',
           'Duration',
           'Duration1',
           'Duration10',
           'Duration10Estimated',
           'Duration1Estimated',
           'Duration2',
           'Duration2Estimated',
           'Duration3',
           'Duration3Estimated',
           'Duration4',
           'Duration4Estimated',
           'Duration5',
           'Duration5Estimated',
           'Duration6',
           'Duration6Estimated',
           'Duration7',
           'Duration7Estimated',
           'Duration8',
           'Duration8Estimated',
           'Duration9',
           'Duration9Estimated',
           'DurationText',
           'DurationVariance',
           'EAC',
           'EarlyFinish',
           'EarlyStart',
           'EarnedValueMethod',
           'EffortDriven',
           'ErrorMessage',
           'Estimated',
           'ExternalTask',
           'Finish',
           'Finish1',
           'Finish10',
           'Finish2',
           'Finish3',
           'Finish4',
           'Finish5',
           'Finish6',
           'Finish7',
           'Finish8',
           'Finish9',
           'FinishSlack',
           'FinishText',
           'FinishVariance',
           'FixedCost',
           'FixedCostAccrual',
           'FixedDuration',
           'Flag1',
           'Flag10',
           'Flag11',
           'Flag12',
           'Flag13',
           'Flag14',
           'Flag15',
           'Flag16',
           'Flag17',
           'Flag18',
           'Flag19',
           'Flag2',
           'Flag20',
           'Flag3',
           'Flag4',
           'Flag5',
           'Flag6',
           'Flag7',
           'Flag8',
           'Flag9',
           'FreeSlack',
           'GroupBySummary',
           'Guid',
           'HideBar',
           'Hyperlink',
           'HyperlinkAddress',
           'HyperlinkHREF',
           'HyperlinkScreenTip',
           'HyperlinkSubAddress',
           'ID',
           'IgnoreResourceCalendar',
           'IgnoreWarnings',
           'Index',
           'IsDurationValid',
           'IsFinishValid',
           'IsPublished',
           'IsStartValid',
           'LateFinish',
           'LateStart',
           'LevelIndividualAssignments',
           'LevelingCanSplit',
           'LevelingDelay',
           'LinkedFields',
           'Manual',
           'Marked',
           'Milestone',
           'Name',
           'Notes',
           'Number1',
           'Number10',
           'Number11',
           'Number12',
           'Number13',
           'Number14',
           'Number15',
           'Number16',
           'Number17',
           'Number18',
           'Number19',
           'Number2',
           'Number20',
           'Number3',
           'Number4',
           'Number5',
           'Number6',
           'Number7',
           'Number8',
           'Number9',
           'Objects',
           'OutlineChildren',
           'OutlineCode1',
           'OutlineCode10',
           'OutlineCode2',
           'OutlineCode3',
           'OutlineCode4',
           'OutlineCode5',
           'OutlineCode6',
           'OutlineCode7',
           'OutlineCode8',
           'OutlineCode9',
           'OutlineLevel',
           'OutlineNumber',
           'OutlineParent',
           'Overallocated',
           'OvertimeCost',
           'OvertimeWork',
           'Parent',
           'PathDrivenSuccessor',
           'PathDrivingPredecessor',
           'PathPredecessor',
           'PathSuccessor',
           'PercentComplete',
           'PercentWorkComplete',
           'PhysicalPercentComplete',
           'Placeholder',
           'PredecessorTasks',
           'Predecessors',
           'PreleveledFinish',
           'PreleveledStart',
           'Priority',
           'Project',
           'RecalcFlags',
           'Recurring',
           'RegularWork',
           'RemainingCost',
           'RemainingDuration',
           'RemainingOvertimeCost',
           'RemainingOvertimeWork',
           'RemainingWork',
           'ResourceGroup',
           'ResourceInitials',
           'ResourceNames',
           'ResourcePhonetics',
           'Resources',
           'ResponsePending',
           'Resume',
           'ResumeNoEarlierThan',
           'Rollup',
           'SPI',
           'SV',
           'SVPercent',
           'ScheduledDuration',
           'ScheduledFinish',
           'ScheduledStart',
           'SplitParts',
           'Start',
           'Start1',
           'Start10',
           'Start2',
           'Start3',
           'Start4',
           'Start5',
           'Start6',
           'Start7',
           'Start8',
           'Start9',
           'StartDriver',
           'StartSlack',
           'StartText',
           'StartVariance',
           'Status',
           'StatusManagerName',
           'Stop',
           'SubProjectReadOnly',
           'Subproject',
           'SuccessorTasks',
           'Successors',
           'Summary',
           'TCPI',
           'TaskDependencies',
           'TeamStatusPending',
           'Text1',
           'Text10',
           'Text11',
           'Text12',
           'Text13',
           'Text14',
           'Text15',
           'Text16',
           'Text17',
           'Text18',
           'Text19',
           'Text2',
           'Text20',
           'Text21',
           'Text22',
           'Text23',
           'Text24',
           'Text25',
           'Text26',
           'Text27',
           'Text28',
           'Text29',
           'Text3',
           'Text30',
           'Text4',
           'Text5',
           'Text6',
           'Text7',
           'Text8',
           'Text9',
           'TotalSlack',
           'Type',
           'UniqueID',
           'UniqueIDPredecessors',
           'UniqueIDSuccessors',
           'UpdateNeeded',
           'VAC',
           'WBS',
           'WBSPredecessors',
           'WBSSuccessors',
           'Warning',
           'Work',
           'WorkVariance']