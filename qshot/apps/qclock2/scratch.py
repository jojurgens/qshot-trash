from qshot.api import taskwork
from qshot import _entity_hash as _hash
from . import filemaker as fm

def weekview_edited(app, column, value, rows, what='hours', **swallow):
	# only supporting single rows for now
	row = rows[0]
	if row['data_type']=='Qore Activity':
		fm_id = row['id']
		date = row['dates'][column]
		day = date.day

		if what=='hours' and isinstance(value, basestring):
			if value=='':
				value = 0
			elif all([x in list('01234567890,.') for x in value]):
				value = float(value.replace(',', '.'))

		statement = [u'UPDATE qa_hours SET ']
		if column=='comment':
			statement.append(u"sheet_day_{0}_text='{1}'".format(day, value))
		else:
			statement.append(u"sheet_day_{0}={1}".format(day, value))
		statement.append(u'WHERE id=%i' % fm_id)

		fm.execute_fm_query(' '.join(statement), commit=True)
	else:
		# set_taskwork_value > api.set_column_value > ([9175L], 'hours', 1.0, 'dict')
		# sync_hours.ShitShakerSync( user_id, date)
		# find or create taskwork entry
		work = taskwork.find_or_create(user = app.user,
									   task = row['_task'],
									   date = row['dates'][column],
									   add_to_session = True,
									   return_type = 'declarative',
									   commit = False)
		work.hours = value
		work.commit()




import pprint
def _dayToolTipSetter(self, item, colConfigX, rowDataX, cellDataX):
	if rowDataX.get('comment'):
		commentstr = '<br><i>%s</i><br>' % rowDataX['comment']
	else:
		commentstr = ''
	projectname = rowDataX['qshot_project'].get('code') or rowDataX['fmproject'].get('name')
	html = (u'<b>{activity_label}</b><br>'
            u'{projectname}<br>'
	        u'{day}'
            u'{commentstr}'
            .format(day = rowDataX['dates'][colConfigX.code].strftime('%A, %B %m'),
	                commentstr     = commentstr,
	                activity_label = rowDataX['activity_label'],
	                projectname    = (rowDataX['qshot_project'].get('code')
	                                  or rowDataX['fmproject'].get('name'))
					))
    #                fetchedstr     = rowDataX['fetched'].strftime('%H:%M:%S')))
    #        u'<font color=darkgrey>Fetched: {fetchedstr}</font><br>'

	#if rowDataX['data_type']=='Qore Activity':
	#	debug = {k: rowDataX[k] for k in ('id', 'data_type', 'days', 'activity', 'dates',
	#	                                  'fmproject', 'qshot_project', 'employee')}
	#else:
	#	debug = {k: rowDataX[k] for k in ('id', 'data_type', 'dates',
	#		                              'mon', 'tue', 'wed', 'thu', 'fri',
	#	                                  'sat', 'sun')}
	#	debug['task'] = _hash(rowDataX['_task'],
	#	                      extra_columns=['step', 'bid_days', 'status',
	#	                                     'worked', 'remaining', 'usernames'])
	#	debug['days'] = [_hash(tw, extra_columns=['date', 'hours', 'status'])
	#	                 for tw in rowDataX['days']]
    #
	#html += '<hr><pre>%s</pre>' % pprint.pformat(debug).replace(" u'", " '")
	return html