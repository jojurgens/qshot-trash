import time
from sqlalchemy.sql.expression import _BinaryExpression
import qshot
import qshot.sql.model as m
from qshot.api._base import m, sqh, resolve
import qshot.api.find as api_find
import qshot.api.query as api_query
import qshot.config as CONFIG



def _add_version_data(v):
	from qshot.lib.qpath import pathstr
	import qshot.lib.helpers as h
	def table_row(k, v):
		return ('<tr><td><b><font color="#808080">%s:</font></b></td><td>'
		        '<font color=#C0C0C0>%s</font></td></tr>') % (k, v)

	if v['size']:
		v['size'] = 'yyyy'+pathstr.size_pretty('', v['size'])


	summary_frames = [
	            table_row('Size',       v['size']),
	            table_row('Length',     v['length']),
	            table_row('Missing',    v['missing_frameranges'] or 0),
	            #table_row('Equal Length',      ('no','yes')[v.equal_length]),
	            #table_row('Overshoot',         ('no','yes')[v.overshoot is True])
	    ]
	v['summary_frames'] = '<table>%s</table>' % '\n'.join(summary_frames)

	summary_dates = [
	            table_row('Age', h.time_ago(v['newest']).replace(' ago','')),
	            table_row('Oldest', '%s' % v['oldest'].strftime('%b %d, %y')),
	            table_row('Newest', '%s' % v['newest'].strftime('%b %d, %y')),

	##	        table_row('Oldest frame', '%s (%s)'\
	##	                  % (v.oldest.strftime('%b %d, %y'), h.time_ago(v.oldest))),
	##	        table_row('Newest frame', '%s (%s)'\
	##	                  % (v.newest.strftime('%b %d, %y'), h.time_ago(v.newest))),
	            #table_row('Days',  v.days),
	            table_row('Range', '%s days' % v['age_difference']),
	            ]
	v['summary_dates'] = '<table>%s</table>' % '\n'.join(summary_dates)
	return v

