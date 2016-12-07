import time
import qshot
import qshot.icons2 as qicons
import qshot.sql.model as m
import qshot.config_tasks as config_tasks
import qshot.api.cache as api_cache

ROW_HEIGHT = 17
RAW_TASK_QUERY = True

"""
from qshot.entities.task.page import kUSERS, kPROJECTS, HIDE_STEPS, NOT_WORK_STATUSES
import qshot.api as api


# self = qshot/entities/task/page/task_sidebar.SideBar
def SideBar__getGuiValues(self, caller=''):
	pass


# self = qshot.entities.task.page.task_sidebar_box.BuildBoxQuery
def BuildBoxQuery_get_filters(self, taskSidebarGuiValues, caller):
	pass



if 1:
	def BuildBoxQuery_FIND(self, taskSidebarGuiValues):
		pass
"""

# 2016-12-task_sidebar
def box_setHeight(self):
	self._debug('')
	row_height = 22
	box_chrome = 25
	if self.what=='status2':
		box_chrome = 50
	rowCunt = len(self.records)
	grid_height = (rowCunt*row_height)
	#grid_height = self.grid.VIEW.viewport().sizeHint().height()
	self._minimumHeight = 35
	if grid_height < self._minimumHeight:
		grid_height = self._minimumHeight
	if grid_height > self._maximumHeight:
		grid_height = self._maximumHeight

	self.hide()
	extra_height = 20 if self._show_reload_button else 0
	if rowCunt == 2: extra_height += 12
	if rowCunt == 3: extra_height += 5
	if rowCunt == 4: extra_height += 10
	if rowCunt == 5: extra_height += 10
	if rowCunt == 6: extra_height += 10
	if rowCunt == 7: extra_height += 5

	self.setMinimumHeight(grid_height + box_chrome + extra_height)
	self.setMaximumHeight(grid_height + box_chrome + extra_height)
	self.show()
	self.setToolTip('TaskFilterBox (%i*%i)+%i = %i; grid_height=%s' \
	                % (row_height, len(self.records), box_chrome,
	                   grid_height+box_chrome, grid_height ))


if 1:
	def get_filters(self, caller='?'):
		if not self.gui.enable_filters.isChecked():
			return {}
		started = self.gui.w_started.isChecked()\
		    or self.gui.w_started_or_finished.isChecked()
		finished = self.gui.w_finished.isChecked() \
		    or self.gui.w_started_or_finished.isChecked()
		if not started and not finished:
			return {}

		date_from = self.gui.w_from_date.date().toPyDate()
		if self.gui.w_until.isChecked():
			date_until = self.gui.w_until_date.date().toPyDate()
		else:
			date_until = None
		before_after = self.gui.w_before_after.currentText()

		conditions = []
		#conditions_enddate = []
		clause_operators = {'On/Before': 'smaller_or_equal',
		                    'On': 'is',
		                    'On/After': 'larger_or_equal'}

		# only use is (=) operator when date_from and date_until have same value
		if date_from==date_until:
			before_after = 'On'

		if started and finished:
			clauses = _date_clause('oldest', clause_operators[before_after], date_from, date_until)
			clauses.extend(_date_clause('newest', clause_operators[before_after], date_from, date_until))
		else:
##			field = 'oldest' if started else 'newest'
			#if before_after=='On':
			clauses = _date_clause('oldest' if started else 'newest',
			                      clause_operators[before_after], date_from, date_until)
			#else:
			#	clauses = _date_clause('oldest', clause_operators[before_after], date_from)
##		elif finished:
##			if before_after=='On':
##				clauses = _date_clause('newest', 'larger_or_equal', date_from)
##			else:
##				clauses = _date_clause('newest', clause_operators[before_after], date_from)

		conditions = {'conditions': clauses,
		              'operator': 'any'}

		if date_until:
			if date_until == date_from:
				# If from and until dates are the same, shouldnt we just be getting
				# jobs from that day? Not sure, so just ignore it
				pass
			else:
				if started and finished:
					clauses2= _date_clause('oldest', 'smaller_or_equal', date_until)
					clauses2.extend(_date_clause('newest', 'smaller_or_equal', date_until))
				else:
##					field = 'oldest' if started else 'newest'
					clauses2 = _date_clause('oldest' if started else 'newest',
					                      'smaller_or_equal', date_until)
##					clauses2 = [['oldest', 'smaller_or_equal', date_until],
##						        ['newest',  'smaller_or_equal', date_until]]
##				elif started:
##					clauses2 = [['oldest', 'smaller_or_equal', date_until]]
##				elif finished:
##					clauses2 = [['newest', 'smaller_or_equal', date_until]]

				conditions = {'conditions': [conditions,
					                         {'conditions': clauses2,
					                          'operator': 'any'}],
					           'operator': 'all'}

		return conditions

def _date_clause(field, operator, date, date_until=None):
	if operator=='is':
		clauses = [[field, 'larger_or_equal',  str(date)+' 00:00:00']]
		if not date_until:
			clauses.append([field, 'smaller_or_equal', str(date)+' 23:59:99'])
	elif operator=='larger_or_equal':
		clauses = [[field, 'larger_or_equal',  str(date)+' 00:00:00']]
	else:
		clauses = [[field, 'smaller_or_equal', str(date)+' 23:59:99']]
	return [{'conditions': clauses, 'operator': 'all'}]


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
