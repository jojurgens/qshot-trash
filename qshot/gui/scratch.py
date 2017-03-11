from qshot.qt import QtCore,QtGui,Qt


def taskWindow_loadTasks(page, entity_type, projectname, steps_statuses):
	sb = page.sidebar
	sb.clear_filters(blockSignals=True)

	statuses = []
	for statuslist in steps_statuses.values():
		statuses.extend(statuslist)
	statuses = list(set(statuses))

	conditions = [['projectname', 'is', [projectname]],
	              ['step', 'is', steps_statuses.keys()],
	              ['status', 'is', statuses],
	              ['link_type','is',entity_type]]
	page.load({'conditions': {'conditions': conditions,
	                          'operator': 'and'},
		       'operator': 'and'})