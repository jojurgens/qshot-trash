import qshot.gui.datatypes.status
import qshot.qgrid.delegates

class _base_TaskSummaryCell(qshot.gui.datatypes.status.StatusCell):
	def __init__(self, *args, **kwargs):
		super(_base_TaskSummaryCell, self).__init__(*args, **kwargs)
		tasks = self._rowSourceData.get('tasks')
		self._cellTime = 0
		if not tasks:
			return

		"""
		Tasks are usually loaded separately, after the main entities.
		If entity.tasks is set to 'deferred_load', that means we're still
		waiting for the task data to arrive."""
		if 'TaskDetailsCell' in str(self):
			# fix this later
			return
		if tasks != 'deferred_load':
			step = self._columnConfig.step
			tasks_by_step = dict((t['step'], t) for t in tasks)
			task = tasks_by_step.get(step)
			self.value = task
			self.set_data(task)



class _base_TaskSummaryDelegate(qshot.qgrid.delegates.BaseDelegate):
	def _super_paintEmptyCell(self, *args):
		super(_base_TaskSummaryDelegate, self).paintEmptyCell(*args)
