from .task_status import TaskChanges
from . import task_status as _task_status
tk = _task_status.ChangedTask.keys
ck = _task_status.ChangeEntry.keys

def handle_task_status_changed(basj):
	tasks = TaskChanges(basj)
	tasks.changed_tasks[0].__dict__
	tasks.changed_tasks[0].change_entries[0].__dict__
	tasks.filter_tasks(task_step='model')
	tasks.filter_tasks(task_step='model', task_status='tfix')
	tasks.filter_changes(new_status='ip')
	tasks.group_changes([ck.new_status])
	return piss