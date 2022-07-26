from __future__ import print_function
from simpleGrid import QtCore, QtGui, Qt
import simpleGrid as sgr
from qshot.qsix import long
from qshot.qsix import range2

class Model(sgr.Model):

	def data(self, index, role):
		node = self._nodeFromIndex(index)
		value = node.__dict__[self._headers[index.column()]]
		if role == Qt.TextAlignmentRole:
			if isinstance(value, (int,float,long)):
				return Qt.AlignRight
			else:
				return Qt.AlignLeft

		if role == Qt.DisplayRole:
			return value
		else:
			return None

	def flags(self, index):
		if not index.isValid():
			return 0
		return  Qt.ItemIsEditable | Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.TextAlignmentRole

def qshot_versions():
	from qshot.api import execute_query
	tm = time.time()
	shotdata = execute_query("""
SELECT Shot.code AS Name, Sequence.code AS seqname, Sequence.title as seqtitle,
       Shot.cut_duration AS LENGTH, COUNT(Version.id) AS Versions
FROM Shot
LEFT OUTER JOIN `Version` ON Shot.id=Version.shot_id
LEFT OUTER JOIN `Sequence` ON Sequence.id=Shot.sequence_id
WHERE Shot.projectname='knutsen' AND Shot.retired=0
GROUP BY Shot.sequence_id, Shot.code
ORDER BY Shot.code""")
	print('SHOTS', round(time.time()-tm, 3))
	shots = {}
	for s in shotdata:
		key = '%s - %s' % (s['seqname'], s['seqtitle'])
		shots.setdefault(key, [])
		shots[key].append(s)
	headers = ['Name', 'Versions']

	rows = []
	for q in sorted(shots.keys()):
		rows.append(
		    {'value': q,
		     'children': shots[q]})
	view5 = sgr.setupView(None, headers, rows, 'fancy', model=Model, view=View)
	view5.resize(230,400)
	header = view5.header()
	header.resizeSection(0, 150)
	header.resizeSection(1, 50)
	header.hide()

	view5._spanAll()


class View(sgr.View):
	def _spanAll(self):
		'''Span all top level entries (grouping rows).'''
		row_count = self.model().rowCount(QtCore.QModelIndex())
		for row in range2(row_count):
			self.setFirstColumnSpanned(row, QtCore.QModelIndex(), True)


if __name__=='__main__':
	import time
	qapp = QtGui.QApplication([])
	view5 = qshot_versions()
	view5.show()


	qapp.exec_()