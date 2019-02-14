from qshot.qt import QtGui, Qt, QtCore

def purge(widget, entities):
	reply = QtGui.QMessageBox.critical(widget, 'Death Murder Kill',
	                                   ('Are you absolutely sure about this?\n'
	                                    'The files will be REMOVED from the server!'),
	                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
	                                   QtGui.QMessageBox.No)
	if reply==QtGui.QMessageBox.Yes:
		ids = [x['id'] for x in entities]
		purgepy = qshot.ROOT + '/entities/version/purge.py'
		bat = Path('R:/purgatory/history/purge_versions.bat')
		bat.write(purgepy + ' ' + ' '.join(map(str, ids)))
		bat.startfile()

def loadSiblings(widget, entities):
	shot_ids =  [x['shot_id'] for x in entities]
	sidebar = widget.parent_page().daddy.sidebar
	sidebar.customSearch.checkBox.setVisible(True)
	sidebar.customSearch.setVisible(False)
	sidebar.customSearch.lineEdit.setText('shot_id:%s' % ','.join(map(str,shot_ids)))
	sidebar.customSearch.checkBox.setChecked(True)
	sidebar.accordion_widget.setEnabled(False)
	sidebar._emit_filters_changed()
