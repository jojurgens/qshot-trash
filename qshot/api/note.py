# -*- coding: utf-8-*-

__all__ = ['NoteList', 'attach_image', 'create', 'find_notes_by_linked_entity',
           'modify_attachments', 'set_step']

import sys
import qshot
import qshot.config as CONFIG
import qshot.sql.model as m
Note = m.Note
from qshot import Path
import qshot.lib.helpers as h

if qshot._API_ORGANIZE:
	from .. import db
	from .. import _base as base
else:
	import db
	import _base as base


LOG = base.register_logger(base.get_logname(__file__))
LOG.debug = LOG.debug


def create(
        subject        = '',
        content        = '',
    	author         = '',
        #written_by     = '',
        data           = None,
        status         = '',
        closed         = False,
        type           = '',
        step           = '',

        project        = None,
        assets         = None,
        sequences      = None,
        shots          = None,
        takes          = None,
        versions       = None,
        movies         = None,
        assetfiles     = None,
        tasks          = None,

        ticket         = False,

        auto_create_tasks = False, # project, shot, asset, task
        commit = True):
	'''
	:param str subject: Required.
	:param str content:
	:param str author:
	:param mixed data: Forgot what this is
	:param str status: Not implemented in gui. Should be restricted to list of status values
	:param bool closed:
	:param str step:
	:param str type: Required. *todo, sticky, comment* or *ticket*
	:param mixed project: Required if ``type`` isn't ticket. If not specified,
			              this will be taken from the passed shot, asset or task.
	:param mixed shot:
	:param mixed asset:
	:param mixed tasks: Only one task currently supported.
	:param bool ticket: True if Note is a ticket (none-entity Note).

	:param bool auto_create_tasks: Create task of given step on given entity
	                               if it doesn't already exist. Default ``False``.
	:param bool commit: Commit the new Note to the database right away.

	Notes *must* be linked to an entity (currently Shot, Asset or Task) *and* a project
	unless they're Ticket notes.

	Linked entities (project, shot or asset, tasks) may be passed as SqlAlchemy
	instance, hash dict, code or database id.
	'''

	LOG.info('create NOTE')
	if assets and shots:
		raise Exception(u'cannot link to åssets and shøts at the same time')

	# todo: if step AND tasks: check match
	args = locals().copy()

	if not subject and not content:
		raise ValueError('Subject and content fields are empty')

	code = subject and h.str_safe(subject) or h.str_safe(content)
	code = code[:255]
	LOG.debug("set code: '%s'"%code)


	links = []
	# get database records for passed entities (may be list of ints or dicts)
	project    = base.resolve_entity('Project', project)
	linked = dict(
	    assets     = base.resolve_entities('Asset', assets, project),
	    sequences  = base.resolve_entities('Sequence',  sequences, project),
	    shots      = base.resolve_entities('Shot',  shots, project),
	    takes      = base.resolve_entities('Take',  takes, project),
	    versions   = base.resolve_entities('Version', versions, project),
	    assetfiles = base.resolve_entities('Assetfile', assetfiles, project))
	del(assets, sequences, shots, takes, versions, assetfiles)
	tasks = base.resolve_entities('Task',  tasks, project)

	# Each shot may only have a single sticky note
	#if type=='sticky':
	#	_check_sticky_count(assets, shots, tasks)

	for typ, entries in linked.items():
		if len(entries)>1:
			raise qshot.SchemaError(
			    'Notes can be only be linked to one %s' % typ.lower()[:-1])

	# Set Shot or Asset based on what task is linked to
	# This should probably be a model validator
	if tasks and tasks[0].link_type!='stupid_tasknote_hack'\
	   and not linked['assets'] and not linked['shots']:
		# try to figure out shot or asset based on what the task is linked to
		if len(tasks)==1:
			task_parent = tasks[0].entity
			if task_parent and task_parent.entity_type=='Shot':
				linked['shots'] = [task_parent]
			elif task_parent and task_parent.entity_type=='Asset':
				linked['assets'] = [task_parent]
			else:
				raise TypeError('Unable to resolve linked entity on task')

	if not any([len(x) for x in linked.values()]):#, linked['assets'], sequences, linked['shots'], tasks]):
		raise qshot.SchemaError(u'Notes must be linked to an entity')

# todo: Which type of links to allow - eg both shot and asset
##	if sum([len(x) for x in linked.values()]) != 1:
##		raise qshot.SchemaError('Notes can only be linked to a single entity')

##	if linked['assets']:
##		linked = NOTE.linked['assets'] = linked['assets']
##		NOTE.linked_entity_type = 'Asset'
##		NOTE.link_code = ','.join([x.code for x in linked['assets']])
##	elif linked['shots']:
##		linked = NOTE.linked['shots'] = linked['shots']
##		NOTE.linked_entity_type = 'Shot'

	NOTE = m.Note(code=code)
	LINKS = []

	if tasks and tasks[0].link_type=='stupid_tasknote_hack':
		NOTE.link_code = tasks[0]['code']
		NOTE.tasks = tasks
	elif not ticket:
		for attr, entries in linked.items():
			if entries:
				if not hasattr(m.Note, attr):
					raise qshot.SchemaError('Note has no attribute %s' % attr)
				setattr(NOTE, attr, entries)

				# This may have been set by takes validator?
				if not NOTE.link_code:
					NOTE.link_code = ','.join([x.code for x in entries])
					NOTE.linked_entity_type = ','.join(sorted(set([x.entity_type for x in entries])))
				LINKS = entries

				# SET PROJECT
				if project:
					NOTE.project = project
					if project != entries[0].project:
						raise Exception('project mismatch')
				else:
					if len(entries) != 1:
						raise ValueError(('Can only auto set project when Note is linked '
								          'to a single entity'))
					NOTE.project = entries[0].project



##		if linked['assets']:
##			linked = NOTE.linked['assets'] = linked['assets']
##			#NOTE.linked_entity_type = 'Asset'
##			#NOTE.link_code = ','.join([x.code for x in linked['assets']])
##		elif linked['shots']:
##			linked = NOTE.linked['shots'] = linked['shots']
##			#NOTE.linked_entity_type = 'Shot'
##		else:
##			raise ValueError(u'Note must be linked to an asset or a shot')

##	#if not ticket:
##		NOTE.link_code = ','.join([x.code for x in linked])
##		NOTE.linked_entity_type = linked[0]['entity_type']

		# if tasks arent passed BUT step is, auto link to corresponding task
		# lots of issues here once we start supporting multiple tasks per step
		if all([x.entity_type in ('Shot', 'Asset') for x in LINKS]):
			if not tasks and step:
				NOTE.set_task_step(step, auto_create_tasks)
			elif tasks:
				if tasks[0]['projectname']=='solan': # oh but what the feck
					NOTE.tasks = tasks
					NOTE.step = step
				else:
					NOTE.link_tasks_to_note(tasks)
					if all([t.step==tasks[0].step for t in tasks]):
						NOTE.step = tasks[0].step

	if isinstance(author, m.User):
		NOTE.author = author.shortname # temphack

	for k,v in args.items():
		if v:
			if not hasattr(NOTE, k):
				continue
			if getattr(NOTE, k) not in (None,''):
				continue
			setattr(NOTE, k, v)

	NOTE.add_to_session()
	if commit:
		NOTE.commit()

	return NOTE


def _check_sticky_count(assets, shots, tasks, error_callback=None):
	if tasks:
		tasks = tasks[0].get_siblings()
	if tasks:
		entity_notes = tasks[0].notes
		if any([n.type=='sticky' for n in entity_notes]):
			raise Exception('Each task may only have a single sticky note')
	elif assets:
		entity_notes = assets[0].notes
		if any([n.type=='sticky' for n in entity_notes]):
			raise Exception('Each asset may only have a single sticky note')
	elif shots:
		entity_notes = assets[0].notes
		if any([n.type=='sticky' for n in entity_notes]):
			raise Exception('Each shot may only have a single sticky note')


def set_step(notes, step, commit=True):
	if not isinstance(notes, (list, tuple)):
		notes = [notes]
	notes = base.resolve('Note', notes)
	if step and not isinstance(step, basestring):
		step = step['code']
	for note in notes:
		if note.step != step:
			note.set_task_step(step)
	if commit:
		note.commit()
	return note


def attach_image(note, path):
	#if not filepath_unicode_check(self, path):
	#	return
	attachment = note.attachment or []
	if attachment:
		if isinstance(attachment, basestring):
			attachment = eval(attachment)

	for i, attach in enumerate(attachment):
		if Path(attach[0]['thumbnail_origin']).exists():
			if Path(path).same(attach[0]['thumbnail_origin']):
				print 'Image already added:',path

	try:
		thumb = _save_note_thumbnail(note, path)
		attachment.append([thumb])
		note.attachment = str(attachment)
	except Exception as err:
		note.content += 'ATTACH IMAGE FAILED: '+repr(err)
		note.commit()
		raise type(err), err, sys.exc_info()[2]
	note.commit()
	return thumb


def modify_attachments(note, attachment, delete=False, remove_annotations=False, commit=True):
	# This is called by NoteEditArea.delete_attachment(), remove_annotations()
	# Each Note may have multiple attachments. Each attachment is a list,
	# starting with the original, followd by each annotated version.

	if delete == remove_annotations:
		raise qshot.ArgumentError('delete and revert_annotation have the same value')

	note = base.resolve('Note', note)

	all_attachments = eval(note.attachment)
	delete_filename = Path(attachment[0]['thumbnail_path']).name
	to_keep = []
	to_remove = []
	for entry in all_attachments:
		if Path(entry[0]['thumbnail_path']).name == delete_filename:
			if delete:
				to_remove.append(entry)
			else:
				to_keep.append([entry[0]])
		else:
			to_keep.append(entry)

	if to_keep:
		note.attachment = str(to_keep)
	else:
		note.attachment = ''

	if commit:
		note.commit()
	return note


def _save_note_thumbnail(note, path): # bitch2
	# called by bug_report_scratch > api_note.attach_image
	import qshot.thumbnail_party as thumbnail
##	if not note.id:
##		import uuid
##		note.id = str(uuid.uuid1())#'%s-%s' % (datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S'), uuid.uuid1())[
##	thumb = thumbnail.create_note_thumbnail(None, 'Note', note['projectname'],
##	                                 note['id'], path,
##	                                 fit='none', fancy_return=True,
##	                                 save_to_database = False)
	thumb = thumbnail.create_note_thumbnail(note, path)

	# copy sourcefile
	# todo: handle cases where sourcefiles have same stem
	import qshot._shameful_hacks as shame
	source_copy = shame.copy_source_image_th25('Note',
	                                           note.project, note.id,
	                                           thumb['thumbnail_origin'])
	thumb['thumbnail_source'] = str(source_copy).replace('//','/')

	# hacky rename thumbnail - fix in thumbnail function
	thumbfile = Path(thumb['thumbnail_path'])
	sourcename = Path(thumb['thumbnail_source']).stem

	thumbfile_modified = thumbfile.modified()
	new_name = ('%s_%s.%s' % (sourcename, thumbfile_modified, thumbfile.ext[1:]))
	import qshot.lib.helpers as h
	new_name = h.str_safe(new_name)
	thumbfile_new_name = thumbfile.parent / new_name

	if thumbfile_new_name.exists():
		try:
			thumbfile_new_name.delete()
		except Exception as err:
			print err
	try:
		thumbfile.rename(thumbfile_new_name)
		thumb['thumbnail_path'] = thumbfile_new_name
	except Exception as err:
		print err
	return thumb


from UserList import UserList
class NoteList(UserList):
	"""Just trying out"""
	def __init__(self, data):
		super(NoteList, self).__init__(data)
		import datetime as dt
		self._object_created = dt.datetime.now()
		self.__DATA = self.data

	def fetch_replies(self, connection=None):
		if not self.data:
			return self
		notedict = dict((x['id'],x) for x in self.data)
		connection = connection or api.db.ConnectionWrapper()
		replies = connection.execute('SELECT * FROM Reply where note_id IN (%s)'\
		                             % ','.join(map(str,notedict.keys())),
		                             query_name = 'q::NoteList.fetch_replies')
		for rep in replies:
			note = notedict[rep['note_id']]
			rep['note'] = note
			note.setdefault('replies',[])
			note['replies'].append(rep)
		return self


def find_notes_by_linked_entity(link_type, parent_entity,
                                replies = True,
                                load_parent_entities = "NOT IMPLEMENTED",
                                caller='', return_query=False):
	import note as api_note
	'''Helper function to find notes by the ProjectEntities or tasks that they're linked to'''
	LOG.info(str(locals()))
	if link_type=='Cut':
		# Cut page displays Shot notes
		link_type = 'Shot'
	if link_type=='Note':
		return
	if isinstance(parent_entity, (int,long)):
		raise TypeError('parent_entity is int')

	if link_type == 'Task':
		# fottland request 2014-09-18
		link_type = parent_entity['linked_entity']['entity_type']
		linked_id = parent_entity['linked_entity']['id']
	else:
		if parent_entity['entity_type'] == 'Cut':
			# Cut page displays Shot notes
			linked_id = parent_entity['shot']['id']
		else:
			linked_id = parent_entity['id']

	table = m.TABLES[link_type]

##	if CONFIG.debug['joinload_entities_with_notes']:
##		query = Note.query(joinedload=('assets','shots','tasks'))\
##		                .join(table.notes)\
##		                .filter(table.id==linked_id)

	query = Note.query()\
	    .join(table.notes)\
	    .filter(table.id==linked_id)

	"""
	# Every derived table must have its own alias
	aNote = m.sq.orm.aliased(Note)
	aReply = m.sq.orm.aliased(m.Reply)
	query = aNote.query()\
	    .join(table.notes)\
	    .filter(table.id==linked_id)
	rquery = aReply.query().join(query).filter(aReply.note_id==aNote.id)
	m.sqh.print_query(rquery)
	rquery.all()
	if return_query:
		return query
	"""
	if return_query:
		return query

	connection = api.db.ConnectionWrapper()
	notes = connection.execute(query, entity_type='Note',
	                           query_name = 'q::find_notes_by_linked_entity')
	notes = NoteList(notes)

	# fetch replies linked to the notes we got. The Note panel needs this in order
	# to display the replies. We *could* fetch it on mouseclick, but it might be
	# useful for displaying new replies in gui etc
	notes.fetch_replies(connection)
	connection.close()
	return notes





##	import imp, sys
##	import qshot
##	test = imp.load_module('test', *imp.find_module('api_note', [qshot.testdir]))
##	test._run()
