import time
import qshot
import qshot.icons2 as qicons
import qshot.sql.model as m
import qshot.config_tasks as config_tasks
import qshot.api.cache as api_cache


ROW_HEIGHT = 17
RAW_TASK_QUERY = True

"""
def add_BREAKDOWN_days_fucketi(self):
	# solan breakdown hack 986598
	from qshot.qt import QtGui
	import qshot.qt.qthelpers as qth

	self.parent_menu.addSeparator()
	active_users_subMenu = QtGui.QMenu(self.parent_menu)
	active_users_subMenu.setTitle('Breakdown Day')
	self.parent_menu.addMenu(active_users_subMenu)


	def save_day(i):
		import qshot.sql.save as save
		ids = []
##		for row in self.selected:
##			task = [t for t in row['sourcedata']['tasks'] if t['step'] == 'breakdown']
##			if task:
##		ids = [row['sourcedata']['id'] for row in self.selected]
##		re load(save)
##		#save.set_multi_value('Task', ids, key, value)

	#  lambda x, y=i: save_day(y),

	for i in range(1,40):
		qth.makeAction(active_users_subMenu,
	                   'Day %i' % i,
	                   lambda x, d=i: self.emit_signal('artist', 'Day %i'%d))

#	self.parent_menu.addSeparator()

##	qth.makeAction(self.parent_menu, 'Clear User',
##               lambda x: self.emit_signal('artist', None))
"""

import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
DEBUG = loggers.register_logger(_LOGNAME).debug

##def on_searchfield_textChanged(sidebar, lineedit, text, set_clear_filters_button=True):
##	DEBUG('')
##	tx, bg, br = '33', '155', '25'
##	tx, bg, br = '240', '55', '150'
##	if text:
##		if set_clear_filters_button:
##			set_clear_filters(sidebar, force_on=True)
##	else:
##		if set_clear_filters_button:
##			set_clear_filters(sidebar)
