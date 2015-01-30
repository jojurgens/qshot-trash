from qshot.qt import QtCore,QtGui,Qt
import qshot.api.find as api_find
import qshot.apps.sm_schedule.schedule_weeks as chedule_weeks

class MoveShotsWidget(QtGui.QDialog):
	def __init__(self, parent=None, shots=None):
		super(MoveShotsWidget, self).__init__(parent)
		#----------------------------------------------------------------------
		#----------------------------------------------------------------------

		message = 'Do you want to move the following\n shot%s to today?\n' % ['','s'][len(shots)>1]

		layout = QtGui.QVBoxLayout(self)
		layout.addWidget(QtGui.QLabel("Select shots to move to today"))

		self.listWidget = self._addListWidget(shots)
		layout.addWidget(self.listWidget)

		button = QtGui.QPushButton('Do It!')
		button.clicked.connect(self.goBaby)
		layout.addWidget(button)
		self.resize(300, 400)

	def goBaby(self):
		shots = [s.SHOT for s in self.listWidget.selectedItems()]
		shots
##		for shot in shots:
##			shot.sched_date = today
##		overdue[0].commit()
##		self.parent().setWeek('Week %i' % CURRENT_WEEK)


	def _addListWidget(self, shots):
		class ListWidget(QtGui.QTreeWidget):
			''' A specialized QListWidget that displays the
			    list of all image files in a given directory. '''

			def __init__(self, parent, shots):
				super(ListWidget, self).__init__(parent)
				self.setColumnCount(4)
				self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)
				self.setIndentation(10)
				self.setAlternatingRowColors(True)

				for i, (label, width) in enumerate([('Week',30), ('Date',80),
				                                    ('Unit',30), ('Shot',80),
				                                    ('Status',30)]):
					self.headerItem().setText(i, label)
					self.header().resizeSection(i, width)

				shots = sorted(shots, key=lambda x: (x.sched_date,x.code))
				for i, s in enumerate(shots):
					task = [t for t in s.tasks if t.step=='shoot']
					d = s.sched_date
					week = chedule_weeks.DAYS\
					    .get(d.strftime('%Y-%m-%d'), {})\
					    .get('week_schedule', '')

					item = QtGui.QTreeWidgetItem(self)
					item.setText(0, str(week))
					item.setText(1, d.strftime('%a, %b %d'))
					item.setText(2, '%02d' % s.sched_unit)
					item.setText(3, s.code)
					if task:
						item.setText(4, task[0].status)
					item.SHOT = s
		return ListWidget(self, shots)


def move_shots(parent):
	import datetime as dt
	today = dt.datetime.combine(dt.date.today(), dt.datetime.min.time())
	#qshot.LoggedInUser.set_user('qshot-sm_set_animator-'+qshot.__version__)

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
	                   if s.sched_date and s.sched_date < today
	                   and s.sched_unit is not None
	                   and any([t.step=='shoot' for t in s.tasks]) ])

	wtf = [(s, s.tasks) for s in shots['records'] if s.code in [u'q004.0_s052.0',
	                                                 u'q077.0_s001.1',
	                                                 u'q128.0_s001.0',
	                                                 u'q127.0_s008.5',
	                                                 u'q092.0_s001.0',
	                                                 u'q079.0_s001.1',
	                                                 u'q069.0_s002.0']]

##	                                      [u'q004.0_s021.0',
##	                                       u'q004.0_s028.0',
##
##	                                       u'q013.0_s002.0',
##	                                       u'q017.0_s003.0',
##	                                       u'q033.0_s001.0',
##	                                       u'q036.0_s039.0',
##	                                       u'q040.0_s007.0',
##	                                       u'q040.0_s008.0',
##	                                       u'q042.0_s005.0',
##	                                       u'q049.0_s001.0',
##	                                       u'q069.0_s001.0',
##	                                       u'q069.0_s002.0',
##	                                       u'q069.0_s003.0',
##
##
##	                                       u'q106.0_s003.0',
##	                                       u'q126.0_s012.0',
##	                                       u'q126.0_s020.0',
##	                                       u'q126.0_s034.5',
##	                                       u'q127.0_s005.0',
##
##	                                       u'q127.0_s028.0',
##	                                       u'q128.0_s001.0']

	moveShotsWidget = MoveShotsWidget(parent, overdue)
	moveShotsWidget.show()
	moveShotsWidget