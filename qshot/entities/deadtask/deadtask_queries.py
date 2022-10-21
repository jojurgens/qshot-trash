import datetime as dt
import pprint
import dateutil.parser

import qshot
import qshot.constants as c
from qshot import api
from qshot.lib.qdead.api import query as qdead_query
from qshot.lib.qdead.qshot_util import status as qdead_status

def get_tasks(filters):
	con = qdead_query.deadline_connect()
	tasks = con.Tasks.GetJobTasks(filters['JobID'])
	#tasks = qdead_query.mongo_connect().JobTasks.find(filters)

	result = []
	for i, j in enumerate(tasks['Tasks']):
		data = j.copy()
		data.pop('Props', None)
		data.update({
			'id': i,
			'JobID': filters.get('JobID'),
			'status': qdead_status.job_status(j),
			'entity_type': 'DeadTask',
			'code':    str(j['TaskID']),
		})

		for datecol in ('Start', 'StartRen', 'Comp'):
			datestr = j[datecol]
			if datestr.startswith('0001-01-01'):
				date = None
			else:
				#datetime.datetime('2022-10-13T20:09:41+02:00')
				#date = dt.datetime.strptime(datestr.replace('T', ' ').split('.')[0],
				#	                        '%Y-%m-%d %H:%M:%S')
				date = dateutil.parser.parse(datestr)
				if date and date.year==1:
					date = None
			data[datecol] = date
		#for datecol in ('TotalClock', 'UsedClock'):
		#	data[datecol] = dt.datetime.fromtimestamp(data[datecol])
		from qshot.lib.timedate import seconds_to_string
		if data['Comp']:
			seconds = (data['Comp'] - data['StartRen']).seconds
		else:
			seconds = (dt.datetime.now() - data['StartRen']).seconds
		data['RenderTime'] = seconds_to_string(seconds)
		result.append(data)

	return result

def get_reports(job_id, task_id):

	con = qdead_query.deadline_connect()
	reports = con.TaskReports.GetAllTaskLogReportsContents(job_id, task_id)
	text = ['Showing last of %i reports:' % len(reports), '-'*100]
	text.append(reports[-1])
	return '\n'.join(text)