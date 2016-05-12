from qshot.qt import QtGui, QtCore, Qt
q = QtGui
import qshot.qt.qtwidgets as qtw
import qshot.icons2 as qicons
import qshot.entities.asset.page.asset_page as asset_page
import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)+'-hakkebakke'

class Page(asset_page.Page):
	__log = _loggers.register_logger(_LOGNAME+'.Page')

	def _buildSidePanel(self):
		super(Page, self)._buildSidePanel()
		butt = TaskPanel(self.widget, self)
		self.sidePanel.tabWidget.addTab(butt,
		                                qicons.gui.form.getQIcon(),
		                                'Task Form')
		return self.sidePanel


class TaskRow(q.QFrame):
	def __init__(self, parent, approver):
		super(TaskRow, self).__init__(parent)
		lay = q.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		lay.setContentsMargins(0,0,0,0)

		lab = q.QLabel(self)
		lab.setText(approver)
		lab.setAlignment(Qt.AlignRight)
		lab.setMinimumWidth(50)
		lay.addWidget(lab)

		lay.addWidget(q.QComboBox(self))

		lin = q.QLineEdit(self)
		lin.setSizePolicy
		sizePolicy = lin.sizePolicy()
		sizePolicy.setHorizontalPolicy(q.QSizePolicy.Expanding)
		lin.setSizePolicy(sizePolicy)
		lay.addWidget(lin)

		lay.addWidget(qtw.DateEdit(self, calendarPopup=True, clearable=True))



STEPS = ({'code': 'design',                   'name': 'Design'},
         {'code': 'design:concept',           'name': 'Design: Concept',                            'shortname': 'Concept',           'substep': True, 'parent_step': 'design'},
         {'code': 'design:side_view',         'name': 'Design: Side View',                          'shortname': 'Side',         'substep': True, 'parent_step': 'design'},
         {'code': 'design:front_view',        'name': 'Design: Front View',                         'shortname': 'Front',        'substep': True, 'parent_step': 'design'},
         {'code': 'design:rough_head)mech',   'name': 'Design: Rough Head Mech Drawing',            'shortname': 'Rgh Head',        'substep': True, 'parent_step': 'design'},

         {'code': 'sculpt',                   'name': 'Sculpt'},
         {'code': 'sculpt:1st_volume',        'name': 'Sculpt: 1st Volume Sculpt',                  'shortname': '1 VolSclp',      'substep': True, 'parent_step': 'sculpt'},
         {'code': 'sculpt:turn_paint_vol',    'name': 'Sculpt: Turnarond paintover Volume',         'shortname': 'Turn Vol', 'substep': True, 'parent_step': 'sculpt'},
         {'code': 'sculpt:2nd_volume',        'name': 'Sculpt: 2nd Volume Sculpt',                  'shortname': '2 Vol Sculpt',      'substep': True, 'parent_step': 'sculpt'},
         {'code': 'sculpt:turn_paint_fur',    'name': 'Sculpt: Turnaround paintover fur and teeth', 'shortname': 'Fur Teeth',         'substep': True, 'parent_step': 'sculpt'},

         {'code': 'puppet',                   'name': 'Puppet'},
         {'code': 'puppet:mould',             'name': 'Puppet: Moulding, Casting',                   'shortname': 'Mould',            'substep': True, 'parent_step': 'puppet'},
         {'code': 'puppet:costume_design',    'name': 'Puppet: Costume proposition',                 'shortname': 'Costume',          'substep': True, 'parent_step': 'puppet'},
         {'code': 'puppet:armature_design',   'name': 'Puppet: Armature Design',                     'shortname': 'Armature',         'substep': True, 'parent_step': 'puppet'},
         {'code': 'puppet:color_design_headd','name': 'Puppet: Color reference for head and hands',  'shortname': 'Color head',       'substep': True, 'parent_step': 'puppet'},
         {'code': 'puppet:paint_head_hand',   'name': 'Puppet: Paint head and hands',                'shortname': 'Paint head',       'substep': True, 'parent_step': 'puppet'},
         )


class TaskPanel(QtGui.QScrollArea):
	def __init__(self, parent, daddy):
		super(TaskPanel, self).__init__(parent)
		widget = QtGui.QWidget()
		#self.setMinimumSize(100,100)

		self.setWidgetResizable(True) # important, or widgets inside QScrollArea won't expand
		self.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
		self.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)

		self.mainLayout = QtGui.QVBoxLayout(widget)
		for step in STEPS:
			name = step['name'].split(':')[-1]
			box = q.QGroupBox()
			box.setTitle(step['name'])
			box.setFlat(True)
			lay = q.QVBoxLayout(box)

			lay.addWidget(TaskRow(widget, 'Rasmus'))
			lay.addWidget(TaskRow(widget, 'Liliana'))
			lay.addWidget(TaskRow(widget, 'An Sup'))
			lay.addWidget(TaskRow(widget, 'Pedri'))

			self.mainLayout.addWidget(box)
		self.setWidget(widget)

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	window = q.QMainWindow()
	widget = TaskPanel(window, None)
	window.setCentralWidget(widget)
	window.show()
	qapp.exec_()