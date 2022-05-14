from qshot import _entity_hash as _hash

def weekview_edited(app, column, value, rows, caller=''):

    # Each row either represents a single Qore row, or multiple
    # Qshot TaskWork rows
    # In either case, ``column is the
    day = column.code
    #if row
    row = dataq



import pprint
def _dayToolTipSetter(self, item, colConfigX, rowDataX, cellDataX):
	if rowDataX.get('comment'):
		commentstr = '<i>%s</i><br>' % rowDataX['comment']
	else:
		commentstr = ''
	projectname = rowDataX['qshot_project'].get('code') or rowDataX['fmproject'].get('name')
	html = (u'<b>{activity_label}</b><br>'
            u'{projectname}<br>'
            u'{commentstr}'
            u'<font color=darkgrey>Fetched: {fetchedstr}</font><br>'
            .format(commentstr     = commentstr,
                    activity_label = rowDataX['activity_label'],
	                projectname    = (rowDataX['qshot_project'].get('code')
	                                  or rowDataX['fmproject'].get('name')),
                    fetchedstr     = rowDataX['fetched'].strftime('%H:%M:%S')))

	if rowDataX['data_type']=='Qore Activity':
		debug = {k: rowDataX[k] for k in ('id', 'data_type', 'days', 'activity', 'dates',
		                                  'fmproject', 'qshot_project', 'employee')}
	else:
		debug = {k: rowDataX[k] for k in ('id', 'data_type', 'dates',
			                              'mon', 'tue', 'wed', 'thu', 'fri',
		                                  'sat', 'sun')}
		debug['task'] = _hash(rowDataX['_task'],
		                      extra_columns=['step', 'bid_days', 'status',
		                                     'worked', 'remaining', 'usernames'])
		debug['days'] = [_hash(tw, extra_columns=['date', 'hours', 'status'])
		                 for tw in rowDataX['days']]

	html += '<hr><pre>%s</pre>' % pprint.pformat(debug).replace(" u'", " '")
	return html