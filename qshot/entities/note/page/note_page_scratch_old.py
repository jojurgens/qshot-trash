from __future__ import print_function
import time
import warnings
import qshot
import qshot.sql.helpers as sqh
import qshot.sql.session as session
import qshot.configg.gui as CONFIG2

from qshot.loggers import get_logname, register_logger, print_calls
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
`Note`.updated_by_id AS `Note_updated_by_id`, `Note`.created_by_id AS `Note_created_by_id`,
`Note`.project_id AS `Note_project_id`
'''.replace('\n',' ')

def equals_or_like(shitbang, value):
	if '%' in value:
		return  "AND %s LIKE '%s'\n" % (shitbang, value)
	else:
		return  "AND %s = '%s'\n" % (shitbang, value)




def find_notes_old(widget, filters=None, columns=COLUMNS, scoped_session=False,
                   print_=False, cheap_editorial_hack=False, add_project=False,
                   *args, **kwargs):
	"""
	The main function used by Qshot's gui to find notes.
	Unlike most other find functionality in Qshot's api, this builds a custom
	query (without SqlAlchemy), instead of using api.QuerySet.
	"""
	filters = filters or {}
	if widget and not filters:
		filters = widget.get_filters('load')
	if not widget: # 2016-01-14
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

	id_search = None
	if filters['text_search'] and all([x.isdigit() for x in filters['text_search']]):
		id_search = int(filters['text_search'])
		filters.update({'active_projects':False, 'text_search':'',
		                'sent':False, 'all':False, 'tasks':False})

	query_select = 'SELECT %s\n' % columns

	# If filters['tasks'] is True, we'll be getting all notes where connected task
	# is assigned to current user. That is so that people can see notes on any task
	# that is assigned to them, not just those that are adressed to them.
	# This is gonna be real hard if we start cc'ing tasks
	if filters['sent'] or filters['all']:
		filters['tasks'] = False
	if not filters['tasks']:
		query_select += 'FROM Note\n'
	else:
		query_select += 'FROM Task\n'
		query_select += 'INNER JOIN x_Note_Task AS x_Note_Task_1 ON Task.id = x_Note_Task_1.Task_id\n'
		query_select += 'INNER JOIN Note ON Note.id = x_Note_Task_1.Note_id\n'

	query_select += 'LEFT OUTER JOIN Reply AS Reply_1 ON Note.id = Reply_1.note_id\n'

	if filters['active_projects'] or qshot._LOCATION=='animando':
		query_select += 'LEFT OUTER JOIN Project AS Project_1 ON Project_1.id = Note.project_id\n'


	if id_search:
		query = query_select + ' WHERE Note.id = %s ' % id_search
	else:
		query = query_select + 'WHERE `Note`.retired = 0\n'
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
			query += "\tAND Task.usernames='%s' AND Task.status NOT IN ('fin','omt','wtg')\n" % user

		if filters['link_code']:
			query += equals_or_like('Note.link_code', filters['link_code'])

		if filters['subject']:
			query += "\tAND (Note.subject LIKE '%{0}%' OR Note.content LIKE '%{0}%')\n".format(filters['subject'])

		if filters['step']:
			query += equals_or_like('Note.step', filters['step'])

		if filters['project']:
			if isinstance(filters['project'], basestring):
				query += equals_or_like('Note.projectname', filters['project'])
			elif isinstance(filters['project'], (int,long)):
				query += 'AND Note.project_id=%i\n' % filters['project']
			else:
				query += 'AND Note.project_id=%i\n' % filters['project']['id']

		if filters['type'] == 'info':
			query += "\tAND Note.type IN ('info','comment')\n"
		elif filters['type'] not in ('', 'all', None):
			query += "\tAND Note.type='%s'\n" % filters['type']

		if not filters['closed']:
			query += '\tAND (Note.closed = 0 OR Note.closed IS NULL)\n'

		if filters['active_projects']:
			if user=='Jo':
				query += "\tAND (Project_1.status = 'active' OR Project_1.id IN (98,943))\n"
			else:
				query += "\tAND Project_1.status = 'active'\n"

	if qshot._LOCATION == 'animando':
		query += "\tAND Project_1.tag_str = 'animando'\n"

	if filters['text_search']:
		import qshot.api.shot as api_shot
		text = filters['text_search'].replace('*','%')
		try:
			text = api_shot.shot_searchstring(text)
		except:
			pass
		query += ("\tAND (Note.subject LIKE '%{text}%' "
		          " OR Note.content LIKE '%{text}%'"
		          " OR Note.projectname LIKE '%{text}%'"
		          " OR Note.author LIKE '%{text}%'"
		          " OR Reply_1.content LIKE '%{text}%')\n").format(text=text)

	query += 'GROUP BY Note.id'
	query = query.replace('\n\n','\n')

	if not scoped_session:
		LOG(query)
	if print_:
		#import qshot.sql.helpers as sqh
		#sqh.print_query(query)
		print(query)
	tm = time.time()
	#result = _do_query(widget, query, scoped_session)
	result = sqh.execute(query, scoped_session=scoped_session)
	for rec in result:
		for k,v in rec.items():
			rec[k.replace('Note_','')] = rec.pop(k)
		rec['entity_type'] = 'Note'
	# --------------------------------------------------------------------------
	if qshot.LoggedInUser._USERNAME.lower() in ('kristian.w', 'carl', 'wangen',
	                                            'kristian.wangen')\
	   and filters['tasks']:
		result = _editorial_query_hack(columns, filters, widget, scoped_session, result)
	# --------------------------------------------------------------------------

	if add_project:
		from qshot.api.cache import ProjectCache
		projects = ProjectCache()
		for x in result:
			if x['project_id']:
				try:
					x['project'] = projects.get_project(x['project_id'])
				except Exception as err:
					warnings.warn('injectg project in note error: '+repr(err))
	#if not scoped_session and not result and filters['project']=='solan':
	return result

def _editorial_query_hack(columns, filters, widget, scoped_session, result):
	args = {'columns':columns, 'join_project':'','project_filter':'','closed':''}
	if filters['active_projects']:
		args['join_project'] = ('LEFT OUTER JOIN `Project` AS `Project_1`'
	                            ' ON `Project_1`.id = `Note`.project_id')
		args['project_filter'] = "AND Project_1.status = 'active'"
	if not filters['closed']:
		args['closed'] = 'AND (Note.closed = 0 OR Note.closed IS NULL)'
	custom_query = """
/* CUSTOM NOTE QUERY */
SELECT {columns}
FROM `Note`
LEFT OUTER JOIN `Reply` AS `Reply_1` ON `Note`.id = `Reply_1`.note_id
{join_project}
WHERE Note.step='editorial' {project_filter} {closed}
GROUP BY Note.id""".format(**args)
	extra_result = sqh.execute(custom_query, scoped_session=scoped_session)
	result_ids = [x['id'] for x in result]
	for extra in extra_result:
		if extra['id'] not in result_ids:
			result.append(extra)
##	print('\n' + custom_query)
	return result

##def _do_query(widget, query_string, scoped_session):
##	#print('_do_query()')
##	#print( query_string)
##	result = sqh.execute(query_string, scoped_session=scoped_session)
##
####	print('-'*80)
####	print( query)
####	print('filters:', filters)
####	print('Found %i notes in %s seconds' %  (len(result), round(time.time()-tm, 1)))
####	print('-'*80)
##
##	for rec in result:
##		for k,v in rec.items():
##			rec[k.replace('Note_','')] = rec.pop(k)
##		rec['entity_type'] = 'Note'
##	if widget:
##		if result:
##			widget.GRID._afterLoad(result, caller='NooNONONONON.load')
##		else:
##			widget.GRID.CONTROLLER.clear()
##	return result

##	def __init__(widget, *args, **kwargs):
##		super(Page, widget).__init__(*args, **kwargs)
##	def load(widget, *args, **kwargs):
##		super(Page, widget).load(*args, **kwargs)
##	def build(widget, *args, **kwargs):
##		super(Page, widget).build(*args, **kwargs)



def get_user_note_count(mark_as_read=False):
	notes = find_notes_old(None,
	                    {'active_projects': True,
	                     'author': False,
	                     'all': False,
	                     'tasks': True,
	                     'closed': False,
	                     'type': 'all',
	                     'text_search': u''},
	                    scoped_session=True,
	                    cheap_editorial_hack=True)
	user = qshot.LoggedInUser
	note_ids = map(int, [n['id'] for n in notes])

	query = "SELECT id, _read_notes, code FROM User WHERE shortname='%s'" % user._USERNAME
	user_record = sqh.execute(query,
		                      print_query=print_calls['startup'],
		                      caller='get_user_note_count',
		                      scoped_session=True)
	if not user_record: # OmniPaln set user bug
		return [], []

##	if not user_record:
##		return [],[]

	if mark_as_read:
		value = str(note_ids)
		#id = user_record[0]['id']
		id = user._USERNAME
		stm_user_readnotes = ( "UPDATE User SET _read_notes = '{value}' WHERE shortname='{id}'".format(**locals()))
		FAEN = sqh.execute(stm_user_readnotes, scoped_session=True)

		updated_data = sqh.execute(
		    "SELECT id, _read_notes, code FROM User WHERE shortname='%s'" % user._USERNAME,
		    scoped_session=True)
		updated_data = eval(updated_data[0]['_read_notes'])

		user_note_count = get_user_note_count()
		return now_what_the_fuck

	previous_read = user_record[0]['_read_notes']

	try:
		if previous_read:
			previous_read = eval(previous_read)
			new_notes = [n for n in notes if n['id'] not in previous_read]
		else:
			new_notes = note_ids
	except:
		new_notes = []

	return notes, new_notes


if __name__=='__main__':
	qshot.LoggedInUser.set_user('carl')
	count = get_user_note_count()
	notes = load(None, id=14785)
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