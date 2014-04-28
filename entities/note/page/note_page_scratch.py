import qshot
import qshot.sql.helpers as sqh

from qshot.loggers import get_logname, register_logger
_logger = register_logger(get_logname(__file__))
LOG = _logger.debug

COLUMNS = '''COUNT(Reply_1.id) AS reply_count, `Note`.id AS `Note_id`, `Note`.code AS `Note_code`,
`Note`.created_by_str AS `Note_created_by_str`, `Note`.updated_by_str AS `Note_updated_by_str`, `Note`.created_at AS `Note_created_at`,
`Note`.updated_at AS `Note_updated_at`, `Note`.retired AS `Note_retired`, `Note`.projectname AS `Note_projectname`,
`Note`.author AS `Note_author`, `Note`.status AS `Note_status`, `Note`.closed AS `Note_closed`, `Note`.type AS `Note_type`,
`Note`.linked_entity_type AS `Note_linked_entity_type`, `Note`.link_code AS `Note_link_code`, `Note`.step AS `Note_step`,
`Note`.subject AS `Note_subject`, `Note`.content AS `Note_content`, `Note`.attachment AS `Note_attachment`,
`Note`.updated_by_id AS `Note_updated_by_id`, `Note`.created_by_id AS `Note_created_by_id`, `Note`.project_id AS `Note_project_id`
'''.replace('\n',' ')

def load(self):
	LOG('LOAD VERSIONS (vanilla sql)')
	filters = self.get_filters()
	user = qshot.LoggedInUser.name

	if not filters['tasks']:
		query = 'SELECT %s From Note\n' % COLUMNS
	else:
		query = 'SELECT %s FROM `Task`\n' % COLUMNS

	if filters['tasks']:
		query += 'INNER JOIN `x_Note_Task` AS `x_Note_Task_1` ON `Task`.id = `x_Note_Task_1`.`Task_id`\n'
		query += 'INNER JOIN `Note` ON `Note`.id = `x_Note_Task_1`.`Note_id`\n'

	query += 'LEFT OUTER JOIN `Reply` AS `Reply_1` ON `Note`.id = `Reply_1`.note_id\n'

	if filters['active_projects']:
		query += 'LEFT OUTER JOIN `Project` AS `Project_1` ON `Project_1`.id = `Note`.project_id\n'

	query += 'WHERE (`Note`.retired = 0  OR `Note`.retired IS NULL)\n'

	if filters['author'] and filters['tasks']:
		query += "AND ((`task`.usernames='%s' AND Task.status NOT IN ('fin','omt','wtg')) OR Note.author='%s')\n" % (user,user)
	elif filters['author']:
		query += "AND Note.author='%s'\n" % user
	elif filters['tasks']:
		query += "AND `task`.usernames='%s' AND Task.status NOT IN ('fin','omt','wtg')\n" % user

	if not filters['closed']:
		query += 'AND (Note.closed = 0 OR Note.closed IS NULL)\n'

	if filters['active_projects']:
		query += "AND Project_1.status = 'active'\n"

	if filters['text_search']:
		import qshot.sql._find.fancy_find as fancy_find
		text = filters['text_search'].replace('*','%')
		text = fancy_find.expand_shotname(text)

		query += ("AND (Note.subject LIKE '%{text}%' "
		          "OR Note.content LIKE '%{text}%' "
		          "OR Reply_1.content LIKE '%{text}%') ").format(text=text)


	query += 'GROUP BY Note.id'
	LOG(query)

	result = sqh.execute(query)

	print '-'*80
	print query
	print 'filters:', filters
	print 'result: %i notes' %  len(result)
	print '-'*80

	for rec in result:
		for k,v in rec.items():
			rec[k.replace('Note_','')] = rec.pop(k)
	self.GRID._on_data_loaded(result)

##	def __init__(self, *args, **kwargs):
##		super(Page, self).__init__(*args, **kwargs)
##	def load(self, *args, **kwargs):
##		super(Page, self).load(*args, **kwargs)
##	def build(self, *args, **kwargs):
##		super(Page, self).build(*args, **kwargs)