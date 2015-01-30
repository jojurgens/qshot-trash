from qshot.qt import QtCore,QtGui,Qt
import qshot.api.find as api_find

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

				for i, (label, width) in enumerate([('Unit',30), ('Date',80),
				                                    ('Shot',80), ('Status',30)]):
					self.headerItem().setText(i, label)
					self.header().resizeSection(i, width)

				shots = sorted(shots, key=lambda x: (x.sched_date,x.code))
				for i, s in enumerate(shots):
					task = [t for t in s.tasks if t.step=='shoot']
					item = QtGui.QTreeWidgetItem(self)
					item.setText(0, '%02d' % s.sched_unit)
					item.setText(1, s.sched_date.strftime('%a, %b %d'))
					item.setText(2, s.code)
					if task:
						item.setText(3, task[0].status)
					item.SHOT = s
		return ListWidget(self, shots)


def move_shots(parent):
	import datetime as dt
	today = dt.datetime.combine(dt.date.today(), dt.datetime.min.time())
	#qshot.LoggedInUser.set_user('qshot-sm_set_animator-'+qshot.__version__)

	LINKED = {'Task': {'conditions': [{'conditions': [
	    ['status', 'is', ['apr', 'ip', 'rdy']],
	    ['step', 'is', 'shoot'],
	    ['projectname', 'is', u'solan2'],
	    ['link_type', 'is', 'Shot']],
	                                   'operator': 'and'}],
	                   'operator': 'all'}}
	# ff: [[tasks.status, is, ['apr', 'fin']],
	#      [tasks.step, is, 'shoot'],

	shots = api_find.find('Shot', linked=LINKED, joinedload=['takes','tasks'])
	shots

	changes = [] # shots['codes'] =
	overdue = sorted( [s for s in shots['records'] if s.sched_date and s.sched_date < today])
	overdue_names = []
	for s in overdue:
		overdue_names.append(s)

	moveShotsWidget = MoveShotsWidget(parent, overdue)
	moveShotsWidget.show()