import time
import qshot
import qshot.sql.session as session
import qshot.configg.gui as CONFIG2
import qshot.api.db as db
##tm = time.time()
##NOTE_SESSION = session.init(event_logging=False)
##print 'INIT NOTE SESSION:', round(time.time()-tm, 4)

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

"""SLIGHT MISMATCH

SELECT COUNT(Note.id)
FROM Note
LEFT OUTER JOIN `Reply` AS `Reply_1` ON `Note`.id = `Reply_1`.note_id
LEFT OUTER JOIN `Project` AS `Project_1` ON `Project_1`.id = `Note`.project_id
WHERE `Note`.retired = 0
	AND (Note.subject LIKE '%rune%' OR Note.content LIKE '%rune%' OR Note.projectname LIKE '%rune%' OR Note.author LIKE '%rune%' OR Reply_1.content LIKE '%rune%')

GROUP BY Note.id

SELECT COUNT(Reply_1.id) AS reply_count, `Note`.id AS `Note_id`, `Note`.code AS `Note_code`, `Note`.created_by_str AS `Note_created_by_str`, `Note`.updated_by_str AS `Note_updated_by_str`, `Note`.created_at AS `Note_created_at`, `Note`.updated_at AS `Note_updated_at`, `Note`.retired AS `Note_retired`, `Note`.projectname AS `Note_projectname`, `Note`.author AS `Note_author`, `Note`.status AS `Note_status`, `Note`.closed AS `Note_closed`, `Note`.type AS `Note_type`, `Note`.linked_entity_type AS `Note_linked_entity_type`, `Note`.link_code AS `Note_link_code`, `Note`.step AS `Note_step`, `Note`.subject AS `Note_subject`, `Note`.content AS `Note_content`, `Note`.attachment AS `Note_attachment`, `Note`.updated_by_id AS `Note_updated_by_id`, `Note`.created_by_id AS `Note_created_by_id`, `Note`.project_id AS `Note_project_id`  FROM Note
LEFT OUTER JOIN `Reply` AS `Reply_1` ON `Note`.id = `Reply_1`.note_id
LEFT OUTER JOIN `Project` AS `Project_1` ON `Project_1`.id = `Note`.project_id
WHERE `Note`.retired = 0
	AND (Note.subject LIKE '%rune%' OR Note.content LIKE '%rune%' OR Note.projectname LIKE '%rune%' OR Note.author LIKE '%rune%' OR Reply_1.content LIKE '%rune%')
GROUP BY Note.id
"""

COLUMNS = '''COUNT(Reply_1.id) AS reply_count, `Note`.id AS `Note_id`, `Note`._thumbnail AS `Note__thumbnail`, `Note`.code AS `Note_code`,
`Note`.created_by_str AS `Note_created_by_str`, `Note`.updated_by_str AS `Note_updated_by_str`, `Note`.created_at AS `Note_created_at`,
`Note`.updated_at AS `Note_updated_at`, `Note`.retired AS `Note_retired`, `Note`.projectname AS `Note_projectname`,
`Note`.author AS `Note_author`, `Note`.status AS `Note_status`, `Note`.closed AS `Note_closed`, `Note`.type AS `Note_type`,
`Note`.linked_entity_type AS `Note_linked_entity_type`, `Note`.link_code AS `Note_link_code`, `Note`.step AS `Note_step`,
`Note`.subject AS `Note_subject`, `Note`.content AS `Note_content`, `Note`.attachment AS `Note_attachment`,
`Note`.updated_by_id AS `Note_updated_by_id`, `Note`.created_by_id AS `Note_created_by_id`, `Note`.project_id AS `Note_project_id`
'''.replace('\n',' ')

def equals_or_like(shitbang, value):
	if '%' in value:
		return  "AND %s LIKE '%s'\n" % (shitbang, value)
	else:
		return  "AND %s = '%s'\n" % (shitbang, value)




def load(filters, columns=COLUMNS, scoped_session=False,
         print_=False, cheap_editorial_hack=False, *args, **kwargs):
	if not isinstance(filters, dict):
		raise TypeError(filters)
	filters.update(kwargs)

##	if filters.get('conditions'):
##		ids = filters['conditions']['conditions'][0][2]
##		query = 'SELECT %s FROM Note WHERE Note.id in (%s)' % (columns, ','.join(ids))
##		return _do_query(widget, query, scoped_session)

	filters = filters.copy()

	for k in ['active_projects', 'project', 'all', 'tasks', 'closed', 'text_search',
	          'step', 'author', 'type', 'link_code', 'subject', 'sent', 'id']:
		if k not in filters:
			filters[k] = None

		if isinstance(filters[k], basestring) and '*' in filters[k]:
			filters[k] = filters[k].replace('*','%')

	user = qshot.LoggedInUser.name

	if not scoped_session:
		LOG('LOAD NOTES (vanilla sql)')

	if filters['sent'] or filters['all']:
		filters['tasks'] = False

	if not filters['tasks']:
		query = 'SELECT %s From Note\n' % columns
	else:
		query = 'SELECT %s FROM `Task`\n' % columns

	if filters['tasks']:
		query += 'INNER JOIN `x_Note_Task` AS `x_Note_Task_1` ON `Task`.id = `x_Note_Task_1`.`Task_id`\n'
		query += 'INNER JOIN `Note` ON `Note`.id = `x_Note_Task_1`.`Note_id`\n'

	query += 'LEFT OUTER JOIN `Reply` AS `Reply_1` ON `Note`.id = `Reply_1`.note_id\n'

	if filters['active_projects'] or qshot.LOCATION=='animando':
		query += 'LEFT OUTER JOIN `Project` AS `Project_1` ON `Project_1`.id = `Note`.project_id\n'


	query += 'WHERE `Note`.retired = 0\n'

	if filters['id']:
		if isinstance(filters['id'], (list, tuple)):
			query += ' AND Note.id IN (%s) ' % ','.join(map(str, filters['id']))
		else:
			query += ' AND Note.id = %s ' % filters['id']

	#if not filters['all']:
		#if filters['author'] and filters['tasks']:
		#	query += "AND ((`task`.usernames='%s' AND Task.status NOT IN ('fin','omt','wtg')) OR Note.author='%s')\n" % (user,user)

	if filters['sent']:
		#query += "AND Note.author='%s')\n" % user
		query += equals_or_like('Note.author', user)
	elif filters['author']:
		query += equals_or_like('Note.author', filters['author'])
	elif filters['tasks']:
		query += "\tAND `task`.usernames='%s' AND Task.status NOT IN ('fin','omt','wtg')\n" % user

	if filters['link_code']:
		query += equals_or_like('Note.link_code', filters['link_code'])

	if filters['subject']:
		query += "\tAND (`note`.subject LIKE '%{0}%' OR `note`.content LIKE '%{0}%')\n".format(filters['subject'])

	if filters['step']:
		query += equals_or_like('Note.step', filters['step'])

	if filters['project']:
		query += equals_or_like('Note.projectname', filters['project'])

	if filters['type'] == 'info':
		query += "\tAND `note`.type IN ('info','comment')\n"
	elif filters['type'] not in ('', 'all', None):
		query += "\tAND `note`.type='%s'\n" % filters['type']

	if not filters['closed']:
		query += '\tAND (Note.closed = 0 OR Note.closed IS NULL)\n'

	if filters['active_projects']:
		query += "\tAND Project_1.status = 'active'\n AND Project_1.id NOT IN (978,408,409)\n"

	if qshot.LOCATION == 'animando':
		query += "\tAND Project_1.tag_str = 'animando'\n"

	if filters['text_search']:
		text = filters['text_search'].replace('*','%')
		try:
			text = api.shot.shot_searchstring(text)
		except:
			pass
		query += ("\tAND (Note.subject LIKE '%{text}%' "
		          "OR Note.content LIKE '%{text}%' "
		          "OR Note.projectname LIKE '%{text}%' "
		          "OR Note.author LIKE '%{text}%' "
		          "OR Reply_1.content LIKE '%{text}%')\n").format(text=text)

	if qshot.LoggedInUser._USERNAME.lower() in ('jo','carl'):
		query += ("\nOR (Note.step='editorial' "
		          "AND Note.closed!=1 and Note.closed IS NOT NULL)\n")


	query += 'GROUP BY Note.id'

	if not scoped_session:
		LOG(query)
	if print_:
		#import qshot.sql.helpers as sqh
		#sqh.print_query(query)
		print query

	tm = time.time()

##	if not scoped_session and 'jxj' in __file__:
##		print '\n'+query
	#result = _do_query(widget, query, scoped_session)

	result = db.execute(query, query_name = 'q::note_page_scratch.load')

	for rec in result:
		for k,v in rec.items():
			rec[k.replace('Note_','')] = rec.pop(k)
		rec['entity_type'] = 'Note'
	return result

####	result = NoteCount(result)
####	result._query = query
##
##	#if not scoped_session and not result and filters['project']=='solan':
##	return result
##
####import UserList
####class NoteCount(UserList):
####	pass
##
##"""
##SELECT COUNT(Reply_1.id) AS reply_count, `Note`.id AS `Note_id`, `Note`._thumbnail AS `Note__thumbnail`, `Note`.code AS `Note_code`, `Note`.created_by_str AS `Note_created_by_str`, `Note`.updated_by_str AS `Note_updated_by_str`, `Note`.created_at AS `Note_created_at`, `Note`.updated_at AS `Note_updated_at`, `Note`.retired AS `Note_retired`, `Note`.projectname AS `Note_projectname`, `Note`.author AS `Note_author`, `Note`.status AS `Note_status`, `Note`.closed AS `Note_closed`, `Note`.type AS `Note_type`, `Note`.linked_entity_type AS `Note_linked_entity_type`, `Note`.link_code AS `Note_link_code`, `Note`.step AS `Note_step`, `Note`.subject AS `Note_subject`, `Note`.content AS `Note_content`, `Note`.attachment AS `Note_attachment`, `Note`.updated_by_id AS `Note_updated_by_id`, `Note`.created_by_id AS `Note_created_by_id`, `Note`.project_id AS `Note_project_id`  FROM `Task`
##INNER JOIN `x_Note_Task` AS `x_Note_Task_1` ON `Task`.id = `x_Note_Task_1`.`Task_id`
##INNER JOIN `Note` ON `Note`.id = `x_Note_Task_1`.`Note_id`
##LEFT OUTER JOIN `Reply` AS `Reply_1` ON `Note`.id = `Reply_1`.note_id
##LEFT OUTER JOIN `Project` AS `Project_1` ON `Project_1`.id = `Note`.project_id
##WHERE `Note`.retired = 0
##	AND `task`.usernames='alvaro' AND Task.status NOT IN ('fin','omt','wtg')
##	AND (Note.closed = 0 OR Note.closed IS NULL)
##	AND Project_1.status = 'active'
##GROUP BY Note.id"""
##
##def _do_query(widget, query_string, scoped_session):
##	result = db.execute(query_string,
##	                    query_name = 'q::note_page_scratch.load')
####	print '-'*80
####	print query
####	print 'filters:', filters
####	print 'Found %i notes in %s seconds' %  (len(result), round(time.time()-tm, 1))
####	print '-'*80
##
##	for rec in result:
##		for k,v in rec.items():
##			rec[k.replace('Note_','')] = rec.pop(k)
##		rec['entity_type'] = 'Note'
##	return result




def get_user_note_count(mark_as_read=False):
	notes = load({'active_projects': True,
	              'author': False,
	              'all': False,
	              'tasks': True,
	              'closed': False,
	              'type': 'all',
	              'text_search': ''},
	             cheap_editorial_hack=True)
	user = qshot.LoggedInUser
	note_ids = map(int, [n['id'] for n in notes])

	query = "SELECT id, _read_notes, code FROM User WHERE shortname='%s'" % user._USERNAME
	user_record = db.execute(query,
		                      print_query=CONFIG2.print_calls['startup'],
		                      caller='get_user_note_count',
		                      scoped_session=True)
	if not user_record:
		return [], []

	if mark_as_read:
		value = str(note_ids)
		#id = user_record[0]['id']
		id = user._USERNAME
		print "UPDATE User SET _read_notes = '{value}' WHERE  shortname='{id}'".format(**locals())
		FAEN = db.execute(
		    "UPDATE User SET _read_notes = '{value}' WHERE shortname='{id}'".format(**locals()),
		    scoped_session=True)
		updated_data = db.execute(
		    "SELECT id, _read_notes, code FROM User WHERE shortname='%s'" % user._USERNAME,
		    scoped_session=True)
		updated_data = eval(updated_data[0]['_read_notes'])

		#import qshot.sql.model as m
		#USR = m.User.find_one(m.User.id==user_record['id'])
		now_what_the_fuck = get_user_note_count()
		return now_what_the_fuck

	previous_read = user_record[0]['_read_notes']

	if previous_read:
		previous_read = eval(previous_read)
		new_notes = [n for n in notes if n['id'] not in previous_read]
		1
	else:
		new_notes = note_ids

	return notes, new_notes


if __name__=='__main__':
	qshot.LoggedInUser.set_user('carl')
	count = get_user_note_count()
	notes = load({}, id=14785)
	notes
##				 {'active_projects': True,
##	              'author': False,
##	              'tasks': True,
##	              'closed': False,
##	              'all': False,
##	              'text_search': u''},
##	             print_=True)
##	notes
####
####	notes = load(None,
####				 {'active_projects': True,
####	              'author': False,
####	              'tasks': True,
####	              'closed': False,
####	              'text_search': u''})
####	notes