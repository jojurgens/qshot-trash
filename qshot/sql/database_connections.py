from __future__ import division

from qshot.qt import QtGui, QtCore, Qt
from qshot import api
import qshot.core
from qshot.qt import QtGui, Qt, QtCore
import qshot.icons2 as qicons
from qshot.qgrid2.controller import Controller
from qshot.qgrid2.grouping import GroupingControl, GroupingDialog


def connectionDialog(parent=None):
	processlist = api.execute_query('SHOW PROCESSLIST')
	hostdict = {x['Host'].split(':')[0]: [] for x in processlist}
	for row in processlist:
		hostdict[row['Host'].split(':')[0]].append(row)

	data = []
	for host, hostrows in hostdict.items():
		entry = hostrows[0]
		entry['Ports'] = ', '.join([x['Host'].split(':')[-1] for x in hostrows])
		entry['State'] = ', '.join(sorted(set([x['State'].split(':')[-1] for x in hostrows])))
		entry['Command'] = ', '.join(sorted(set([x['Command'].split(':')[-1] for x in hostrows])))
		times = sorted([h['Time'] / 60 for h in hostrows])
		times.reverse()
		entry['Time'] = ', '.join(['%i' % t for t in times]) + ' minutes'
		entry['Count'] = len(hostrows)
		entry['Host'] = ' ' + host.replace('.qvisten.no', '')
		entry['id'] = entry.pop('Id')
		entry['code'] = '%03d' % len(hostrows)
		data.append(entry)

	app = qshot.core.Application(id_2018=[qshot.__id2__,'Demo/QGriD-GroupingxZ'])
	grid = Controller(None,
					  APPX = app,
					  lazy = False,
					  objectName2018 = 'QGridDemo-Grouping',
					  clearSettings = True,
					  defaultGrouping = [],
					  columnConfig = [{'code': 'Id', 'datatype': 'int', 'hidden': True},
									  {'code': 'Count', 'datatype': 'int'},
									  {'code': 'Host', 'datatype': 'str', 'width': 100},
									  {'code': 'Time', 'nicename': 'Connection Time', 'datatype': 'str'},
									  {'code': 'Info', 'datatype': 'str', 'hidden': True},
									  {'code': 'State', 'datatype': 'str', 'hidden': True},
									  {'code': 'Progress', 'datatype': 'float', 'hidden': True},
									  {'code': 'Command', 'datatype': 'str', 'hidden': True},
									  {'code': 'User', 'datatype': 'str', 'hidden': True},
									  ])
	dialog = QtGui.QDialog()
	dialog.setWindowIcon(qicons.actions.database_add.QIcon)

	mainLayout = QtGui.QVBoxLayout(dialog)
	mainLayout.addWidget(QtGui.QLabel('Total connection count: %i' % len(processlist)))
	dialog.setLayout(mainLayout)

	lay = QtGui.QHBoxLayout()
	mainLayout.addLayout(lay)

	import qshot.actions.run_script as acrun
	fuckMeButton = QtGui.QPushButton('PANIC BUTTON')
	fuckMeButton.setIcon(qicons.icons.very_happy.QIcon)
	fuckMeButton.clicked.connect(lambda *x: acrun.kill_database_connections())
	mainLayout.addWidget(fuckMeButton)

	lay.addWidget(grid.gridView)

	dialog.resize(1000,900)
	app.window = dialog
	app.gui.apply_dark_scheme()
	grid._loadGrid(data)
	dialog.exec_()


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	connectionDialog()
	qapp.exec_()

