from qshot.qt import QtGui, Qt, QtCore

def purge(widget, entities):
	reply = QtGui.QMessageBox.critical(widget, 'Death Murder Kill',
	                                   ('Are you absolutely sure about this?\n'
	                                    'The files will be REMOVED from the server!'),
	                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
	                                   QtGui.QMessageBox.No)
	if reply==QtGui.QMessageBox.Yes:
		ids = [x['id'] for x in entities]
		purgepy = qshot.rootdir + '/entities/version/purge.py'
		bat = Path('R:/purgatory/history/purge_versions.bat')
		bat.write(purgepy + ' ' + ' '.join(map(str, ids)))
		bat.startfile()
		#import os
			#os.system(purgepy + ' ' + ' '.join(map(str, ids)))
##			versions = [s.sourcedata for s in self.selected]
##			commands = []
##			bat = Path('R:/purgatory/history/purge_versions.bat')
##			bat = bat.append_date(now=True)
##
##			for v in versions:
##				source = (v['path_root']+'/'+v['path_base']).replace('\\','/')
##				dest = source.replace('N:/', 'R:/purgatory/N/').replace('n:/', 'R:/purgatory/N/')
##				sourcedir = Path(source).parent
##				destdir = Path(dest).parent
##				print source
##				print dest
##
####				log = Path('R:/purgatory/history/{code}--{id}--.txt'.format(**v))
####				log = log.append_date().replace('--_','--').write('')
####				log
##				commands.append('robocopy /MOVE "{sourcedir}" "{destdir}" /E'\
##				                .format(**locals()))
####				                '/E /LOG:"{log}"').format(**locals()))
##			print '\n'.join(commands)
##			bat.write('\n'.join(commands))
##			import os
##			os.system.startfile()

def loadSiblings(widget, entities):
	shot_ids =  [x['shot_id'] for x in entities]
	sidebar = widget.parent_page().daddy.sidebar
	sidebar.customSearch.checkBox.setVisible(True)
	sidebar.customSearch.setVisible(False)
	sidebar.customSearch.lineEdit.setText('shot_id:%s' % ','.join(map(str,shot_ids)))
	sidebar.customSearch.checkBox.setChecked(True)
	sidebar.accordion_widget.setEnabled(False)
	sidebar._emit_filters_changed()