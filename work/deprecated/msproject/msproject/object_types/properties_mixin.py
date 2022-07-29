

STEPS = {'01 MODEL':    'model',
         '02 TEXTURE':  'texture',
         '03 LOOK':     'look',
         '04 RIG':      'rig',
         '05 SHAPES':   'shapes',
         '06 SETDRESS': 'setdress',
         '07 FUR':      'fur'}


STATUS_BY_NAME = {
    'omt':	'0%',
    'wtg':	'0%',
    'hld':	'0%',
    'rdy':	'0%',
    'rej':	'80%',
    'ip':	'50%',
    'rev':	'90%',
    'apr':	'95%',
    'tfix':	'96%',
    'tchk':	'99%',
    'fin':	'100%'}

STATUS_BY_PERCENTAGE = {
    '0%': 'wtg/omt/hld',
    '80%': 'rej',
    '50%': 'ip',
    '90%': 'rev',
    '95%': 'apr',
    '100%': 'fin'}



"""
##class QshotToMs(TaskList):
##	def omnishit(self):
##		self.changes = []
##		headers = self.omni_headers[:]
##		headers.append('qshot_id')
##		headers.append('qshot_status')
##		self.write_omni_rows = []
##
####		for omni_row in self.omni_rows[1:]:
####			qs_task = omni_row['_record']
####			#prinxt qs_task, qs_task.status
####			rewrite = omni_row.copy()
####			if qs_task:
####				rewrite['qshot_id'] = qs_task.id
####				status = qs_task.status
####				if status not in ('',None,-1,'-1'):
####					rewrite['%Done'] = STATUS_BY_NAME[status]
####					rewrite['qshot_status'] = status
####				else:
####					rewrite['%Done'] = ''
####					rewrite['qshot_status'] = ''
####			self.write_omni_rows.append(rewrite)
##
##		for omni_row in self.omni_rows[1:]:
##			omni_row = omni_row.copy()
##			qs_task = omni_row['_record']
##
##			if not qs_task:
##				#prinxt 'NO MATCHING TASK', omni_row['Title']
##				self.write_omni_rows.append(omni_row)
##				continue
##
##			# STATUS
##			omni_status = omni_row['%Done']
##			qshot_status = qs_task.status
##			change_status = {'qs_task': qs_task,
##			                 'omni_row':  omni_row,
##			                 'direction': 'qshot>omni',
##			                 'ms_task_name': omni_row['Title'],
##			                 'ms_key':  '%Done',
##			                 'qs_key': 'status',
##			                 'old_value': omni_status,
##			                 'new_value': '',
##			                 'comment': '',
##			                 'changed': False}
##
##			if qshot_status in ('',None,-1,'-1'):
##				if omni_status != '0%':
##					change_status['changed'] = True
##					change_status['new_value'] = '0%'
##					change_status['comment'] = 'Remove status'
##
##			else:
##				qshot_status = STATUS_BY_NAME[qshot_status]
##				if qshot_status != omni_status:
##					change_status.update({
##				        'changed': True,
##				        'new_value': qshot_status})
##					if omni_status:
##						change_status['comment'] = 'Change status'
##					else:
##						change_status['comment'] = 'Add status'
##
##			self.changes.append(change_status)
##
##
##			# --------------------------------------------------------------
##			# USER
##			omni_user = omni_row['Assigned']
##			qshot_user = qs_task.users
##			if qshot_user:
##				qshot_user = qshot_user[0].name
##
##			change_user = {'qs_task': qs_task,
##		                   'omni_row':  omni_row,
##		                   'direction': 'qshot>omni',
##		                   'ms_task_name': omni_row['Title'],
##
##		                   'ms_key':  'Assigned',
##		                   'qs_key': 'users',
##		                   'old_value': omni_user,
##		                   'new_value': '',
##		                   'comment': None,
##		                   'changed': False}
##
##			if not qshot_user:
##				if omni_user:
##					change_user['changed'] = True
##					change_user['new_value'] = None
##					change_user['comment'] = 'Remove user'
##
##			else:
##				if qshot_user != omni_user:
##					change_user.update({
##				        'changed': True,
##				        'new_value': qshot_user})
##					if omni_user:
##						change_user['comment'] = 'Change user'
##					else:
##						change_user['comment'] = 'Add user'
##
##			self.changes.append(change_user)
##
##			# update the data that will be written to new omniplan csv
##			write_omni_row = omni_row.copy()
##			if change_user['changed']:
##				write_omni_row['Assigned'] = change_user['new_value']
##			if change_status['changed']:
##				write_omni_row['%Done'] = change_status['new_value']
##
##			self.write_omni_rows.append(write_omni_row)
##
##
##	def save(self):
##		from qshot.sql.util.write_csv import write_csv
##		p = self.csv_path.splitext()
##		self.csv_write_path = Path(p[0] + '_merge_from_qshot.csv').append_date(now=True)
##		cleaned = []
##		for row in self.write_omni_rows:
##			entry = odict()
##			for k,v in row.items():
##				if not k.startswith('_'):
##					entry[k] = v
##			cleaned.append(entry)
##		new_csv = write_csv(cleaned[0].keys(),
##		                    cleaned,
##		                    self.csv_write_path,
##		                    delimiter=',')
##		for row in new_csv:
##			print '\t'.join(row)
##
##		return 'Wrote %i tasks to %s' \
##		       % (len(self.write_omni_rows), self.csv_write_path)
##"""
####				# STATUS
####				omni_user = omni_row['Assigned']
####				qshot_user = qs_task.users
####
####				if not qshot_user:
####					change.update({
####					    'changed': False,
####					    'ms_key':  'Assigned',
####					    'qs_key': 'users',
####					    'old_value': omni_row['Assigned'],
####					    'new_value': ''})
####					if omni_user != '':
####						change['changed'] = True
####						change['comment'] = 'Change user')
####
####				else:
####					qshot_user = qshot_user[0]
####
####					qshot_status = STATUS_BY_NAME[qshot_status]
####					if qshot_user != omni_user:
####						change.update({
####						    'changed': True,
####						    'ms_key':  '%Done',
####						    'qs_key': 'status',
####						    'old_value': omni_row['%Done'],
####						    'new_value': qshot_status})
####						change['comment'] = 'Change status')
####					else:
####						change.update({
####						    'changed': False,
####						    'ms_key':  '%Done',
####						    'qs_key': 'status',
####						    'old_value': omni_row['%Done'],
####						    'new_value': omni_row['%Done']})
##
##
##
##
##			#else:
##			#	change['comment'] = ['No matching qShot task']
##
##
##			# change the row that will be written to new csv
##			#omni_row['%Done'] = change['new_value']
##
##			#self.write_omni_rows.append(omni_row)
##
##		#self.save_csv()
##"""





##for k in sorted(t._prop_map_get_.keys()):
##	if k.startswith('Enterprise'):
##		continue
##	print '''
##	@property
##	def %s(self):
##		return getattr(self._task, '%s')''' % (k,k)


class Task(object):
	def __init__(self, task):
		self._task = task
		self.Name = task.Name
		self.Work = task.Work
		self.Start = task.Start
		self.Finish = task.Finish
		self.ResourceNames = task.ResourceNames

	def keys(self):
		return list(self._task._prop_map_get_.keys())

	@property
	def ACWP(self):
		return getattr(self._task, 'ACWP')

	@property
	def Active(self):
		return getattr(self._task, 'Active')

	@property
	def ActualCost(self):
		return getattr(self._task, 'ActualCost')

	@property
	def ActualDuration(self):
		return getattr(self._task, 'ActualDuration')

	@property
	def ActualFinish(self):
		return getattr(self._task, 'ActualFinish')

	@property
	def ActualOvertimeCost(self):
		return getattr(self._task, 'ActualOvertimeCost')

	@property
	def ActualOvertimeWork(self):
		return getattr(self._task, 'ActualOvertimeWork')

	@property
	def ActualOvertimeWorkProtected(self):
		return getattr(self._task, 'ActualOvertimeWorkProtected')

	@property
	def ActualStart(self):
		return getattr(self._task, 'ActualStart')

	@property
	def ActualWork(self):
		return getattr(self._task, 'ActualWork')

	@property
	def ActualWorkProtected(self):
		return getattr(self._task, 'ActualWorkProtected')

	@property
	def Application(self):
		return getattr(self._task, 'Application')

	@property
	def Assignments(self):
		return getattr(self._task, 'Assignments')

	@property
	def BCWP(self):
		return getattr(self._task, 'BCWP')

	@property
	def BCWS(self):
		return getattr(self._task, 'BCWS')

	@property
	def Baseline10BudgetCost(self):
		return getattr(self._task, 'Baseline10BudgetCost')

	@property
	def Baseline10BudgetWork(self):
		return getattr(self._task, 'Baseline10BudgetWork')

	@property
	def Baseline10Cost(self):
		return getattr(self._task, 'Baseline10Cost')

	@property
	def Baseline10DeliverableFinish(self):
		return getattr(self._task, 'Baseline10DeliverableFinish')

	@property
	def Baseline10DeliverableStart(self):
		return getattr(self._task, 'Baseline10DeliverableStart')

	@property
	def Baseline10Duration(self):
		return getattr(self._task, 'Baseline10Duration')

	@property
	def Baseline10DurationEstimated(self):
		return getattr(self._task, 'Baseline10DurationEstimated')

	@property
	def Baseline10DurationText(self):
		return getattr(self._task, 'Baseline10DurationText')

	@property
	def Baseline10Finish(self):
		return getattr(self._task, 'Baseline10Finish')

	@property
	def Baseline10FinishText(self):
		return getattr(self._task, 'Baseline10FinishText')

	@property
	def Baseline10FixedCost(self):
		return getattr(self._task, 'Baseline10FixedCost')

	@property
	def Baseline10FixedCostAccrual(self):
		return getattr(self._task, 'Baseline10FixedCostAccrual')

	@property
	def Baseline10Start(self):
		return getattr(self._task, 'Baseline10Start')

	@property
	def Baseline10StartText(self):
		return getattr(self._task, 'Baseline10StartText')

	@property
	def Baseline10Work(self):
		return getattr(self._task, 'Baseline10Work')

	@property
	def Baseline1BudgetCost(self):
		return getattr(self._task, 'Baseline1BudgetCost')

	@property
	def Baseline1BudgetWork(self):
		return getattr(self._task, 'Baseline1BudgetWork')

	@property
	def Baseline1Cost(self):
		return getattr(self._task, 'Baseline1Cost')

	@property
	def Baseline1DeliverableFinish(self):
		return getattr(self._task, 'Baseline1DeliverableFinish')

	@property
	def Baseline1DeliverableStart(self):
		return getattr(self._task, 'Baseline1DeliverableStart')

	@property
	def Baseline1Duration(self):
		return getattr(self._task, 'Baseline1Duration')

	@property
	def Baseline1DurationEstimated(self):
		return getattr(self._task, 'Baseline1DurationEstimated')

	@property
	def Baseline1DurationText(self):
		return getattr(self._task, 'Baseline1DurationText')

	@property
	def Baseline1Finish(self):
		return getattr(self._task, 'Baseline1Finish')

	@property
	def Baseline1FinishText(self):
		return getattr(self._task, 'Baseline1FinishText')

	@property
	def Baseline1FixedCost(self):
		return getattr(self._task, 'Baseline1FixedCost')

	@property
	def Baseline1FixedCostAccrual(self):
		return getattr(self._task, 'Baseline1FixedCostAccrual')

	@property
	def Baseline1Start(self):
		return getattr(self._task, 'Baseline1Start')

	@property
	def Baseline1StartText(self):
		return getattr(self._task, 'Baseline1StartText')

	@property
	def Baseline1Work(self):
		return getattr(self._task, 'Baseline1Work')

	@property
	def Baseline2BudgetCost(self):
		return getattr(self._task, 'Baseline2BudgetCost')

	@property
	def Baseline2BudgetWork(self):
		return getattr(self._task, 'Baseline2BudgetWork')

	@property
	def Baseline2Cost(self):
		return getattr(self._task, 'Baseline2Cost')

	@property
	def Baseline2DeliverableFinish(self):
		return getattr(self._task, 'Baseline2DeliverableFinish')

	@property
	def Baseline2DeliverableStart(self):
		return getattr(self._task, 'Baseline2DeliverableStart')

	@property
	def Baseline2Duration(self):
		return getattr(self._task, 'Baseline2Duration')

	@property
	def Baseline2DurationEstimated(self):
		return getattr(self._task, 'Baseline2DurationEstimated')

	@property
	def Baseline2DurationText(self):
		return getattr(self._task, 'Baseline2DurationText')

	@property
	def Baseline2Finish(self):
		return getattr(self._task, 'Baseline2Finish')

	@property
	def Baseline2FinishText(self):
		return getattr(self._task, 'Baseline2FinishText')

	@property
	def Baseline2FixedCost(self):
		return getattr(self._task, 'Baseline2FixedCost')

	@property
	def Baseline2FixedCostAccrual(self):
		return getattr(self._task, 'Baseline2FixedCostAccrual')

	@property
	def Baseline2Start(self):
		return getattr(self._task, 'Baseline2Start')

	@property
	def Baseline2StartText(self):
		return getattr(self._task, 'Baseline2StartText')

	@property
	def Baseline2Work(self):
		return getattr(self._task, 'Baseline2Work')

	@property
	def Baseline3BudgetCost(self):
		return getattr(self._task, 'Baseline3BudgetCost')

	@property
	def Baseline3BudgetWork(self):
		return getattr(self._task, 'Baseline3BudgetWork')

	@property
	def Baseline3Cost(self):
		return getattr(self._task, 'Baseline3Cost')

	@property
	def Baseline3DeliverableFinish(self):
		return getattr(self._task, 'Baseline3DeliverableFinish')

	@property
	def Baseline3DeliverableStart(self):
		return getattr(self._task, 'Baseline3DeliverableStart')

	@property
	def Baseline3Duration(self):
		return getattr(self._task, 'Baseline3Duration')

	@property
	def Baseline3DurationEstimated(self):
		return getattr(self._task, 'Baseline3DurationEstimated')

	@property
	def Baseline3DurationText(self):
		return getattr(self._task, 'Baseline3DurationText')

	@property
	def Baseline3Finish(self):
		return getattr(self._task, 'Baseline3Finish')

	@property
	def Baseline3FinishText(self):
		return getattr(self._task, 'Baseline3FinishText')

	@property
	def Baseline3FixedCost(self):
		return getattr(self._task, 'Baseline3FixedCost')

	@property
	def Baseline3FixedCostAccrual(self):
		return getattr(self._task, 'Baseline3FixedCostAccrual')

	@property
	def Baseline3Start(self):
		return getattr(self._task, 'Baseline3Start')

	@property
	def Baseline3StartText(self):
		return getattr(self._task, 'Baseline3StartText')

	@property
	def Baseline3Work(self):
		return getattr(self._task, 'Baseline3Work')

	@property
	def Baseline4BudgetCost(self):
		return getattr(self._task, 'Baseline4BudgetCost')

	@property
	def Baseline4BudgetWork(self):
		return getattr(self._task, 'Baseline4BudgetWork')

	@property
	def Baseline4Cost(self):
		return getattr(self._task, 'Baseline4Cost')

	@property
	def Baseline4DeliverableFinish(self):
		return getattr(self._task, 'Baseline4DeliverableFinish')

	@property
	def Baseline4DeliverableStart(self):
		return getattr(self._task, 'Baseline4DeliverableStart')

	@property
	def Baseline4Duration(self):
		return getattr(self._task, 'Baseline4Duration')

	@property
	def Baseline4DurationEstimated(self):
		return getattr(self._task, 'Baseline4DurationEstimated')

	@property
	def Baseline4DurationText(self):
		return getattr(self._task, 'Baseline4DurationText')

	@property
	def Baseline4Finish(self):
		return getattr(self._task, 'Baseline4Finish')

	@property
	def Baseline4FinishText(self):
		return getattr(self._task, 'Baseline4FinishText')

	@property
	def Baseline4FixedCost(self):
		return getattr(self._task, 'Baseline4FixedCost')

	@property
	def Baseline4FixedCostAccrual(self):
		return getattr(self._task, 'Baseline4FixedCostAccrual')

	@property
	def Baseline4Start(self):
		return getattr(self._task, 'Baseline4Start')

	@property
	def Baseline4StartText(self):
		return getattr(self._task, 'Baseline4StartText')

	@property
	def Baseline4Work(self):
		return getattr(self._task, 'Baseline4Work')

	@property
	def Baseline5BudgetCost(self):
		return getattr(self._task, 'Baseline5BudgetCost')

	@property
	def Baseline5BudgetWork(self):
		return getattr(self._task, 'Baseline5BudgetWork')

	@property
	def Baseline5Cost(self):
		return getattr(self._task, 'Baseline5Cost')

	@property
	def Baseline5DeliverableFinish(self):
		return getattr(self._task, 'Baseline5DeliverableFinish')

	@property
	def Baseline5DeliverableStart(self):
		return getattr(self._task, 'Baseline5DeliverableStart')

	@property
	def Baseline5Duration(self):
		return getattr(self._task, 'Baseline5Duration')

	@property
	def Baseline5DurationEstimated(self):
		return getattr(self._task, 'Baseline5DurationEstimated')

	@property
	def Baseline5DurationText(self):
		return getattr(self._task, 'Baseline5DurationText')

	@property
	def Baseline5Finish(self):
		return getattr(self._task, 'Baseline5Finish')

	@property
	def Baseline5FinishText(self):
		return getattr(self._task, 'Baseline5FinishText')

	@property
	def Baseline5FixedCost(self):
		return getattr(self._task, 'Baseline5FixedCost')

	@property
	def Baseline5FixedCostAccrual(self):
		return getattr(self._task, 'Baseline5FixedCostAccrual')

	@property
	def Baseline5Start(self):
		return getattr(self._task, 'Baseline5Start')

	@property
	def Baseline5StartText(self):
		return getattr(self._task, 'Baseline5StartText')

	@property
	def Baseline5Work(self):
		return getattr(self._task, 'Baseline5Work')

	@property
	def Baseline6BudgetCost(self):
		return getattr(self._task, 'Baseline6BudgetCost')

	@property
	def Baseline6BudgetWork(self):
		return getattr(self._task, 'Baseline6BudgetWork')

	@property
	def Baseline6Cost(self):
		return getattr(self._task, 'Baseline6Cost')

	@property
	def Baseline6DeliverableFinish(self):
		return getattr(self._task, 'Baseline6DeliverableFinish')

	@property
	def Baseline6DeliverableStart(self):
		return getattr(self._task, 'Baseline6DeliverableStart')

	@property
	def Baseline6Duration(self):
		return getattr(self._task, 'Baseline6Duration')

	@property
	def Baseline6DurationEstimated(self):
		return getattr(self._task, 'Baseline6DurationEstimated')

	@property
	def Baseline6DurationText(self):
		return getattr(self._task, 'Baseline6DurationText')

	@property
	def Baseline6Finish(self):
		return getattr(self._task, 'Baseline6Finish')

	@property
	def Baseline6FinishText(self):
		return getattr(self._task, 'Baseline6FinishText')

	@property
	def Baseline6FixedCost(self):
		return getattr(self._task, 'Baseline6FixedCost')

	@property
	def Baseline6FixedCostAccrual(self):
		return getattr(self._task, 'Baseline6FixedCostAccrual')

	@property
	def Baseline6Start(self):
		return getattr(self._task, 'Baseline6Start')

	@property
	def Baseline6StartText(self):
		return getattr(self._task, 'Baseline6StartText')

	@property
	def Baseline6Work(self):
		return getattr(self._task, 'Baseline6Work')

	@property
	def Baseline7BudgetCost(self):
		return getattr(self._task, 'Baseline7BudgetCost')

	@property
	def Baseline7BudgetWork(self):
		return getattr(self._task, 'Baseline7BudgetWork')

	@property
	def Baseline7Cost(self):
		return getattr(self._task, 'Baseline7Cost')

	@property
	def Baseline7DeliverableFinish(self):
		return getattr(self._task, 'Baseline7DeliverableFinish')

	@property
	def Baseline7DeliverableStart(self):
		return getattr(self._task, 'Baseline7DeliverableStart')

	@property
	def Baseline7Duration(self):
		return getattr(self._task, 'Baseline7Duration')

	@property
	def Baseline7DurationEstimated(self):
		return getattr(self._task, 'Baseline7DurationEstimated')

	@property
	def Baseline7DurationText(self):
		return getattr(self._task, 'Baseline7DurationText')

	@property
	def Baseline7Finish(self):
		return getattr(self._task, 'Baseline7Finish')

	@property
	def Baseline7FinishText(self):
		return getattr(self._task, 'Baseline7FinishText')

	@property
	def Baseline7FixedCost(self):
		return getattr(self._task, 'Baseline7FixedCost')

	@property
	def Baseline7FixedCostAccrual(self):
		return getattr(self._task, 'Baseline7FixedCostAccrual')

	@property
	def Baseline7Start(self):
		return getattr(self._task, 'Baseline7Start')

	@property
	def Baseline7StartText(self):
		return getattr(self._task, 'Baseline7StartText')

	@property
	def Baseline7Work(self):
		return getattr(self._task, 'Baseline7Work')

	@property
	def Baseline8BudgetCost(self):
		return getattr(self._task, 'Baseline8BudgetCost')

	@property
	def Baseline8BudgetWork(self):
		return getattr(self._task, 'Baseline8BudgetWork')

	@property
	def Baseline8Cost(self):
		return getattr(self._task, 'Baseline8Cost')

	@property
	def Baseline8DeliverableFinish(self):
		return getattr(self._task, 'Baseline8DeliverableFinish')

	@property
	def Baseline8DeliverableStart(self):
		return getattr(self._task, 'Baseline8DeliverableStart')

	@property
	def Baseline8Duration(self):
		return getattr(self._task, 'Baseline8Duration')

	@property
	def Baseline8DurationEstimated(self):
		return getattr(self._task, 'Baseline8DurationEstimated')

	@property
	def Baseline8DurationText(self):
		return getattr(self._task, 'Baseline8DurationText')

	@property
	def Baseline8Finish(self):
		return getattr(self._task, 'Baseline8Finish')

	@property
	def Baseline8FinishText(self):
		return getattr(self._task, 'Baseline8FinishText')

	@property
	def Baseline8FixedCost(self):
		return getattr(self._task, 'Baseline8FixedCost')

	@property
	def Baseline8FixedCostAccrual(self):
		return getattr(self._task, 'Baseline8FixedCostAccrual')

	@property
	def Baseline8Start(self):
		return getattr(self._task, 'Baseline8Start')

	@property
	def Baseline8StartText(self):
		return getattr(self._task, 'Baseline8StartText')

	@property
	def Baseline8Work(self):
		return getattr(self._task, 'Baseline8Work')

	@property
	def Baseline9BudgetCost(self):
		return getattr(self._task, 'Baseline9BudgetCost')

	@property
	def Baseline9BudgetWork(self):
		return getattr(self._task, 'Baseline9BudgetWork')

	@property
	def Baseline9Cost(self):
		return getattr(self._task, 'Baseline9Cost')

	@property
	def Baseline9DeliverableFinish(self):
		return getattr(self._task, 'Baseline9DeliverableFinish')

	@property
	def Baseline9DeliverableStart(self):
		return getattr(self._task, 'Baseline9DeliverableStart')

	@property
	def Baseline9Duration(self):
		return getattr(self._task, 'Baseline9Duration')

	@property
	def Baseline9DurationEstimated(self):
		return getattr(self._task, 'Baseline9DurationEstimated')

	@property
	def Baseline9DurationText(self):
		return getattr(self._task, 'Baseline9DurationText')

	@property
	def Baseline9Finish(self):
		return getattr(self._task, 'Baseline9Finish')

	@property
	def Baseline9FinishText(self):
		return getattr(self._task, 'Baseline9FinishText')

	@property
	def Baseline9FixedCost(self):
		return getattr(self._task, 'Baseline9FixedCost')

	@property
	def Baseline9FixedCostAccrual(self):
		return getattr(self._task, 'Baseline9FixedCostAccrual')

	@property
	def Baseline9Start(self):
		return getattr(self._task, 'Baseline9Start')

	@property
	def Baseline9StartText(self):
		return getattr(self._task, 'Baseline9StartText')

	@property
	def Baseline9Work(self):
		return getattr(self._task, 'Baseline9Work')

	@property
	def BaselineBudgetCost(self):
		return getattr(self._task, 'BaselineBudgetCost')

	@property
	def BaselineBudgetWork(self):
		return getattr(self._task, 'BaselineBudgetWork')

	@property
	def BaselineCost(self):
		return getattr(self._task, 'BaselineCost')

	@property
	def BaselineDeliverableFinish(self):
		return getattr(self._task, 'BaselineDeliverableFinish')

	@property
	def BaselineDeliverableStart(self):
		return getattr(self._task, 'BaselineDeliverableStart')

	@property
	def BaselineDuration(self):
		return getattr(self._task, 'BaselineDuration')

	@property
	def BaselineDurationEstimated(self):
		return getattr(self._task, 'BaselineDurationEstimated')

	@property
	def BaselineDurationText(self):
		return getattr(self._task, 'BaselineDurationText')

	@property
	def BaselineFinish(self):
		return getattr(self._task, 'BaselineFinish')

	@property
	def BaselineFinishText(self):
		return getattr(self._task, 'BaselineFinishText')

	@property
	def BaselineFixedCost(self):
		return getattr(self._task, 'BaselineFixedCost')

	@property
	def BaselineFixedCostAccrual(self):
		return getattr(self._task, 'BaselineFixedCostAccrual')

	@property
	def BaselineStart(self):
		return getattr(self._task, 'BaselineStart')

	@property
	def BaselineStartText(self):
		return getattr(self._task, 'BaselineStartText')

	@property
	def BaselineWork(self):
		return getattr(self._task, 'BaselineWork')

	@property
	def BudgetCost(self):
		return getattr(self._task, 'BudgetCost')

	@property
	def BudgetWork(self):
		return getattr(self._task, 'BudgetWork')

	@property
	def CPI(self):
		return getattr(self._task, 'CPI')

	@property
	def CV(self):
		return getattr(self._task, 'CV')

	@property
	def CVPercent(self):
		return getattr(self._task, 'CVPercent')

	@property
	def Calendar(self):
		return getattr(self._task, 'Calendar')

	@property
	def CalendarGuid(self):
		return getattr(self._task, 'CalendarGuid')

	@property
	def CalendarObject(self):
		return getattr(self._task, 'CalendarObject')

	@property
	def Confirmed(self):
		return getattr(self._task, 'Confirmed')

	@property
	def ConstraintDate(self):
		return getattr(self._task, 'ConstraintDate')

	@property
	def ConstraintType(self):
		return getattr(self._task, 'ConstraintType')

	@property
	def Contact(self):
		return getattr(self._task, 'Contact')

	@property
	def Cost(self):
		return getattr(self._task, 'Cost')

	@property
	def Cost1(self):
		return getattr(self._task, 'Cost1')

	@property
	def Cost10(self):
		return getattr(self._task, 'Cost10')

	@property
	def Cost2(self):
		return getattr(self._task, 'Cost2')

	@property
	def Cost3(self):
		return getattr(self._task, 'Cost3')

	@property
	def Cost4(self):
		return getattr(self._task, 'Cost4')

	@property
	def Cost5(self):
		return getattr(self._task, 'Cost5')

	@property
	def Cost6(self):
		return getattr(self._task, 'Cost6')

	@property
	def Cost7(self):
		return getattr(self._task, 'Cost7')

	@property
	def Cost8(self):
		return getattr(self._task, 'Cost8')

	@property
	def Cost9(self):
		return getattr(self._task, 'Cost9')

	@property
	def CostVariance(self):
		return getattr(self._task, 'CostVariance')

	@property
	def Created(self):
		return getattr(self._task, 'Created')

	@property
	def Critical(self):
		return getattr(self._task, 'Critical')

	@property
	def Date1(self):
		return getattr(self._task, 'Date1')

	@property
	def Date10(self):
		return getattr(self._task, 'Date10')

	@property
	def Date2(self):
		return getattr(self._task, 'Date2')

	@property
	def Date3(self):
		return getattr(self._task, 'Date3')

	@property
	def Date4(self):
		return getattr(self._task, 'Date4')

	@property
	def Date5(self):
		return getattr(self._task, 'Date5')

	@property
	def Date6(self):
		return getattr(self._task, 'Date6')

	@property
	def Date7(self):
		return getattr(self._task, 'Date7')

	@property
	def Date8(self):
		return getattr(self._task, 'Date8')

	@property
	def Date9(self):
		return getattr(self._task, 'Date9')

	@property
	def Deadline(self):
		return getattr(self._task, 'Deadline')

	@property
	def DeliverableFinish(self):
		return getattr(self._task, 'DeliverableFinish')

	@property
	def DeliverableGuid(self):
		return getattr(self._task, 'DeliverableGuid')

	@property
	def DeliverableName(self):
		return getattr(self._task, 'DeliverableName')

	@property
	def DeliverableStart(self):
		return getattr(self._task, 'DeliverableStart')

	@property
	def DeliverableType(self):
		return getattr(self._task, 'DeliverableType')

	@property
	def Duration(self):
		return getattr(self._task, 'Duration')

	@property
	def Duration1(self):
		return getattr(self._task, 'Duration1')

	@property
	def Duration10(self):
		return getattr(self._task, 'Duration10')

	@property
	def Duration10Estimated(self):
		return getattr(self._task, 'Duration10Estimated')

	@property
	def Duration1Estimated(self):
		return getattr(self._task, 'Duration1Estimated')

	@property
	def Duration2(self):
		return getattr(self._task, 'Duration2')

	@property
	def Duration2Estimated(self):
		return getattr(self._task, 'Duration2Estimated')

	@property
	def Duration3(self):
		return getattr(self._task, 'Duration3')

	@property
	def Duration3Estimated(self):
		return getattr(self._task, 'Duration3Estimated')

	@property
	def Duration4(self):
		return getattr(self._task, 'Duration4')

	@property
	def Duration4Estimated(self):
		return getattr(self._task, 'Duration4Estimated')

	@property
	def Duration5(self):
		return getattr(self._task, 'Duration5')

	@property
	def Duration5Estimated(self):
		return getattr(self._task, 'Duration5Estimated')

	@property
	def Duration6(self):
		return getattr(self._task, 'Duration6')

	@property
	def Duration6Estimated(self):
		return getattr(self._task, 'Duration6Estimated')

	@property
	def Duration7(self):
		return getattr(self._task, 'Duration7')

	@property
	def Duration7Estimated(self):
		return getattr(self._task, 'Duration7Estimated')

	@property
	def Duration8(self):
		return getattr(self._task, 'Duration8')

	@property
	def Duration8Estimated(self):
		return getattr(self._task, 'Duration8Estimated')

	@property
	def Duration9(self):
		return getattr(self._task, 'Duration9')

	@property
	def Duration9Estimated(self):
		return getattr(self._task, 'Duration9Estimated')

	@property
	def DurationText(self):
		return getattr(self._task, 'DurationText')

	@property
	def DurationVariance(self):
		return getattr(self._task, 'DurationVariance')

	@property
	def EAC(self):
		return getattr(self._task, 'EAC')

	@property
	def EarlyFinish(self):
		return getattr(self._task, 'EarlyFinish')

	@property
	def EarlyStart(self):
		return getattr(self._task, 'EarlyStart')

	@property
	def EarnedValueMethod(self):
		return getattr(self._task, 'EarnedValueMethod')

	@property
	def EffortDriven(self):
		return getattr(self._task, 'EffortDriven')

	@property
	def ErrorMessage(self):
		return getattr(self._task, 'ErrorMessage')

	@property
	def Estimated(self):
		return getattr(self._task, 'Estimated')

	@property
	def ExternalTask(self):
		return getattr(self._task, 'ExternalTask')

	@property
	def Finish(self):
		return getattr(self._task, 'Finish')

	@property
	def Finish1(self):
		return getattr(self._task, 'Finish1')

	@property
	def Finish10(self):
		return getattr(self._task, 'Finish10')

	@property
	def Finish2(self):
		return getattr(self._task, 'Finish2')

	@property
	def Finish3(self):
		return getattr(self._task, 'Finish3')

	@property
	def Finish4(self):
		return getattr(self._task, 'Finish4')

	@property
	def Finish5(self):
		return getattr(self._task, 'Finish5')

	@property
	def Finish6(self):
		return getattr(self._task, 'Finish6')

	@property
	def Finish7(self):
		return getattr(self._task, 'Finish7')

	@property
	def Finish8(self):
		return getattr(self._task, 'Finish8')

	@property
	def Finish9(self):
		return getattr(self._task, 'Finish9')

	@property
	def FinishSlack(self):
		return getattr(self._task, 'FinishSlack')

	@property
	def FinishText(self):
		return getattr(self._task, 'FinishText')

	@property
	def FinishVariance(self):
		return getattr(self._task, 'FinishVariance')

	@property
	def FixedCost(self):
		return getattr(self._task, 'FixedCost')

	@property
	def FixedCostAccrual(self):
		return getattr(self._task, 'FixedCostAccrual')

	@property
	def FixedDuration(self):
		return getattr(self._task, 'FixedDuration')

	@property
	def Flag1(self):
		return getattr(self._task, 'Flag1')

	@property
	def Flag10(self):
		return getattr(self._task, 'Flag10')

	@property
	def Flag11(self):
		return getattr(self._task, 'Flag11')

	@property
	def Flag12(self):
		return getattr(self._task, 'Flag12')

	@property
	def Flag13(self):
		return getattr(self._task, 'Flag13')

	@property
	def Flag14(self):
		return getattr(self._task, 'Flag14')

	@property
	def Flag15(self):
		return getattr(self._task, 'Flag15')

	@property
	def Flag16(self):
		return getattr(self._task, 'Flag16')

	@property
	def Flag17(self):
		return getattr(self._task, 'Flag17')

	@property
	def Flag18(self):
		return getattr(self._task, 'Flag18')

	@property
	def Flag19(self):
		return getattr(self._task, 'Flag19')

	@property
	def Flag2(self):
		return getattr(self._task, 'Flag2')

	@property
	def Flag20(self):
		return getattr(self._task, 'Flag20')

	@property
	def Flag3(self):
		return getattr(self._task, 'Flag3')

	@property
	def Flag4(self):
		return getattr(self._task, 'Flag4')

	@property
	def Flag5(self):
		return getattr(self._task, 'Flag5')

	@property
	def Flag6(self):
		return getattr(self._task, 'Flag6')

	@property
	def Flag7(self):
		return getattr(self._task, 'Flag7')

	@property
	def Flag8(self):
		return getattr(self._task, 'Flag8')

	@property
	def Flag9(self):
		return getattr(self._task, 'Flag9')

	@property
	def FreeSlack(self):
		return getattr(self._task, 'FreeSlack')

	@property
	def GroupBySummary(self):
		return getattr(self._task, 'GroupBySummary')

	@property
	def Guid(self):
		return getattr(self._task, 'Guid')

	@property
	def HideBar(self):
		return getattr(self._task, 'HideBar')

	@property
	def Hyperlink(self):
		return getattr(self._task, 'Hyperlink')

	@property
	def HyperlinkAddress(self):
		return getattr(self._task, 'HyperlinkAddress')

	@property
	def HyperlinkHREF(self):
		return getattr(self._task, 'HyperlinkHREF')

	@property
	def HyperlinkScreenTip(self):
		return getattr(self._task, 'HyperlinkScreenTip')

	@property
	def HyperlinkSubAddress(self):
		return getattr(self._task, 'HyperlinkSubAddress')

	@property
	def ID(self):
		return getattr(self._task, 'ID')

	@property
	def IgnoreResourceCalendar(self):
		return getattr(self._task, 'IgnoreResourceCalendar')

	@property
	def IgnoreWarnings(self):
		return getattr(self._task, 'IgnoreWarnings')

	@property
	def Index(self):
		return getattr(self._task, 'Index')

	@property
	def IsDurationValid(self):
		return getattr(self._task, 'IsDurationValid')

	@property
	def IsFinishValid(self):
		return getattr(self._task, 'IsFinishValid')

	@property
	def IsPublished(self):
		return getattr(self._task, 'IsPublished')

	@property
	def IsStartValid(self):
		return getattr(self._task, 'IsStartValid')

	@property
	def LateFinish(self):
		return getattr(self._task, 'LateFinish')

	@property
	def LateStart(self):
		return getattr(self._task, 'LateStart')

	@property
	def LevelIndividualAssignments(self):
		return getattr(self._task, 'LevelIndividualAssignments')

	@property
	def LevelingCanSplit(self):
		return getattr(self._task, 'LevelingCanSplit')

	@property
	def LevelingDelay(self):
		return getattr(self._task, 'LevelingDelay')

	@property
	def LinkedFields(self):
		return getattr(self._task, 'LinkedFields')

	@property
	def Manual(self):
		return getattr(self._task, 'Manual')

	@property
	def Marked(self):
		return getattr(self._task, 'Marked')

	@property
	def Milestone(self):
		return getattr(self._task, 'Milestone')

	@property
	def Name(self):
		return getattr(self._task, 'Name')

	@property
	def Notes(self):
		return getattr(self._task, 'Notes')

	@property
	def Number1(self):
		return getattr(self._task, 'Number1')

	@property
	def Number10(self):
		return getattr(self._task, 'Number10')

	@property
	def Number11(self):
		return getattr(self._task, 'Number11')

	@property
	def Number12(self):
		return getattr(self._task, 'Number12')

	@property
	def Number13(self):
		return getattr(self._task, 'Number13')

	@property
	def Number14(self):
		return getattr(self._task, 'Number14')

	@property
	def Number15(self):
		return getattr(self._task, 'Number15')

	@property
	def Number16(self):
		return getattr(self._task, 'Number16')

	@property
	def Number17(self):
		return getattr(self._task, 'Number17')

	@property
	def Number18(self):
		return getattr(self._task, 'Number18')

	@property
	def Number19(self):
		return getattr(self._task, 'Number19')

	@property
	def Number2(self):
		return getattr(self._task, 'Number2')

	@property
	def Number20(self):
		return getattr(self._task, 'Number20')

	@property
	def Number3(self):
		return getattr(self._task, 'Number3')

	@property
	def Number4(self):
		return getattr(self._task, 'Number4')

	@property
	def Number5(self):
		return getattr(self._task, 'Number5')

	@property
	def Number6(self):
		return getattr(self._task, 'Number6')

	@property
	def Number7(self):
		return getattr(self._task, 'Number7')

	@property
	def Number8(self):
		return getattr(self._task, 'Number8')

	@property
	def Number9(self):
		return getattr(self._task, 'Number9')

	@property
	def Objects(self):
		return getattr(self._task, 'Objects')

	@property
	def OutlineChildren(self):
		return getattr(self._task, 'OutlineChildren')

	@property
	def OutlineCode1(self):
		return getattr(self._task, 'OutlineCode1')

	@property
	def OutlineCode10(self):
		return getattr(self._task, 'OutlineCode10')

	@property
	def OutlineCode2(self):
		return getattr(self._task, 'OutlineCode2')

	@property
	def OutlineCode3(self):
		return getattr(self._task, 'OutlineCode3')

	@property
	def OutlineCode4(self):
		return getattr(self._task, 'OutlineCode4')

	@property
	def OutlineCode5(self):
		return getattr(self._task, 'OutlineCode5')

	@property
	def OutlineCode6(self):
		return getattr(self._task, 'OutlineCode6')

	@property
	def OutlineCode7(self):
		return getattr(self._task, 'OutlineCode7')

	@property
	def OutlineCode8(self):
		return getattr(self._task, 'OutlineCode8')

	@property
	def OutlineCode9(self):
		return getattr(self._task, 'OutlineCode9')

	@property
	def OutlineLevel(self):
		return getattr(self._task, 'OutlineLevel')

	@property
	def OutlineNumber(self):
		return getattr(self._task, 'OutlineNumber')

	@property
	def OutlineParent(self):
		return getattr(self._task, 'OutlineParent')

	@property
	def Overallocated(self):
		return getattr(self._task, 'Overallocated')

	@property
	def OvertimeCost(self):
		return getattr(self._task, 'OvertimeCost')

	@property
	def OvertimeWork(self):
		return getattr(self._task, 'OvertimeWork')

	@property
	def Parent(self):
		return getattr(self._task, 'Parent')

	@property
	def PathDrivenSuccessor(self):
		return getattr(self._task, 'PathDrivenSuccessor')

	@property
	def PathDrivingPredecessor(self):
		return getattr(self._task, 'PathDrivingPredecessor')

	@property
	def PathPredecessor(self):
		return getattr(self._task, 'PathPredecessor')

	@property
	def PathSuccessor(self):
		return getattr(self._task, 'PathSuccessor')

	@property
	def PercentComplete(self):
		return getattr(self._task, 'PercentComplete')

	@property
	def PercentWorkComplete(self):
		return getattr(self._task, 'PercentWorkComplete')

	@property
	def PhysicalPercentComplete(self):
		return getattr(self._task, 'PhysicalPercentComplete')

	@property
	def Placeholder(self):
		return getattr(self._task, 'Placeholder')

	@property
	def PredecessorTasks(self):
		return getattr(self._task, 'PredecessorTasks')

	@property
	def Predecessors(self):
		return getattr(self._task, 'Predecessors')

	@property
	def PreleveledFinish(self):
		return getattr(self._task, 'PreleveledFinish')

	@property
	def PreleveledStart(self):
		return getattr(self._task, 'PreleveledStart')

	@property
	def Priority(self):
		return getattr(self._task, 'Priority')

	@property
	def Project(self):
		return getattr(self._task, 'Project')

	@property
	def RecalcFlags(self):
		return getattr(self._task, 'RecalcFlags')

	@property
	def Recurring(self):
		return getattr(self._task, 'Recurring')

	@property
	def RegularWork(self):
		return getattr(self._task, 'RegularWork')

	@property
	def RemainingCost(self):
		return getattr(self._task, 'RemainingCost')

	@property
	def RemainingDuration(self):
		return getattr(self._task, 'RemainingDuration')

	@property
	def RemainingOvertimeCost(self):
		return getattr(self._task, 'RemainingOvertimeCost')

	@property
	def RemainingOvertimeWork(self):
		return getattr(self._task, 'RemainingOvertimeWork')

	@property
	def RemainingWork(self):
		return getattr(self._task, 'RemainingWork')

	@property
	def ResourceGroup(self):
		return getattr(self._task, 'ResourceGroup')

	@property
	def ResourceInitials(self):
		return getattr(self._task, 'ResourceInitials')

	@property
	def ResourceNames(self):
		return getattr(self._task, 'ResourceNames')

	@property
	def ResourcePhonetics(self):
		return getattr(self._task, 'ResourcePhonetics')

	@property
	def Resources(self):
		return getattr(self._task, 'Resources')

	@property
	def ResponsePending(self):
		return getattr(self._task, 'ResponsePending')

	@property
	def Resume(self):
		return getattr(self._task, 'Resume')

	@property
	def ResumeNoEarlierThan(self):
		return getattr(self._task, 'ResumeNoEarlierThan')

	@property
	def Rollup(self):
		return getattr(self._task, 'Rollup')

	@property
	def SPI(self):
		return getattr(self._task, 'SPI')

	@property
	def SV(self):
		return getattr(self._task, 'SV')

	@property
	def SVPercent(self):
		return getattr(self._task, 'SVPercent')

	@property
	def ScheduledDuration(self):
		return getattr(self._task, 'ScheduledDuration')

	@property
	def ScheduledFinish(self):
		return getattr(self._task, 'ScheduledFinish')

	@property
	def ScheduledStart(self):
		return getattr(self._task, 'ScheduledStart')

	@property
	def SplitParts(self):
		return getattr(self._task, 'SplitParts')

	@property
	def Start(self):
		return getattr(self._task, 'Start')

	@property
	def Start1(self):
		return getattr(self._task, 'Start1')

	@property
	def Start10(self):
		return getattr(self._task, 'Start10')

	@property
	def Start2(self):
		return getattr(self._task, 'Start2')

	@property
	def Start3(self):
		return getattr(self._task, 'Start3')

	@property
	def Start4(self):
		return getattr(self._task, 'Start4')

	@property
	def Start5(self):
		return getattr(self._task, 'Start5')

	@property
	def Start6(self):
		return getattr(self._task, 'Start6')

	@property
	def Start7(self):
		return getattr(self._task, 'Start7')

	@property
	def Start8(self):
		return getattr(self._task, 'Start8')

	@property
	def Start9(self):
		return getattr(self._task, 'Start9')

	@property
	def StartDriver(self):
		return getattr(self._task, 'StartDriver')

	@property
	def StartSlack(self):
		return getattr(self._task, 'StartSlack')

	@property
	def StartText(self):
		return getattr(self._task, 'StartText')

	@property
	def StartVariance(self):
		return getattr(self._task, 'StartVariance')

	@property
	def Status(self):
		return getattr(self._task, 'Status')

	@property
	def StatusManagerName(self):
		return getattr(self._task, 'StatusManagerName')

	@property
	def Stop(self):
		return getattr(self._task, 'Stop')

	@property
	def SubProjectReadOnly(self):
		return getattr(self._task, 'SubProjectReadOnly')

	@property
	def Subproject(self):
		return getattr(self._task, 'Subproject')

	@property
	def SuccessorTasks(self):
		return getattr(self._task, 'SuccessorTasks')

	@property
	def Successors(self):
		return getattr(self._task, 'Successors')

	@property
	def Summary(self):
		return getattr(self._task, 'Summary')

	@property
	def TCPI(self):
		return getattr(self._task, 'TCPI')

	@property
	def TaskDependencies(self):
		return getattr(self._task, 'TaskDependencies')

	@property
	def TeamStatusPending(self):
		return getattr(self._task, 'TeamStatusPending')

	@property
	def Text1(self):
		return getattr(self._task, 'Text1')

	@property
	def Text10(self):
		return getattr(self._task, 'Text10')

	@property
	def Text11(self):
		return getattr(self._task, 'Text11')

	@property
	def Text12(self):
		return getattr(self._task, 'Text12')

	@property
	def Text13(self):
		return getattr(self._task, 'Text13')

	@property
	def Text14(self):
		return getattr(self._task, 'Text14')

	@property
	def Text15(self):
		return getattr(self._task, 'Text15')

	@property
	def Text16(self):
		return getattr(self._task, 'Text16')

	@property
	def Text17(self):
		return getattr(self._task, 'Text17')

	@property
	def Text18(self):
		return getattr(self._task, 'Text18')

	@property
	def Text19(self):
		return getattr(self._task, 'Text19')

	@property
	def Text2(self):
		return getattr(self._task, 'Text2')

	@property
	def Text20(self):
		return getattr(self._task, 'Text20')

	@property
	def Text21(self):
		return getattr(self._task, 'Text21')

	@property
	def Text22(self):
		return getattr(self._task, 'Text22')

	@property
	def Text23(self):
		return getattr(self._task, 'Text23')

	@property
	def Text24(self):
		return getattr(self._task, 'Text24')

	@property
	def Text25(self):
		return getattr(self._task, 'Text25')

	@property
	def Text26(self):
		return getattr(self._task, 'Text26')

	@property
	def Text27(self):
		return getattr(self._task, 'Text27')

	@property
	def Text28(self):
		return getattr(self._task, 'Text28')

	@property
	def Text29(self):
		return getattr(self._task, 'Text29')

	@property
	def Text3(self):
		return getattr(self._task, 'Text3')

	@property
	def Text30(self):
		return getattr(self._task, 'Text30')

	@property
	def Text4(self):
		return getattr(self._task, 'Text4')

	@property
	def Text5(self):
		return getattr(self._task, 'Text5')

	@property
	def Text6(self):
		return getattr(self._task, 'Text6')

	@property
	def Text7(self):
		return getattr(self._task, 'Text7')

	@property
	def Text8(self):
		return getattr(self._task, 'Text8')

	@property
	def Text9(self):
		return getattr(self._task, 'Text9')

	@property
	def TotalSlack(self):
		return getattr(self._task, 'TotalSlack')

	@property
	def Type(self):
		return getattr(self._task, 'Type')

	@property
	def UniqueID(self):
		return getattr(self._task, 'UniqueID')

	@property
	def UniqueIDPredecessors(self):
		return getattr(self._task, 'UniqueIDPredecessors')

	@property
	def UniqueIDSuccessors(self):
		return getattr(self._task, 'UniqueIDSuccessors')

	@property
	def UpdateNeeded(self):
		return getattr(self._task, 'UpdateNeeded')

	@property
	def VAC(self):
		return getattr(self._task, 'VAC')

	@property
	def WBS(self):
		return getattr(self._task, 'WBS')

	@property
	def WBSPredecessors(self):
		return getattr(self._task, 'WBSPredecessors')

	@property
	def WBSSuccessors(self):
		return getattr(self._task, 'WBSSuccessors')

	@property
	def Warning(self):
		return getattr(self._task, 'Warning')

	@property
	def Work(self):
		return getattr(self._task, 'Work')

	@property
	def WorkVariance(self):
		return getattr(self._task, 'WorkVariance')


