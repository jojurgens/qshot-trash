import qshot
from . import lib
from .__init__ import WRAP_WIN32_OBJECTS
from qshot.qsix import basestring
from qshot.qsix import map2
if WRAP_WIN32_OBJECTS:
	from .object_types import MsTask

##def _get_application_project(**kwargs):
##	"""
##	Helper function that can take existing MsProject Application and ActiveProject
##	com objects and oh blast it, write , simply
##	returns them. If not, connects to Microsoft Project and Connects to Microsoft Project and returns MsProject application as ``<COMObject MSProject.Application>``,
##	and the currently active project file as ``<COMObject <unknown>>``
##	(``application.ActiveProject``)."""
##	application = kwargs.pop('application', kwargs.pop('app', None))
##	project = kwargs.pop('project', None)
##	if kwargs is None or application is None:
##		application, project = lib.connect()
##	return application, project

def add(name='', before=None, active_project=None, **properties):
	"""
	Adds a Task object to a Tasks collection.

	Args:
		name (:obj:`str`, optional): The name of the new task.
			The default value is an empty string ("").
		before (:obj:`int`, optional): The position of the task in its containing
			collection. The default value is the position of the last item in the collection.
		**properties (optional): Additional properties that will be set on the task. Case in-sensitive
		active_project (:obj:`COMObject`, optional): A Microsoft Project ``win32com``
		    instance. If ``None``, a new connection is established automatically.

	Returns:
		The created Task as a `Mstask` object. ::

	  >>> task = add('My Task', before=1, duration=2, resourcenames='Bobby Bang')
	  >>> task
	  <COMObject Add>
	  >>> task.name
	  u'My Task'
	  >>> task.ResourceNames
	  u'Bobby Bang'

	https://msdn.microsoft.com/en-us/VBA/Project-VBA/articles/tasks-add-method-project
	"""
	if not active_project:
		application, active_project = lib.connect()

	name = name or properties.pop('Name', '')
	before = before or properties.pop('Before', None)
	if before:
		task = active_project.Tasks.Add(name, before)
	else:
		task = active_project.Tasks.Add(name)

	for k, v in properties.items():
		if v is None:
			v = ''
		setattr(task, k, v)

	return MsTask(task) if WRAP_WIN32_OBJECTS else task

def task_count():
	"""https://msdn.microsoft.com/en-us/VBA/Project-VBA/articles/tasks-count-property-project"""
	application, project = lib.connect()
	return project.Tasks.count

def find_duplicates(tasks, columns, visible_only=False):
	if isinstance(columns, basestring):
		columns = list(columns)

	if tasks and visible_only:
		raise qshot.exc.ArgumentError('Cannot use visible_only argument when passing tasks')

	if not tasks:
		app, prj = _get_application_project()
		if visible_only:
			app.SelectAll()
			tasks = app.ActiveSelection.Tasks
		else:
			tasks = prj.Tasks

	if WRAP_WIN32_OBJECTS:
		tasks = map2(MsTask, tasks)

	taskdict = {}
	for t in tasks:
		key = tuple([getattr(t, c) for c in columns])
		taskdict.setdefault(key, [])
		taskdict[key].append(t)

	result = [t for t in taskdict.values() if len(t) > 1]
	if WRAP_WIN32_OBJECTS:
		result = [map2(MsTask, x) for x in result]
	return result

if __name__=='__main__':
	add('Bobby Banana')
##if __name__=='__main__':
##	import task
##	dupes = find_duplicates(None, ['Name','Text4'], False)
##	for i, tasks in enumerate(dupes):
##		print'\n\t' + '\n\t'.join(['%s - %s/%s' % (x.UniqueId, x.Name, x.Text4) for x in tasks])
##		for t in tasks:
##			t.text14 = 'dupe'
##			t.text15 = t.Name+' '+t.Text4.split(' ')[-1]
##	dupes