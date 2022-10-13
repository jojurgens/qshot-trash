import datetime as dt
import pprint

import qshot
import qshot.constants as c
from qshot import api
from qshot.lib.qdead.qshot_util.status import dead_statusnumbers
from qshot.lib.qdead.api import query as qdead_query
from qshot.lib.qdead.qshot_util import status as qdead_status

def get_jobs(filters):
	con = qdead_query.deadline_connect()
	tasks = con.Tasks.GetJobTasks(filters['JobID'])
	#tasks = qdead_query.mongo_connect().JobTasks.find(filters)

	result = []
	for i, j in enumerate(tasks['Tasks']):
		data = j.copy()
		data.pop('Props', None)
		data.update({
			'id': i,
			'status': qdead_status.job_status(j),
			'entity_type': 'DeadlineTask',
			'code':    str(j['TaskID']),
		})

		for datecol in ('Start', 'StartRen', 'Comp'):
			datestr = j[datecol]
			if datestr.startswith('0001-01-01'):
				date = None
			else:
				date = dt.datetime.strptime(datestr.replace('T', ' ').split('.')[0],
					                        '%Y-%m-%d %H:%M:%S')
				if date and date.year==1:
					date = None
			data[datecol] = date
		#for datecol in ('TotalClock', 'UsedClock'):
		#	data[datecol] = dt.datetime.fromtimestamp(data[datecol])
		#from qshot.lib.timedate import seconds_to_string
		#data['RenderTime'] = seconds_to_string()
		result.append(data)

	return result