from __future__ import absolute_import, print_function

import qshot
import qshot.api
from qshot.api import taskwork
from qshot import loggers
import qshot.sql.helpers as sqh

LOG = loggers.getLogger(__name__)

def save_weekview_entries(what, user, day, value, rows, callback=None):
	# only supporting single rows for now
	result = {'work': None}
	row = rows[0]
	sqh.replace_sessions()
	work = taskwork.find_or_create(user = user,
								   task = row['qr_task'],
								   date = row['qr_days'][day]['tw_date'],
								   add_to_session = True,
								   return_type = 'declarative',
								   commit = False
								   ) # type: qshot.sql.model.TaskWork
	if row['qr_data_type'] in ('Asset Tasks', 'Sequence Tasks'):
		result['message'] = u"Saved {qr_project_name} / {qr_task[code]}".format(**row)
	else:
		result['message'] = u"Saved {qr_project_name} / {qr_taskgroup_label}".format(**row)

	if what=='hours':
		LOG.info('Set hours=%s on %s' % (value, work))
		# Callback is usually app._weekview_edited_callback
		work.hours = value
	else:
		LOG.info('Set comment on %s' % work)
		work.comment = value
	work.commit()
	result['work'] = work
	return result

##def get_recent_tasks(self, user_id):
##	#LOG.debug(str(user_id))
##	from .old import qshot_readers
##	return qshot_readers.recent_tasks(user_id,
##									  query_name='App.api.get_recent_tasks')
##
##def get_user_tasks(self, user_id):
##	#LOG.debug(str(user_id))
##	from .old import qshot_readers
##	return qshot_readers.user_tasks(user_id, query_name='App.api.get_user_tasks')