# Some random functions that need to be reloaded constantly while devving stuff

def dayTooltipSetter(self, item, colConfigX, rowDataX, cellDataX):
	day = rowDataX['days'].get(colConfigX.code)
	commentstr = id = daystr = 'na'
	if day:
		if day.get('placeholder'):
			daystr = '<font color=red><b>placeholder</font></b>'
			commentstr, id = '', ''
		else:
			daystr = day['date'].strftime('%A, %B %d')
			commentstr = '<br><i>%s</i><br>' % day['comment']  if rowDataX.get('comment') else ''
			id = day['id']

	html = (u'<b>{activity_label}</b><br>'
			u'{projectname}<br>'
			u'{day} ({id})'
			u'{commentstr}'
			.format(day=daystr, id=id, commentstr=commentstr,
					activity_label = rowDataX['activity_label'],
					projectname    = (rowDataX['qshot_project'].get('code')
									  or rowDataX['fm_project'].get('name'))
					))
	if 'dev' in __file__:
		import pprint
		html += '<pre>%s</pre>' % pprint.pformat(rowDataX['activity']).replace("u'", "'")
	return html