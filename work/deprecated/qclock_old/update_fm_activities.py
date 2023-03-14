from __future__ import print_function

from qshot.apps.fmsync import filemaker as fm
from qshot import loggers
from qshot.qsix import basestring
LOG = loggers.getLogger(__name__)

def shitball(entities, column, value):
	# Data from QClock looks like this>
	"""
	{'code': u'2021/6 - Pipeline / IT-Drift - Jo J. - Editorial v2.1',
	'comment': '',
	'date': datetime.date(2021, 6, 21),
	'day': 21,
	'entity_type': 'QoreEntry',
	'fm': 692L,
	'fm_activity_id': 1126L,
	'fm_activity_label': u'Editorial v2.1',
	'fm_category_label': None,
	'fm_employee_id': 375L,
	'fm_project_id': 377L,
	'fm_project_name': u'Pipeline / IT-Drift',
	'fm_username': u'Jo J.',
	'hours': Decimal('1.00'),
	'id': 692.21,
	'key': (692, 21),
	'month': 6L,
	'status': 'inserted',
	'user_id': 15,
	'year': 2021L}
	"""
	LOG.debug('')
	entry = entities[0]

	if column=='hours' and isinstance(value, basestring):
		if value=='':
			value = 0
		elif all([x in list('01234567890,.') for x in value]):
			value = float(value.replace(',', '.'))

	statement = [u'UPDATE qa_hours SET']
	if column=='comment':
		statement.append(u"sheet_day_{0}_text='{1}'".format(entry['day'], value))
	else:
		statement.append(u"sheet_day_{0}={1}".format(entry['day'], value))
	statement.append(u'WHERE id=%i' % entry['fm'])

	LOG.debug('Update FileMaker')
	fm.execute_fm_query(' '.join(statement), commit=True,
						query_name='update_fm_activities')
	print(' '.join(statement))
