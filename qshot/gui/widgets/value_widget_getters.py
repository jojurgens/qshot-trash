import datetime as dt
from qshot.qsix import range2
import qshot.config.projects as projconfig


def years():
	# similar but not:
	#   qshot.config.projects.years()
	#   qshot.gui.widgets.value_widget_getters.years()
	this_year = dt.datetime.now().year
	years = range2(this_year - 5, this_year + 1)
	years.reverse()
	years.append(1938)
	return {
		'values': list(map(str, years)),
		'default': 1
	}

##def _format_data(data):
##	data2 = []
##def project_types():
##	return _format_data(projconfig.project_types(as_dict=True))

def project_statuses():
	return projconfig.statuses(as_dict=True)

def project_techniques():
	return projconfig.techniques(as_dict=True)
