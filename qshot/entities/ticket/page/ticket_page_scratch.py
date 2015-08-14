import time
import qshot
import qshot.sql.helpers as sqh
import qshot.sql.session as session

##tm = time.time()
##NOTE_SESSION = session.init(event_logging=False)
##print 'INIT NOTE SESSION:', round(time.time()-tm, 4)

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

COLUMNS = '''COUNT(Reply_1.id) AS reply_count, `Note`.id AS `Note_id`, `Note`.code AS `Note_code`,
`Note`.created_by_str AS `Note_created_by_str`, `Note`.updated_by_str AS `Note_updated_by_str`, `Note`.created_at AS `Note_created_at`,
`Note`.updated_at AS `Note_updated_at`, `Note`.retired AS `Note_retired`, `Note`.projectname AS `Note_projectname`,
`Note`.author AS `Note_author`, `Note`.status AS `Note_status`, `Note`.closed AS `Note_closed`, `Note`.type AS `Note_type`,
`Note`.linked_entity_type AS `Note_linked_entity_type`, `Note`.link_code AS `Note_link_code`, `Note`.step AS `Note_step`,
`Note`.subject AS `Note_subject`, `Note`.content AS `Note_content`, `Note`.attachment AS `Note_attachment`,
`Note`.priority AS Note_priority,
`Note`.updated_by_id AS `Note_updated_by_id`, `Note`.created_by_id AS `Note_created_by_id`, `Note`.project_id AS `Note_project_id`
'''.replace('\n',' ')

def load(self, filters=None, columns=COLUMNS, scoped_session=False,
         print_=False, force=None, **swallow):
	LOG('LOAD VERSIONS (vanilla sql)')
	filters = filters or self.PAGEDADDY.sidebar.getSidebarFilters('load')
	#filters = {'author':None, 'all':False, 'closed':False, 'text_search':''}
	user = qshot.LoggedInUser.name

	if filters['author'] or filters['all']:
		filters['tasks'] = False

	#if not filters['tasks']:
	query = 'SELECT %s From Note\n' % columns
##	else:
##		query = 'SELECT %s FROM `Task`\n' % columns

##	if filters['tasks']:
##		query += 'INNER JOIN `x_Note_Task` AS `x_Note_Task_1` ON `Task`.id = `x_Note_Task_1`.`Task_id`\n'
##		query += 'INNER JOIN `Note` ON `Note`.id = `x_Note_Task_1`.`Note_id`\n'

	query += 'LEFT OUTER JOIN `Reply` AS `Reply_1` ON `Note`.id = `Reply_1`.note_id\n'

##	if filters['active_projects']:
##		query += 'LEFT OUTER JOIN `Project` AS `Project_1` ON `Project_1`.id = `Note`.project_id\n'

	query += 'WHERE `Note`.retired = 0\n'

	#if not filters['all']:
		#if filters['author'] and filters['tasks']:
		#	query += "AND ((`task`.usernames='%s' AND Task.status NOT IN ('fin','omt','wtg')) OR Note.author='%s')\n" % (user,user)
	if filters['author']:
		query += "AND Note.author='%s'\n" % user
##	elif filters['tasks']:
##		query += "AND `task`.usernames='%s' AND Task.status NOT IN ('fin','omt','wtg')\n" % user

	if not filters['closed']:
		query += 'AND (Note.closed = 0 OR Note.closed IS NULL)\n'

##	if filters['active_projects']:
##		query += "AND Project_1.status = 'active'\n"

	if filters['text_search']:
		import qshot.api.scratch as api_scratch
		text = filters['text_search'].replace('*','%')
		try:
			text = api_scratch.expand_shotname(text)
		except:
			pass

		query += ("AND (Note.subject LIKE '%{text}%' "
		          "OR Note.content LIKE '%{text}%' "
		          "OR Reply_1.content LIKE '%{text}%') ").format(text=text)

	query += "AND Note.type='bug' "

	if force:
		query += ' OR Note.id IN (%s)' % ', '.join(map(str, force))


	query += 'GROUP BY Note.id'
	LOG(query)
	if print_:
		#import qshot.sql.helpers as sqh
		#sqh.print_query(query)
		print query

	tm = time.time()
	result = sqh.execute(query, scoped_session=scoped_session)

##	print '-'*80
##	print query
##	print 'filters:', filters
##	print 'Found %i notes in %s seconds' %  (len(result), round(time.time()-tm, 1))
##	print '-'*80

	for rec in result:
		for k,v in rec.items():
			rec[k.replace('Note_','')] = rec.pop(k)
		rec['entity_type'] = 'Note'
		rec['_thumbnail'] = None
	self.PAGEDADDY.GRID._on_data_loaded(result)
	return result
##	def __init__(self, *args, **kwargs):
##		super(Page, self).__init__(*args, **kwargs)
##	def load(self, *args, **kwargs):
##		super(Page, self).load(*args, **kwargs)
##	def build(self, *args, **kwargs):
##		super(Page, self).build(*args, **kwargs)



def get_note_count(mark_as_read=False):
	notes = load(None,
				 {'active_projects': True,
	              'author': False,
	              'all': False,
	              'tasks': True,
	              'closed': False,
	              'text_search': u''},
	             scoped_session=True)
	user = qshot.LoggedInUser
	note_ids = map(int, [n['id'] for n in notes])

	user_record = sqh.execute(
	    "SELECT id, _read_notes, code FROM User WHERE shortname='%s'" % user._USERNAME,
	    scoped_session=True)
	if not user_record: # OmniPaln set user bug
		return 0,0

##	if not user_record:
##		return [],[]

	if mark_as_read:
		value = str(note_ids)
		#id = user_record[0]['id']
		id = user._USERNAME
		print "UPDATE User SET _read_notes = '{value}' WHERE  shortname='{id}'".format(**locals())
		FAEN = sqh.execute(
		    "UPDATE User SET _read_notes = '{value}' WHERE shortname='{id}'".format(**locals()),
		    scoped_session=True)
		updated_data = sqh.execute(
		    "SELECT id, _read_notes, code FROM User WHERE shortname='%s'" % user._USERNAME,
		    scoped_session=True)
		updated_data = eval(updated_data[0]['_read_notes'])

		#import qshot.sql.model as m
		#USR = m.User.find_one(m.User.id==user_record['id'])
		now_what_the_fuck = get_note_count()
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
	qshot.LoggedInUser.set_user('raymond')
	count = get_note_count()
	notes = load(None,
				 {'active_projects': True,
	              'author': False,
	              'tasks': True,
	              'closed': False,
	              'all': False,
	              'text_search': u''},
	             print_=True)
	notes
##
##	notes = load(None,
##				 {'active_projects': True,
##	              'author': False,
##	              'tasks': True,
##	              'closed': False,
##	              'text_search': u''})
##	notes