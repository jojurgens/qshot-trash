from __future__ import print_function
import warnings
import textwrap

import qshot
import qshot.api.shot as api_shot
import qshot.sql.helpers as sqh

from qshot.config.debug2 import PRINT_CALLS
from qshot import loggers as loggers
from qshot.qsix import basestring
from qshot.qsix import long
from qshot.qsix import map2
LOG = loggers.getLogger(__name__)

"""
SLIGHT MISMATCH

SELECT COUNT(Note.id)
FROM Note
LEFT OUTER JOIN Reply AS Reply_1 ON Note.id = Reply_1.note_id
LEFT OUTER JOIN Project AS Project_1 ON Project_1.id = Note.project_id
WHERE Note.retired = 0
	AND (Note.subject LIKE '%rune%' OR Note.content LIKE '%rune%' OR Note.projectname LIKE '%rune%' OR Note.author LIKE '%rune%' OR Reply_1.content LIKE '%rune%')

GROUP BY Note.id

SELECT COUNT(Reply_1.id) AS reply_count, Note.id AS Note_id, Note.code AS Note_code, Note.created_by_str AS Note_created_by_str, Note.updated_by_str AS Note_updated_by_str, Note.created_at AS Note_created_at, Note.updated_at AS Note_updated_at, Note.retired AS Note_retired, Note.projectname AS Note_projectname, Note.author AS Note_author, Note.status AS Note_status, Note.closed_by AS Note_closed_by, Note.closed AS Note_closed, Note.type AS Note_type, Note.linked_entity_type AS Note_linked_entity_type, Note.link_code AS Note_link_code, Note.step AS Note_step, Note.subject AS Note_subject, Note.content AS Note_content, Note.attachment AS Note_attachment, Note.updated_by_id AS Note_updated_by_id, Note.created_by_id AS Note_created_by_id, Note.project_id AS Note_project_id  FROM Note
LEFT OUTER JOIN Reply AS Reply_1 ON Note.id = Reply_1.note_id
LEFT OUTER JOIN Project AS Project_1 ON Project_1.id = Note.project_id
WHERE Note.retired = 0
	AND (Note.subject LIKE '%rune%' OR Note.content LIKE '%rune%' OR Note.projectname LIKE '%rune%' OR Note.author LIKE '%rune%' OR Reply_1.content LIKE '%rune%')
GROUP BY Note.id
"""

COLUMNS = '''COUNT(Reply_1.id) AS reply_count, Note.id AS Note_id, Note._thumbnail AS Note__thumbnail, Note.code AS Note_code,
Note.created_by_str AS Note_created_by_str, Note.updated_by_str AS Note_updated_by_str, Note.created_at AS Note_created_at,
Note.updated_at AS Note_updated_at, Note.retired AS Note_retired, Note.projectname AS Note_projectname,
Note.author AS Note_author, Note.status AS Note_status, Note.closed AS Note_closed, Note.closed_by AS Note_closed_by, Note.type AS Note_type,
Note.linked_entity_type AS Note_linked_entity_type, Note.link_code AS Note_link_code, Note.step AS Note_step,
Note.subject AS Note_subject, Note.content AS Note_content, Note.attachment AS Note_attachment,
Note.updated_by_id AS Note_updated_by_id, Note.created_by_id AS Note_created_by_id,
Note.project_id AS Note_project_id
'''.replace('\n',' ')

DEFAULT_FILTERS = {
	'active_projects': True,
	'all': False,
	'author': '',
	'closed': False,
	'link_code': '',
	'project': None,
	'sent': False,
	'step': '',
	'subject': '',
	'tasks': True,
	'text_search': '',
	'type': 'all',
	'note_created_enable': False
}

# Look, Mommy: This is how I want it to work
"""
x ={'path': 'Note.tasks.Task',
    'conditions': [
        ['users', 'contain', [{'id': 836,'name': u'Borja Veganzones'}]],
        ['status', 'is_not', ['wtg', 'fin', 'omt']],
        ['step', 'is', 'anim'],
        ['projectname', 'is', 'kutoppen'],
        ['link_type', 'is', 'Shot']],
    'operator': 'all'
    }
"""
def equals_or_like(shitbang, value):
	if '%' in value:
		return  "AND %s LIKE '%s'\n" % (shitbang, value)
	else:
		return  "AND %s = '%s'\n" % (shitbang, value)


def find_notes(filters=None, columns=COLUMNS, scoped_session=False, user=None,
                print_=False, cheap_editorial_hack=False, add_project=True,
                *args, **kwargs):
	"""
	The main function used by Qshot's gui to find notes.
	Unlike most other find functionality in Qshot's api, this builds a custom
	query (without SqlAlchemy), instead of using api.QuerySet.
	"""
	if args or kwargs:
		qshot.RAISE_HELL('args or kwargs')
	if not filters:
		filters = DEFAULT_FILTERS
	filters = filters.copy()

	for k in ['active_projects', 'project', 'all', 'tasks', 'closed', 'text_search',
	          'step', 'author', 'type', 'link_code', 'subject', 'sent', 'id']:
		if k not in filters:
			filters[k] = None

		if isinstance(filters[k], basestring) and '*' in filters[k]:
			filters[k] = filters[k].replace('*','%')

	if user:
		user = user if isinstance(user, basestring) else user['shortname']
	else:
		user = user or qshot.LoggedInUser.name

	if not scoped_session:
		LOG.debug('LOAD NOTES (vanilla sql)')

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

	if filters['active_projects']:
		query_select += 'LEFT OUTER JOIN Project AS Project_1 ON Project_1.id = Note.project_id\n'

	if id_search:
		query = query_select + ' WHERE Note.id = %s ' % id_search
	else:
		query = query_select + 'WHERE Note.retired = 0\n'
		if filters['id']:
			if isinstance(filters['id'], (list, tuple)):
				query += ' AND Note.id IN (%s) ' % ','.join(map2(str, filters['id']))
			else:
				query += ' AND Note.id = %s ' % filters['id']

		#if not filters['all']:
			#if filters['author'] and filters['tasks']:
			#	query += "AND ((Task.usernames='%s' AND Task.status NOT IN ('fin','omt','wtg')) OR Note.author='%s')\n" % (user,user)

		if filters['sent']:
			#query += "AND Note.author='%s')\n" % user
			query += equals_or_like('Note.author', user)
		elif filters['author']:
			query += equals_or_like('Note.author', filters['author'])

		elif filters['tasks']:
			query += (
				"\tAND Task.usernames='%s'"
				" AND Task.status NOT IN ('fin','omt','wtg')\n"
				% user
			)

		if filters['link_code']:
			shotname = api_shot.shot_searchstring(filters['link_code'])
			if shotname:
				filters['link_code'] = shotname.replace('*','%')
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
			query += "\tAND Project_1.status = 'active'\n"

	if filters['text_search']:
		query += _text_search(filters['text_search'])

	if filters['note_created_enable']:
		notedate = filters['note_created'].strftime('%Y-%m-%d')
		when = filters['note_created_when'].lower()
		if when=='on':
			query += (" AND Note.created_at > '{0} 00:00:00'"
			          " AND Note.created_at < '{0} 23:59:59'"
			          ).format(notedate)
		elif when=='before':
			query += (" AND Note.created_at < '{0} 00:00:00'").format(notedate)
		else:
			query += (" AND Note.created_at > '{0} 00:00:00'").format(notedate)
		query += '\n'

	query += 'GROUP BY Note.id'
	query = query.replace('\n\n','\n')

	if not scoped_session:
		LOG.debug('find notes query: "%s"' % textwrap.dedent(query).split('WHERE')[-1].replace('\n', ' '))
	if print_:
		print(query)

	result = sqh._sq_exe(query, scoped_session=scoped_session)


##	print('-'*80)
##	print('\n%s\n' % query)
##	print('filters:', filters)
##	print('Found %i notes in %s seconds' %  (len(result), round(time.time()-tm, 1)))
##	print('-'*80)

	result = _editorial_query_hack(filters, columns, scoped_session, result)
	# --------------------------------------------------------------------------

	# Rename columns, so that it's 'id', not 'Note_id'
	for rec in result:
		for k, v in rec.copy().items():
			rec[k.replace('Note_','')] = rec.pop(k)
		rec['entity_type'] = 'Note'

	if add_project:
		from qshot.api.cache import ProjectCache
		for x in result:
			project_id = x.get('project_id', x.get('Note_project_id'))
			if project_id:
				try:
					x['project'] = ProjectCache.get(project_id)
				except Exception as err:
					warnings.warn('injecting project in note error: '+repr(err))

	#if not scoped_session and not result and filters['project']=='solan':
	return result


# EXAMPLES:
"""
>>> filters
{'active_projects': True,
 'all': False,
 'author': '',
 'closed': True,
 'link_code': '',
 'note_created': datetime.date(2018, 12, 1),
 'note_created_enable': False,
 'note_created_when': 'On/After',
 'project': <ProjectEntity fullgass (1692)>,
 'sent': False,
 'step': '',
 'subject': '',
 'tasks': True,
 'text_search': '',
 'type': 'all'}
>>> print(query)
SELECT COUNT(Reply_1.id) AS reply_count, Note.id AS Note_id, Note._thumbnail AS Note__thumbnail, Note.code AS Note_code, Note.created_by_str AS Note_created_by_str, Note.updated_by_str AS Note_updated_by_str, Note.created_at AS Note_created_at, Note.updated_at AS Note_updated_at, Note.retired AS Note_retired, Note.projectname AS Note_projectname, Note.author AS Note_author, Note.status AS Note_status, Note.closed AS Note_closed, Note.closed_by AS Note_closed_by, Note.type AS Note_type, Note.linked_entity_type AS Note_linked_entity_type, Note.link_code AS Note_link_code, Note.step AS Note_step, Note.subject AS Note_subject, Note.content AS Note_content, Note.attachment AS Note_attachment, Note.updated_by_id AS Note_updated_by_id, Note.created_by_id AS Note_created_by_id, Note.project_id AS Note_project_id
FROM Task
INNER JOIN x_Note_Task AS x_Note_Task_1 ON Task.id = x_Note_Task_1.Task_id
INNER JOIN Note ON Note.id = x_Note_Task_1.Note_id
LEFT OUTER JOIN Reply AS Reply_1 ON Note.id = Reply_1.note_id
LEFT OUTER JOIN Project AS Project_1 ON Project_1.id = Note.project_id
WHERE Note.retired = 0
	AND Task.usernames='Jo' AND Task.status NOT IN ('fin','omt','wtg')
AND Note.project_id=1692
	AND Project_1.status = 'active'
GROUP BY Note.id


**********************************************************************************************




"""

if False:
	from sqlalchemy.orm import aliased
	from sqlalchemy import func, and_, or_, not_
	from qshot.sql.model import *
	task_alias = aliased(Task)
	reply_alias = aliased(Reply)
	project_alias = aliased(Project)
	query = (
		Note.query(
			func.count(reply_alias.id).label('reply_count'),
			Note.id.label('Note_id'),
			Note._thumbnail.label('Note__thumbnail'),
			Note.code.label('Note_code'),
			Note.created_by_str.label('Note_created_by_str'),
			Note.updated_by_str.label('Note_updated_by_str'),
			Note.created_at.label('Note_created_at'),
			Note.updated_at.label('Note_updated_at'),
			Note.retired.label('Note_retired'),
			Note.projectname.label('Note_projectname'),
			Note.author.label('Note_author'),
			Note.status.label('Note_status'),
			Note.closed.label('Note_closed'),
			Note.closed_by.label('Note_closed_by'),
			Note.type.label('Note_type'),
			Note.linked_entity_type.label('Note_linked_entity_type'),
			Note.link_code.label('Note_link_code'),
			Note.step.label('Note_step'),
			Note.subject.label('Note_subject'),
			Note.content.label('Note_content'),
			Note.attachment.label('Note_attachment'),
			Note.updated_by_id.label('Note_updated_by_id'),
			Note.created_by_id.label('Note_created_by_id'),
			Note.project_id.label('Note_project_id'),
		)
		.select_from(task_alias)
		.join(Note, Note.id == task_alias.id)
		.outerjoin(reply_alias, Note.id == reply_alias.note_id)
		.outerjoin(project_alias, project_alias.id == Note.project_id)
		.filter(
			and_(
				Note.retired == 0,
				task_alias.usernames == 'Bjarmi',
				task_alias.status.notin_(['fin', 'omt', 'wtg']),
				or_(Note.closed == 0, Note.closed.is_(None)),
				project_alias.status == 'active',
			)
		)
		.group_by(Note.id)
)


def _text_search(text):
	text = text.replace('*','%')

	shotname = api_shot.shot_searchstring(text)
	if shotname:
		text = shotname
		querystr = ("\tAND (Note.subject LIKE '%{text}%' "
			      " OR Note.content LIKE '%{text}%'"
			      " OR Note.link_code LIKE '%{text}%'"
			      " OR Reply_1.content LIKE '%{text}%')\n").format(text=text)
	else:
		querystr = ("\tAND (Note.subject LIKE '%{text}%' "
			      " OR Note.content LIKE '%{text}%'"
			      " OR Note.projectname LIKE '%{text}%'"
			      " OR Note.author LIKE '%{text}%'"
			      " OR Reply_1.content LIKE '%{text}%')\n").format(text=text)
	return querystr.replace('*','%').replace('%%','%')


def _editorial_query_hack(filters, columns, scoped_session, result):
	if not (qshot.LoggedInUser._USERNAME.lower() in ('kristian.w', 'carl', 'wangen',
	                                                 'kristian.wangen')
	        and filters['tasks']
	        and not any([filters[k] for k in ['link_code',
	                                          'step',
	                                          'subject',
	                                          'author',
	                                          'text_search',
	                                          'project',
	                                          'sent']] )):
		return result

	args = {'columns':columns, 'join_project':'','project_filter':'','closed':''}
	if filters['active_projects']:
		args['join_project'] = ('LEFT OUTER JOIN Project AS Project_1'
	                            ' ON Project_1.id = Note.project_id')
		args['project_filter'] = "AND Project_1.status = 'active'"
	if not filters['closed']:
		args['closed'] = 'AND (Note.closed = 0 OR Note.closed IS NULL)'
	custom_query = """
/* CUSTOM NOTE QUERY */
SELECT {columns}
FROM Note
LEFT OUTER JOIN Reply AS Reply_1 ON Note.id = Reply_1.note_id
{join_project}
WHERE Note.step='editorial' {project_filter} {closed}
GROUP BY Note.id""".format(**args)
	extra_result = sqh._sq_exe(custom_query, scoped_session=scoped_session)
	result_ids = [x['Note_id'] for x in result]
	for extra in extra_result:
		if extra['Note_id'] not in result_ids:
			result.append(extra)
	return result


def get_user_note_count(mark_as_read=False):
	notes = find_notes({'active_projects': True,
	                     'author': False,
	                     'all': False,
	                     'tasks': True,
	                     'closed': False,
	                     'type': 'all',
	                     'text_search': u'',
	                     'note_created_enable': False},
	                    scoped_session=True,
	                    cheap_editorial_hack=True)
	user = qshot.LoggedInUser
	note_ids = map2(int, [n['id'] for n in notes])

	query = "SELECT id, _read_notes, code FROM User WHERE shortname='%s'" % user._USERNAME
	user_record = sqh._sq_exe(query,
		                      print_query=PRINT_CALLS['startup'],
		                      caller='get_user_note_count',
		                      scoped_session=True)
	if not user_record: # OmniPaln set user bug
		return [], []

	if mark_as_read:
		value = str(note_ids)
		#id = user_record[0]['id']
		id = user._USERNAME
		stm_user_readnotes = ( "UPDATE User SET _read_notes = '{value}' WHERE shortname='{id}'".format(**locals()))
		FAEN = sqh._sq_exe(stm_user_readnotes, scoped_session=True)

		updated_data = sqh._sq_exe(
		    "SELECT id, _read_notes, code FROM User WHERE shortname='%s'" % user._USERNAME,
		    scoped_session=True)
		updated_data = sqh.json_decode(updated_data[0]['_read_notes'], force_json=True)

		user_note_count = get_user_note_count()
		return now_what_the_fuck

	previous_read = sqh.json_decode(user_record[0]['_read_notes'], force_json=True)

	try:
		if previous_read:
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