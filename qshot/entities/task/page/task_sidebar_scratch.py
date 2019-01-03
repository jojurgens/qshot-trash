from task_sidebar_box import *
if 1:
	def get_filters(self, project_id=None, caller='?'):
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
##		if extra_filters:
##			if conditions['operator'] == 'any':
##				conditions2 = extra_filters[:]
##				conditions2.append(conditions)
##				conditions = {'conditions': conditions2,
##				              'operator': 'all'}
##			else:
##				conditions['conditions'].extend(extra_filters)


		steps = self.gui.stepCombo.getCheckedData()
		if steps:
			step_clause = ['step', 'is', [x.code for x in steps]]
			conditions = {'conditions': [conditions,
			                             step_clause],
			              'operator': 'all'}
		else:
			conditions = {'conditions': [conditions,
			                             ['step', 'is_not', ['assetsim','vfx']]],
			              'operator': 'all'}
		conditions['conditions'].append(['project_id','is', project_id])
		return conditions

def _date_clause(field, operator, date, date_until=None):
	if operator=='is':
		clauses = [[field, 'larger_or_equal',  str(date)+' 00:00:00']]
		if not date_until:
			clauses.append([field, 'smaller_or_equal', str(date)+' 23:59:59'])
	elif operator=='larger_or_equal':
		clauses = [[field, 'larger_or_equal',  str(date)+' 00:00:00']]
	else:
		clauses = [[field, 'smaller_or_equal', str(date)+' 23:59:59']]
	return [{'conditions': clauses, 'operator': 'all'}]