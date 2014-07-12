import sys
sys.path.insert(0, 'C:/qvisten_pipeline/qshot-dev')
from qshot.qt import QtGui
from qshot.qgrid.controller import Controller

if __name__=='__main__':
	if 'maya' not in sys.executable:
		app = QtGui.QApplication([])
	grid = Controller(None,
		              lazy = False,
		              name = 'asdfasf',
		              app_id = ['asdfasd', 'asdfasdf'],
		              columnConfig = [{'code': 'Frame', 'datatype':'int', 'width': 20},
	                                  {'code': ' ', 'datatype':'int', 'width': 20},
	                                  {'code': 'Sound', 'editable': True},
	                                  {'code': 'English', 'editable': True},
	                                  {'code': 'Norwegian', 'editable': True}],
		              data = [{'Frame': '1', 'Sound': 'a'},
		                      {'Frame': '2', 'Sound': 'b'},
		                      {'Frame': '3', 'Sound': 'c'},
		                      {'Frame': '4', 'Sound': 'd'},
		                      {'Frame': '5', 'Sound': 'e'}])
	import qshot.qgrid._ModelTest as m
	m.ModelTest(grid.model())
	grid.gridView.setSelectionMode(QtGui.QAbstractItemView.SingleSelection)
	grid.gridView.setEditTriggers(QtGui.QAbstractItemView.AllEditTriggers)
	grid.gridView.show()

	if 'maya' not in sys.executable:
		app.exec_()

	SHABBA = {}
	def shit(x):
		SHABBA[p.currentTime(q=1)] = x
		for k in sorted(SHABBA.keys()):
			print k, SHABBA[k]
