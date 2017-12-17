from  qshot.programs.msproject import connect, _log
import qshot.programs.msproject as msp
from config import COLUMNS
QSHOT_COLUMNS = dict((x['qs_key'],x['ms_key']) for x in COLUMNS)

#class _QshotProperties(object):
class MsTask(msp.MsTask):

	@property
	def qs_id(self): # qshot specific
		return self.__getattr__(QSHOT_COLUMNS['id'])
	@qs_id.setter
	def qs_id(self, value): # qshot specific
		return self.__setattr__(QSHOT_COLUMNS['id'], value)

	@property
	def qs_code(self): # qshot specific
		return self.__getattr__(QSHOT_COLUMNS['code'])
	@qs_code.setter
	def qs_code(self, value):
		setattr(self.obj, QSHOT_COLUMNS['code'], value)

	@property
	def qs_step(self):
		setattr(self.obj, QSHOT_COLUMNS['code'], value)
	#@qs_step.setter
	#def qs_step(self, value):
	#	setattr(self.obj, QSHOT_COLUMNS['code'], value)

##	def __setattr__(self, colname, value):
##		# This sis such a hack, but cvant get prooerty setters to work, because they call
##		if colname.startswith('qs_'):
##			colname = QSHOT_COLUMNS[colname[3:]]
##		elif colname in QSHOT_COLUMNS:
##			colname = QSHOT_COLUMNS[colname[3:]]
##		super(MsTask, self).__setattr__(colname, value)

##class MsTask(msp.MsTask, _QshotProperties):
	"""
	Subclass of `qshot.programs.msproject.MsTask` which wraps COM objects fetched
	from MicroSoft Project. This is another wrapper around that class, adding
	some Qshot properties.
	"""
	def __init__(self, *args, **kwargs):
		super(MsTask, self).__init__(*args, **kwargs)


	def get_step(self, name_only=True): # qshot specific
		step = self.__getattr__(QSHOT_COLUMNS['step'])
		#if step in STEPS:
		#	step = STEPS[step]
		#self._step = step
		if name_only:
			return step.split(' ')[-1]
		return step

	@property
	def entity(self): # qshot specific
		data = {'entity_type': 'Asset',
		        'code':        self.Name,
		        'id':          self.qs_id}
		self._entity = data
		return data

	@property
	def task(self): # qshot specific
		data = {'entity_type': 'Task',
		        'code':         self.qs_code,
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
	app, proj = connect()
	task = app.ActiveSelection.Tasks[0]
	task = MsTask(task)
	task.qs_code
	task.Name = 'ddldd'
	task.qs_code = 'abrakadabra'