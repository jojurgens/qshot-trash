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


import qshot.config_tasks as config_tasks
def scratch_getSidebarFilters(self, filters):
	if not filters:
		return filters
	guiValues = {}

	#filters['conditions'] = {'operator':'all', 'conditions': []}
	clauses = filters['conditions']['conditions']
	filters['project'] = self.config_page['project']
	#if not any([x[0]=='project_id' for x in clauses]):
	clauses.append(['project_id','is', self.config_page['project']['id']])

	guiValues['step'] = [x.text().lower()
                        for x in self.boxes['step'].listWidget.selectedItems()]
	# needs to be lowercased; shown capitalized in gui
	if guiValues['step'] :
		clauses.append(['step','is', guiValues['step'] ])

	# todo 3.0: Should get filters automatically when adding new boxes, not have
	# to add it manually here. At least for standard boxes, or just make sure
	# that all boxes have the same way of gettting filters
	if 'tags' in self.boxes:
		tags = self.boxes['tags'].listWidget.selectedItems()
		tags = [x.text() for x in tags]
		guiValues['tags'] = tags
		if tags:
			clauses.append(['tagstr', 'is', tags])

	if 'layer' in self.boxes:
		guiValues['layer'] = [x.text() \
	                        for x in self.boxes['layer'].listWidget.selectedItems()]
		if guiValues['layer']:
			clauses.append(['layer','is', guiValues['layer']])

	if 'status' in self.boxes:
		statuses = [config_tasks.STATUSES.get(x.text()).code \
	                for x in self.boxes['status'].listWidget.selectedItems()]
		#23796 OMT OMIT
		for i, st in enumerate(statuses):
			if st == 'Omit':
				statuses[i] = 'omt'
		if statuses:
			guiValues['status'] = statuses
			clauses.append(['status','is', statuses])
		elif not statuses and hasattr(self.boxes['status'], 'hidePurgedCheckbox')\
	       and self.boxes['status'].hidePurgedCheckbox.isChecked():
			guiValues['status'] = 'NOT PURGED'
			clauses.append(['status','is_not', ['purge','purged']])

	# dates
	dates = self.boxes['dates'].get_filters()
	if dates:
		clauses.append(dates)

	# filetypes
	guiValues['filetypes'] = self.boxes['filetypes'].get_filters()
	if guiValues['filetypes']:
		clauses.append(guiValues['filetypes'])

	if 'errors' in self.boxes:
		guiValues['errors'] = self.boxes['errors'].get_filters()
		if guiValues['errors'] :
			clauses.append(guiValues['errors'])

	if not filters['conditions']['conditions']:
		filters.pop('conditions')
	return filters