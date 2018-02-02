"""
Compare the results from two versions of ShotStatus, to assert that we
haven't changed any results due to changes made by a refactor. We just assume
that the result from the first version is correct, and raise hell if anything
is different in the results from the second version.
"""

import shot_status as module1
import shot_status2 as module2


stat1 = module1.main('kutoppen', '', print_=False, return_table=False)
stat2 = module2.main('kutoppen', '', print_=False, return_table=False)
stat1
project_statuses = [x.code for x in module1.get_statuses('Task', 'kutoppen')]

for step in stat1._steps:
	data1 = stat1['tasks_by_step'].get(step)
	data2 = stat2['tasks_by_step'].get(step)
	if not data1:
		assert not data2
	if data1:
		for status in project_statuses:
			if status in data1['tasks_by_status']:
				assert status in data2['tasks_by_status']
				statusdata1 = data1['tasks_by_status'][status]
				statusdata2 = data2['tasks_by_status'][status]
				for k, v2 in statusdata2.items():
					if k=='status_tasks':
						v1 = statusdata1.get('status_tasks',statusdata1['tasks'])
					elif k=='_step':
						v1 = statusdata1.get('_step',statusdata1['_STEP'])
					elif k=='_status':
						v1 = statusdata1.get('_status',statusdata1['_STATUS'])
					else:
						v1 = statusdata1[k]
					if k=='_status_sequences':
						#for seq, seqdata in v1.items():
						continue
					if v1 != v2:
						print 'Fuck', k
stat1