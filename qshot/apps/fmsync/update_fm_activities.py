from qshot.apps.fmsync import filemaker as fm
from qshot import loggers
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

	entry = entities[0]

	# Query for testing:
	testquery = """
SELECT empl.shortname AS `empl.shortname`,
	hr.sheet_employee_id,
       hr.sheet_activity_id AS actv_id,
       hr.activity_label,
       ac.category_label,
       sheet_day_{0}, sheet_day_{0}_text,
       hr.id
FROM qa_hours AS hr,
     qa_employees_safe AS empl,
     qa_activities AS ac
WHERE hr.sheet_employee_id = empl.id
  AND ac.id=hr.sheet_activity_id
  AND hr.id = {1}""".format(entry['day'], entry['fm'])
	#testbang = fm.execute_fm_query(testquery)

	statement = [u'UPDATE qa_hours SET ']
	if column=='comment':
		statement.append(u"sheet_day_{0}_text='{1}'".format(entry['day'], value))
	else:
		statement.append(u"sheet_day_{0}={1}".format(entry['day'], value))
	#if len(entities)==1:
	statement.append(u'WHERE id=%i' % entry['fm'])
	#print('-'*100)
	#print(u' '.join(statement))
	#print('\n'+testquery)

	LOG.debug('Update FileMaker')
	fm.execute_fm_query(' '.join(statement), commit=True)
