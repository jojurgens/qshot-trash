from qshot.qt import Qc,Qg,Qt
import qshot.api.find as api_find
import qshot.sm.gui.sm_schedule.schedule_weeks_hakkebakke as chedule_weeks
import qshot.config_tasks as config_tasks
reload(config_tasks)

import datetime as dt
TODAY = dt.datetime.combine(dt.date.today(), dt.datetime.min.time())

class MoveShotsWidget(Qg.QDialog):
	def __init__(self, parent=None, shots=None):
		super(MoveShotsWidget, self).__init__(parent)
		#----------------------------------------------------------------------
		#----------------------------------------------------------------------

		message = 'Do you want to move the following\n shot%s to today?\n' % ['','s'][len(shots)>1]

		layout = Qg.QVBoxLayout(self)
		layout.addWidget(Qg.QLabel("Select shots to move to today"))

		self.listWidget = self._addMoveShots_ListWidget(shots)
		layout.addWidget(self.listWidget)

		button = Qg.QPushButton('Do It!')
		button.clicked.connect(self.goBaby)
		layout.addWidget(button)
		self.resize(300, 400)

	def goBaby(self):
		self.setCursor(Qt.BusyCursor)
		shots = [s.SHOT for s in self.listWidget.selectedItems()]
		shots
		for shot in shots:
			shot.sched_date = TODAY

		shots[0].commit()

		self.parent().reload()
		self.setCursor(Qt.ArrowCursor)
		self.close()
##		self.listWidget.load()
		#self.parent().setWeek('Week %i' % CURRENT_WEEK)


	def _addMoveShots_ListWidget(self, shots):
		return MoveShots_ListWidget(self, shots)


class MoveShots_ListWidget(Qg.QTreeWidget):
	def __init__(self, parent, shots):
		super(MoveShots_ListWidget, self).__init__(parent)
		self.setColumnCount(4)
		self.setSelectionMode(Qg.QAbstractItemView.ExtendedSelection)
		self.setIndentation(10)
		self.setAlternatingRowColors(True)

		for i, (label, width) in enumerate([('Status',30),('Week',30),
		                                    ('Date',80), ('Unit',30),
		                                    ('Shot',80)]):
			self.headerItem().setText(i, label)
			self.header().resizeSection(i, width)

		self.load(shots)


	def load(self, shots=None):
		if not shots:
			shots = get_overdue_shots()

		shots = sorted(shots, key=lambda x: (x.sched_date,x.code))
		for i, s in enumerate(shots):
			task = [t for t in s.tasks if t.step=='shoot']
			d = s.sched_date
			week = chedule_weeks.DAYS\
			    .get(d.strftime('%Y-%m-%d'), {})\
			    .get('week_schedule', '')

			item = Qg.QTreeWidgetItem(self)
			item.setText(1, str(week))
			item.setText(2, d.strftime('%a, %b %d'))
			item.setText(3, '%02d' % s.sched_unit)
			item.setText(4, s.code)
			#if task:
			#	item.setText(0, task[0].status)
			if task and task[0].status:
				item.setIcon(0, config_tasks.STATUSES.get(task[0].status).icon.QIcon)
				for i in range(0,5):
					color = config_tasks.get_status_color(task[0].status)
					item.setForeground(i, Qg.QBrush(Qg.QColor(*color)))
			item.SHOT = s


def get_overdue_shots():
	LINKED = {'Task': {'conditions':
	                   [{'conditions': [
	                       ['status', 'is_not', ['fin', 'apr','hld']],
	                       ['step', 'is', 'shoot'],
	                       ['retired', 'is', 0],
	                       ['projectname', 'is', u'solan2'],
	                       ['link_type', 'is', 'Shot']],
	                     'operator': 'all'}],
	                   'operator': 'all'}}
	# ff: [[tasks.status, is, ['apr', 'fin']],
	#      [tasks.step, is, 'shoot'],

	shots = api_find.find('Shot',
	                      linked=LINKED,
	                      goddamn_linked_task_cocksucker=True,
	                      joinedload=['tasks'])#'takes',
	changes = [] # shots['codes'] =
	shots['query'].print_query()
	#def has_shoot_task(s):
	#	return any((t.step=='shoot' for t in s.tasks])
	fuckers = sorted( [s for s in shots['records']
	                   if not any([t.step=='shoot' for t in s.tasks]) ])
	overdue = sorted( [s for s in shots['records']
	                   if s.sched_date and s.sched_date < TODAY
	                   and s.sched_unit is not None
	                   and any([t.step=='shoot' for t in s.tasks]) ])
	return overdue

def move_shots(parent):
	overdue = get_overdue_shots()
	moveShotsWidget = MoveShotsWidget(parent, overdue)
	moveShotsWidget.show()
	moveShotsWidget