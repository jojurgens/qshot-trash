import datetime as dt
from qshot.qsix import range2
import qshot.config.projects as projconfig


def years():
	# similar but not:
	#   qshot.config.projects.years()
	#   qshot.gui.widgets.value_widget_getters.years()
	this_year = dt.datetime.now().year
	years = range2(this_year - 10, this_year + 1)
	years.reverse()
	return {
		'values': list(map(str, years)),
		'default': 1
	}

def project_statuses():
	return projconfig.statuses(as_dict=True)

def project_techniques():
	return projconfig.techniques(as_dict=True)

def project_fps():
	return [24, 25, 30, 60]
