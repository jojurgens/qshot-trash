from __future__ import absolute_import, print_function

import qshot
import qshot.api
from qshot.api import taskwork
from qshot import loggers
import qshot.sql.helpers as sqh
if qshot.TYPE_CHECKING:
	import qshot.sql.model
	from qshot.apps.qclock.datatypes import QClockRow

LOG = loggers.getLogger(__name__)

def save_weekview_entries(what, # type: str
						  user, # type: dict
						  day, # type: str
						  value, # type: float | str
						  rows, # type: list[QClockRow]
						  callback=None
						  ):
	# only supporting single rows for now
	result = {'work': None}
	row = rows[0]
	sqh.replace_sessions()
	work = taskwork.find_or_create(user = user,
								   task = row.qr_task,
								   date = row.qr_days[day].tw_date,
								   add_to_session = True,
								   return_type = 'declarative',
								   commit = False
								   ) # type: qshot.sql.model.TaskWork
	if row.qr_data_type in ('Asset Tasks', 'Sequence Tasks'):
		result['message'] = u"Saved {qr_project_name} / {qr_task[code]}".format(**row)  # type: ignore
	else:
		result['message'] = u"Saved {qr_project_name} / {qr_taskgroup_label}".format(**row) # type: ignore

	if what=='hours':
		LOG.info('Set hours=%s on %s' % (value, work))
		# Callback is usually app._weekview_edited_callback
		work.hours = value  # type: ignore 
	else:
		LOG.info('Set comment on %s' % work)
		work.comment = value # type: ignore
	work.commit()
	result['work'] = work
	return result