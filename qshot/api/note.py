# -*- coding: utf-8-*-
__all__ = ['create_note', 'set_step', 'attach_image', 'modify_attachments',
           'find_notes_by_linked_entity']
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
_log = base.register_logger(base.get_logname(__file__))


def create_note(
        subject        = '',
        content        = '',
    	author         = '',
        #written_by     = '',
        #data           = None,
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
        #movies         = None,
        assetfiles     = None,
        tasks          = None,

        ticket         = False,

        auto_create_tasks = False, # project, shot, asset, task
        commit = True,
        **swallow):
	'''
	:param str subject: Required.
	:param str content:
	:param str author:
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

	_log.info('create NOTE')

	if assets and shots:
		raise qshot.SchemaError(u'cannot link to assets and shots at the same time')
	# todo: if passing step AND tasks: check that step and task.step match

	if not subject and not content:
		raise qshot.ArgumentError('Subject and content fields are empty')

	# The following will be handled by update_note(), which is called at the end
	# of this function, so just store it in a dict
	d = dict(subject=subject, content=content, author=author, status=status,
	         closed=closed, type=type, step=step)
	del(subject, content, author, status, closed, type, step)

	# Set the note's code automatically to a sanitized version of the subject or
	# content text
	code = d['subject'] and h.str_safe(d['subject']) or h.str_safe(d['content'])
	code = code[:255]

	# Get database records for passed entities
	project = base.resolve_entity('Project', project)
	tasks   = base.resolve_entities('Task',  tasks, project)

	linked = dict(
	    assets     = base.resolve_entities('Asset',     assets,     project),
	    sequences  = base.resolve_entities('Sequence',  sequences,  project),
	    shots      = base.resolve_entities('Shot',      shots,      project),
	    takes      = base.resolve_entities('Take',      takes,      project),
	    versions   = base.resolve_entities('Version',   versions,   project),
	    assetfiles = base.resolve_entities('Assetfile', assetfiles, project))
	del(assets, sequences, shots, takes, versions, assetfiles)


##	# Each shot may only have a single sticky note
##	if type=='sticky':
##		_check_sticky_count(assets, shots, tasks)

	# Assert that we're not linking the note to multiple entities of the same type.
	# This is in fact perfectly possible, but not supported in the gui yet, so we'll
	# forbid it for now
	for typ, entries in linked.items():
		if len(entries)>1:
			raise qshot.SchemaError(
			    'Notes can be only be linked to a single %s' % typ.lower()[:-1])

	# If note is assigned to a task, link it to the task's parent shot or asset as well.
	# TODO: This needs to be implemented for Sequences)
	# TODO: This should probably be a model validator
	if tasks and tasks[0].link_type!='stupid_tasknote_hack'\
	   and not linked['assets'] and not linked['shots']:
		# Try to figure out shot or asset based on what the task is linked to
		if len(tasks)==1:
			task_parent = tasks[0].entity
			if task_parent and task_parent.entity_type=='Shot':
				linked['shots'] = [task_parent]
			elif task_parent and task_parent.entity_type=='Asset':
				linked['assets'] = [task_parent]
			else:
				raise TypeError('Unable to resolve linked entity on task')

	if not ticket and not any([len(x) for x in linked.values()]):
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

	# Create the Note SqlAlchemy record
	NOTE = m.Note(code)

	if tasks and tasks[0].link_type=='stupid_tasknote_hack': # move this up
		NOTE.link_code = tasks[0]['code']
		NOTE.tasks = tasks

	elif not ticket:
		linked_entities = []
		for attr, entities in linked.items():
			if entities:
				if not hasattr(m.Note, attr):
					raise qshot.SchemaError('Note has no attribute %s' % attr)
				setattr(NOTE, attr, entities)
				linked_entities.extend(entities)

				# This may have been set by takes validator?
				if not NOTE.link_code:
					NOTE.link_code = ','.join([x.code for x in entities])
					x = sorted(set([x.entity_type for x in entities]))
					NOTE.linked_entity_type = ','.join(x)

				# SET PROJECT
				if project:
					NOTE.project = project
					if project != entities[0].project:
						raise Exception('project mismatch')
				else:
					if len(entities) != 1:
						raise ValueError(('Can only auto set project when Note is linked '
								          'to a single entity'))
					NOTE.project = entities[0].project
		del(attr, entities)

		# If tasks arent passed BUT step is, auto link to corresponding task.
		# There will be lots of issues with this once we start supporting
		# multiple tasks per step
		if all([x.entity_type in ('Shot', 'Asset') for x in linked_entities]):
			if not tasks and d['step']:
				NOTE.set_task_step(d['step'], auto_create_tasks)
				# Delete step from `d` dict that is passed to update_note() - just in case
				del(d['step'])

			elif tasks:
				NOTE.link_tasks_to_note(tasks)
				if all([t.step==tasks[0].step for t in tasks]):
					NOTE.step = tasks[0].step


	# Hacky support for versions. When a note is added to a version, also add the
	# parent shot, and the shot's task with corresponding step (if it exists)
	if linked['versions']:
		NOTE.shots = [x.shot for x in linked['versions']]
		NOTE.linked_entity_type = 'Shot' # eggghh
		NOTE.link_code = ','.join([x.code for x in linked['versions']])

		# Also link to matching task - only doing single version now
		version_step = linked['versions'][0].step
		if version_step == 'denoise':
			version_step = 'cleanup'
		if version_step == 'render':
			version_step = 'light'

		NOTE.set_task_step(version_step, auto_create_tasks)
		#version_tasks = linked['versions'][0].shot.tasks
		#NOTE.tasks = [x for x in version_tasks if x.step==version_step]

	update_note(NOTE, commit=False, **d)
	NOTE.add_to_session()
	if commit:
		NOTE.commit()

	return NOTE
create = create_note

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



def update_note(note, subject=qshot.NULL, content=qshot.NULL, author=qshot.NULL,
                status=qshot.NULL, closed=qshot.NULL, type=qshot.NULL, step=qshot.NULL,
                commit=True):

	d = dict(subject=subject, content=content, author=author, status=status,
	         closed=closed, type=type, step=step)
	del(subject, content, author, status, closed, type, step)

	note = base.resolve('Note', note)

	if isinstance(d['author'], m.User):
		# Man, this sucks - arent Note.author linked to users for real?
		d['author'] = d['author'].shortname

	for k,v in d.items():
		if v:
			if not hasattr(note, k):
				raise qshot.SchemaError(k)
			if v == qshot.NULL:
				continue
			if getattr(note, k) not in (None,''):
				raise Exception('value of %s already set huh bobo' % k)
			if v != qshot.NULL:
				##changes[k] = {'key': k 'old_value': getattr(note, k), 'new_value': v}
				setattr(note, k, v)
	if commit:
		note.commit()



def __check_sticky_count(assets, shots, tasks, error_callback=None):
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
	import qshot._config.step
	m.Note._CHECK_NOTEWIDGET_BUG = True
	if not isinstance(notes, (list, tuple)):
		notes = [notes]
	notes = base.resolve('Note', notes)
	if step:
		if isinstance(step, basestring):
			pass
		elif isinstance(step, qshot._config.step.Step):
			step = step.code
		elif isinstance(step, dict):
			step = step['code']
		else:
			del(m.Note._CHECK_NOTEWIDGET_BUG)
			raise TypeError('step is instance of %s' % str(type(step)).split("'")[1])
	for note in notes:
		if note.subject in ('anim','light','comp',):
			raise Exception('step')
		if note.step != step:
			note.set_task_step(step)
	if commit:
		note.commit()
	del(m.Note._CHECK_NOTEWIDGET_BUG)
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
		connection = connection or db.ConnectionWrapper()
		replies = connection.execute('SELECT * FROM Reply where note_id IN (%s)'\
		                             % ','.join(map(str,notedict.keys())),
		                             query_name = 'q::NoteList.fetch_replies')
		for rep in replies:
			note = notedict[rep['note_id']]
			rep['note'] = note
			note.setdefault('replies',[])
			note['replies'].append(rep)
		return self


def find_notes_by_linked_entity(link_type,
                                parent_entity,
                                extract=False,
                                caller='',
                                return_query=False,
                                force_include_notes = None):
	'''Helper function to find notes by the ProjectEntities or tasks that they're linked to'''
	# RELATIONAL QUERY #
	#LOG(str(locals()))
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

	# sqa relation query
	query = Note.query().join(table.notes)
	if force_include_notes:
		query = query.filter(m.or_(table.id==linked_id, Note.id.in_(force_include_notes)))
	else:
		query = query.filter(table.id==linked_id)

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

	connection = db.ConnectionWrapper()
	notes = connection.execute(query, entity_type='Note',
	                           query_name = 'q::find_notes_by_linked_entity')
	notes = NoteList(notes)

	# fetch replies linked to the notes we got. The Note panel needs this in order
	# to display the replies. We *could* fetch it on mouseclick, but it might be
	# useful for displaying new replies in gui etc
	notes.fetch_replies(connection)
	connection.close()
	return notes
# 2x:
"""
	query = Note.query().join(table.notes).filter(table.id==linked_id)
	if force_include_notes:
		query = query.filter(m.or_(table.id==linked_id, Note.id.in_(force_include_notes)))
	else:
		query = query.filter(table.id==linked_id)

	result = query.all()
	if return_query:
		return query
	elif extract:
		return [x.extract() for x in query.all()]
	else:
		return query.all()
"""




##	import imp, sys
##	import qshot
##	test = imp.load_module('test', *imp.find_module('api_note', [qshot.testdir]))
##	test._run()

if __name__=='__main__':
	create_note('piss', 'punk',
		   project = 'big_buck_bunny',
		   assets = ['rabbit'])