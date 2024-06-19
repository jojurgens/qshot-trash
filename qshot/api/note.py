# -*- coding: utf-8-*-
from __future__ import print_function, absolute_import, division
from qshot.qsix import basestring, long, unicode, map2

__all__ = ['create_note', 'set_step', 'attach_image', 'save_annotated_image',
           'remove_annotated_image', 'find_notes_by_linked_entity']
import os, time
from sqlalchemy import or_
import qshot

import qshot.sql.model as m
from qshot import Path
import qshot.lib.helpers as h
import qshot.sql.helpers as sqh
from qshot import loggers
_log = loggers.getLogger(__name__)

from . import db
from . import _base as base
from .update import _set_record_value


def create(subject        = '',
		   content        = '',
		   author         = '',
		   status         = '',
		   closed         = False,
		   type           = '',
		   step           = None,
		   project        = None,
		   assets         = None,
		   sequences      = None,
		   shots          = None,
		   takes          = None,
		   slates         = None,
		   versions       = None,
		   #movies         = None,
		   assetfiles     = None,
		   tasks          = None,
		   ticket         = False,
		   auto_create_tasks = True, # project, shot, asset, task
		   commit = True,
		   **swallow):
	'''
	:param str subject: Required.
	:param str content:
	:param str author:
	:param str status: Not implemented in gui - no, NOW it is! Should be restricted to list of status values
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
	::

	   create(**{'assetfiles': None,
	             'auto_create_tasks': True,
	             'step': u'render',
	             'subject': u'Please stop submitting final renders as jpeg!',
	             'content': u'The compers are complaining',
	             'versions': 64550})
	'''
	_log.info('Create Note')
	if takes:
		raise NotImplementedError('notes cant be linked to takes')

	if assets and shots:
		raise qshot.exc.SchemaError('Cannot link to assets and shots at the same time')

	# Get database records for passed entities
	project = base.resolve_one('Project', project)

	# todo 2017-04:: if passing step AND tasks: check that step and task.step match
	if tasks and not isinstance(tasks, (list, tuple)):
		tasks = [tasks]
	tasks = base.resolve_entities('Task', tasks, project)

	if step and tasks:
		if not all([t['step']==step for t in tasks]):
			raise qshot.exc.DebugError('Step mismatch')

	if not subject and not content:
		# gui will already have checked for this - I think
		raise qshot.exc.ArgumentError('Subject and content fields are empty')

	if not author:
		author = qshot.LoggedInUser.user.shortname

	# Subject, content, author etc are handled by _update_note(), which is called
	# at the end of this function, so just store it in a dict. This function
	# only deals with the values that can't be changed once they have been set -
	# such as linked entities, project, etc
	# Note (ha!) that we do not set step yet. Note need to committed first,
	# or m.Note._validate_step() will fail
	data = {
		'subject': subject, 'content': content, 'author': author,
		'status': status, 'closed': closed, 'type': type,
	} #, 'ticket': ticket}
	data = {k: v for k,v in data.items() if v not in (None,'')}
	del subject, content, author, status, closed, type

	if not step and slates:
		# We only have the shoot step on slates on kardemomme
		data['step'] = step = 'shoot'

	linked = dict(
	    assets     = base.resolve_entities('Asset',     assets,     project),
	    sequences  = base.resolve_entities('Sequence',  sequences,  project),
	    shots      = base.resolve_entities('Shot',      shots,      project),
	    #takes      = base.resolve_entities('Take',      takes,      project),
	    slates     = base.resolve_entities('Slate',     slates,   project),
	    versions   = base.resolve_entities('Version',   versions,   project),
	    assetfiles = base.resolve_entities('Assetfile', assetfiles, project)
	)
	del(assets, sequences, shots, takes, versions, assetfiles)
	linked = dict((k,v) for k,v in linked.items() if v)

	if step=='None':
		qshot.RAISE_HELL('Step is string with much wrongness')
		step = ''

	# Set the note's code automatically to a sanitized version of the subject or content text
	# todo 2017-04: Maybe project/entity/date would be better?
	# fixedme 2021-09: Finally did it
	if data.get('subject'):
		code = h.str_safe(data['subject'])
	else:
		code = h.str_safe(data.get('content') or 'note')
	try:
		code = project['code'] + '/' + list(linked.values())[0][0].code + '/' + code
	except:
		pass
	code = code[:255]

	# 2018-01-15
	# If note is assigned to a task, but not an entity, link it to the task's
	# parent shot or asset as well.
	#    TODO: Should probably be a model validator
	#    TODO: Comnfig for what types Task can be linked to *or just use schema?)
	link_attrs = ['assets','sequences','shots','assetfiles','versions']
	if tasks and tasks[0].link_type!='stupid_tasknote_hack'\
	   and not any([linked.get(x) for x in link_attrs]):
		linked = _get_linked_entity_from_tasks(tasks, linked)

	if not linked and not ticket:
		raise qshot.exc.SchemaError('Notes must be linked to an entity') # compare to 2.x

	# Assert that we're not linking the note to multiple entities of the same
	# type. This is in fact perfectly possible, but not supported in the gui
	# yet, so it's forbidden for now
	if linked:
		for typ, entries in linked.items():
			if len(entries)>1:
				raise qshot.exc.SchemaError(
					'Notes can only be linked to a single %s' % typ.lower()[:-1])
		del typ, entries

	# 3.0, not in 2.7
	'''
	# If note is assigned to a task, but not an entity, link it to the task's
	# parent shot or asset as well.
	#    TODO: This needs to be implemented for Sequences
	#    TODO: Should probably be a model validator
	#    TODO: We'll need to support sequence as well here.
	if tasks and tasks[0].link_type!='stupid_tasknote_hack'\
	   and not linked.get('assets') and not linked.get('shots'):
		"""2.7 note merge, older version - not in latest:
		if len(tasks)==1:
			task_parent = tasks[0].entity
			if task_parent and task_parent.entity_type=='Shot':
				linked['shots'] = [task_parent]
			elif task_parent and task_parent.entity_type=='Asset':
				linked['assets'] = [task_parent]
			else:
				raise TypeError('Unable to resolve linked entity on task')
		"""
		_get_linked_entity_from_tasks(tasks, linked)
	'''

	if not ticket and not any([len(x) for x in linked.values()]):
		# todo 2017-04:: Allow notes that are only linked to project, user etc
		raise qshot.exc.SchemaError(u'Notes must be linked to an entity')

# todo: Which type of links to allow - eg both shot and asset
##	if sum([len(x) for x in linked.values()]) != 1:
##		raise qshot.exc.SchemaError('Notes can only be linked to a single entity')

##	if linked['assets']:
##		linked = NOTE.linked['assets'] = linked['assets']
##		NOTE.linked_entity_type = 'Asset'
##		NOTE.link_code = ','.join([x.code for x in linked['assets']])
##	elif linked['shots']:
##		linked = NOTE.linked['shots'] = linked['shots']
##		NOTE.linked_entity_type = 'Shot'

	# Use _TempNotePlaceHolder instead of an SqlAlchemy Note instance, to avoid
	# getting a dirty session if an exception is raised at any point while
	# creating the note.
	# TODO 2017-06 shouldnt this be done in a lot of places?
	class _TempNotePlaceHolder(object):
		def __init__(self, code):
			self.code = code
			self.link_code = None


	# We do not add the note to the session just yet, in case any exceptions
	# are raised further down
	NOTE = _TempNotePlaceHolder(code)

	if tasks and tasks[0].link_type=='stupid_tasknote_hack': # move this up
		NOTE.link_code = tasks[0]['code']
		NOTE.tasks = tasks
	elif not ticket: # ticket is kind'a deprecated
		# Link to parent entities (shot, asset, etc)
		linked_entities = []
		for attr, entities in linked.items():
			if not entities:
				continue
			if not hasattr(m.Note, attr):
				# Raise if trying to set none-existing column value on note
				raise qshot.exc.SchemaError('Note has no attribute %s' % attr)
			setattr(NOTE, attr, entities)
			linked_entities.extend(entities)

			# Set the note's link code to the linked entity codes. This column
			# is only to make life easy while doing SQL queries and such and
			# should not be used anywhere.
			if not NOTE.link_code:
				NOTE.link_code = ','.join([x.code for x in entities])
				x = sorted(set([x.entity_type for x in entities]))
				NOTE.linked_entity_type = ','.join(x)

			# Set project
			if project:
				NOTE.project = project
				if any([project != x.project for x in entities]):
					raise Exception('project/entity.project mismatch')
			else:
				# Set project on note to same project as on entities
				if len(entities) != 1:
					# todo 2017-04: Check if all entities have same project
					raise qshot.exc.SchemaError(('Can only auto-set project when Note is linked '
				                             'to a single entity'))
				NOTE.project = entities[0].project
		del(attr, entities)


	# `_update_note((])` sets remaining columns - subject, content, author, status, type, step
	_update_note(NOTE, caller='create_note', commit=False, **data)

	# Now create the real note using the data that's been set on the placeholder
	real_note = m.Note(**NOTE.__dict__)
	real_note.add_to_session()

	# When a note is added to a version, also add the parent shot, and the
	# shot's task with corresponding step (if it exists)
	if linked.get('versions'):
		_link_note_to_version(real_note, linked['versions'],
		                      step, auto_create_tasks)

	# And then the same for Gallery files - add parent asset or shot.
	elif linked.get('assetfiles'):
		_link_note_to_assetfiles(real_note, linked['assetfiles'],
		                         step, auto_create_tasks)

	if commit:
		real_note.commit()
		if step:
			real_note.step = step
			real_note.commit()

	return real_note

def update(note,
		   subject=qshot.NULL,
		   content=qshot.NULL,
		   author=qshot.NULL,
		   status=qshot.NULL,
		   closed=qshot.NULL,
		   type=qshot.NULL,
		   step=qshot.NULL,
		   commit=True,
		   caller=''):
	_log.debug('')

	d = dict(subject=subject, content=content, author=author, status=status,
	         closed=closed, type=type, step=step)
	del(subject, content, author, status, closed, type, step)

	if '_TempNotePlaceHolder' not in str(note):
		# _TempNotePlaceHolder is used by create() to avoid getting a dirty
		# session if an exception is raised at any point while creating the note
		note = base.resolve('Note', note)

	if d['author'] is not None \
	   and (hasattr(d['author'], 'shortname') or isinstance(d['author'], dict)):
		note.author = d['author']['shortname']
	elif d['author']==qshot.NULL:
		# damnit - this only happened a few times, but still...
		note.author = qshot.LoggedInUser.user.shortname
	else:
		note.author = d['author']

	for k, v in d.items():
		if k != 'author' and v is not qshot.NULL:
			if caller=='create_note' and getattr(note, k, None) not in (None,''):
				raise Exception('value of %s already set huh bobo' % k)
			_set_record_value(note, k, v, placeholder_hack=True)
	if commit:
		note.commit()

	return note

def _get_linked_task_entity(task, resolve=False):
	"""Returns the link type and id of the entity that passed task is linked to"""
	link_type = task['link_type']
	link_id = task[link_type.lower()+'_id']
	if resolve:
		return _base.resolve(link_type, link_id)
	return link_type, link_id

def _get_linked_entity_from_tasks(tasks, linked):
	_log.debug('')
	if len(tasks)==1:
		tasks = base.resolve_db('Task', tasks)
		# todo 2017-04: If multiple tasks, check if the all belong to the same entity
		task_parent = tasks[0].entity
		if task_parent and task_parent.entity_type=='Shot':
			linked['shots'] = [task_parent]
		elif task_parent and task_parent.entity_type=='Asset':
			linked['assets'] = [task_parent]
		else:
			raise TypeError('Unable to resolve linked entity on task')
	return linked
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


def _link_note_to_version(note, versions, note_step, auto_create_tasks):
	_log.debug('')
	note.versions = versions
	note.shots = [x.shot for x in versions]
	note.linked_entity_type = 'Shot' # eggghh
	note.link_code = ','.join([x.code for x in versions])

	# Also link to matching task - only doing single version now
	if note_step:
		# Fixme: Note step menus doesnt work on Version/Gallery page,
		# and will need to be autoset
		version_step = note_step
	else:
		version_step = versions[0].step
		if version_step == 'denoise':
			version_step = 'cleanup'
		if version_step == 'render':
			version_step = 'light'
	note.set_task_step(version_step, auto_create_tasks)
	#version_tasks = linked['versions'][0].shot.tasks
	#NOTE.tasks = [x for x in version_tasks if x.step==version_step]

def _link_note_to_assetfiles(note, assetfiles, note_step, auto_create_tasks):
	# Let's assume there's only one gallery item we're linking to - linking to
	# multiple is possible, but not supported in gui, so let's not bother for now
	_log.debug('')
	assert len(assetfiles)==1
	assfile = assetfiles[0]

	if assfile.link_type=='Shot':
		note.shots = [assfile.shot]
		note.linked_entity_type = 'Shot' # eggghh
		note.link_code = '%s/%s' % (assfile.shot.code, assfile.code)
	elif assfile.link_type=='Asset':
		note.assets = [assfile.asset]
		note.linked_entity_type = 'Asset' # eggghh
		note.link_code = '%s/%s' % (assfile.asset.code, assfile.code)
	else:
		raise NotImplementedError('Gallery item parent isnt shot/asset')

	# Also link to matching task. This isn't perfect, as often the user won't
	# have set step on Gallery item.

	# Oh, oh , oh... and... AND we're not using the step column on Assetfile!
	# The user simply sets the type column, which may and may not be a step. So
	# just fuck this whole thing for now! We gonna set step in gui
	##if note_step:
	##	# Fixme: Note step menus doesnt work on Version/Gallery page,
	##	# and will need to be autoset

# ------------------------------------------------------------------------------
"""
def update_note(note,
                subject=qshot.NULL,
                content=qshot.NULL,
                author=qshot.NULL,
                status=qshot.NULL,
                closed=qshot.NULL,
                type=qshot.NULL,
                step=qshot.NULL,
                commit=True,
                caller=''):
	_log.debug('')

	args = dict(subject=subject, content=content, author=author, status=status,
	         closed=closed, type=type, step=step)

	if '_TempNotePlaceHolder' not in str(note):
		# _TempNotePlaceHolder is used by create_note() to avoid getting a dirty
		# session if an exception is raised at any point while creating the note
		note = base.resolve('Note', note)

	if author is not None \
	   and (hasattr(author, 'shortname') or isinstance(author, dict)):
		note.author = author['shortname']
	elif author==qshot.NULL:
		# damnit - this only happened a few times, but still...
		note.author = qshot.LoggedInUser.user.shortname
	else:
		note.author = author

	for k,v in args.items():
		## AUTO_LINK_NOTE_TASKS
		##	# Call Note.note.set_task_step, so that Note.set_task_step is set to
		##	# True, and corresponding task gets created automatically if it doesnt exist
		##	##note.set_task_step(v, auto_create_tasks=False)
		##	pass
		if k != 'author':
			if caller=='create_note' and getattr(note, k, None) not in (None,''):
				raise Exception('value of %s already set huh bobo' % k)
			_set_record_value(note, k, v, placeholder_hack=True)
	if commit:
		note.commit()

	return note


def __check_sticky_count(assets, shots, tasks, error_callback=None):
	_log.debug('')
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
"""
def set_step(notes, step, commit=True, auto_create_tasks=True):
	_log.debug('')
	import qshot.config.tasks.step
	if not isinstance(notes, (list, tuple)):
		notes = [notes]
	notes = base.resolve('Note', notes)
	if step:
		if isinstance(step, basestring):
			pass
		elif isinstance(step, qshot.config.tasks.step.Step):
			step = step.code
		elif isinstance(step, dict):
			step = step['code']
		else:
			raise TypeError('step is instance of %s' % str(type(step)).split("'")[1])
	for note in notes:
		if note.subject in ('anim','light','comp',):
			raise Exception('step')
		if note.step != step:
			note.set_task_step(step, auto_create_tasks)
	if commit:
		note.commit()
	del(m.Note._CHECK_NOTEWIDGET_BUG)
	return note

def _save_note_thumbnail(note, path): # bitch2
	# called by bug_report_scratch > api_note.attach_image
	_log.debug('')
	import qshot.thumbnail as thumbnail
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
	source_copy = thumbnail.copy_attachment_to_storage('Note',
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
			print(err)
	try:
		thumbfile.rename(thumbfile_new_name)
		thumb['thumbnail_path'] = thumbfile_new_name
	except Exception as err:
		print(err)
	return thumb

def set_thumbnail_from_entity(note, attachment=None, commit=True):
	from ._all import NoteEntity, resolve
	if isinstance(note, m.Note):
		n = note.__dict__
	elif isinstance(note, NoteEntity):
		n = note.DATA
	else:
		note = resolve(note)
		n = note.__dict__
	#def equal(ent1, ent2):
	#	return ent1.thumbnail.get('thumbnail_created_at') \
	#	       == ent2.get('thumbnail_created_at')
	changed = False
	attachment = attachment or n.get('attachment')
	if attachment:
		try:
			attached = extract_attachments(attachment)[0][0]
			if n['_thumbnail'] != str(attached):
				setattr(note, '_thumbnail', str(attached))
				changed = True
		except:
			pass

	elif note.tasks and n['tasks'][0].DATA['_thumbnail']:
		setattr(note, '_thumbnail', n['tasks'][0].DATA['_thumbnail'])
		changed = True

	elif note.shots:
		# this needs a lot of optimization!
		import qshot.gui.readers as rd
		versions = rd.add_latest_version_to_shots(n['shots'],
												  step = n['step'] or 'date',
												  inject = True)
		print('add_latest_version_to_shots')
		if versions:
			setattr(note, '_thumbnail', list(versions.values())[0].DATA['_thumbnail'])
			changed = True

	elif note.assets:
		if n['_thumbnail'] != n['assets'][0].DATA['_thumbnail']:
			setattr(note, '_thumbnail', n['assets'][0].DATA['_thumbnail'])
			changed = True

	if commit and changed:
		note.commit()


from qshot.qsix import UserList
class NoteList(UserList):
	"""Just trying out"""
	def __init__(self, data):
		super(NoteList, self).__init__(data)
		_log.nag('')
		import datetime as dt
		self._object_created = dt.datetime.now()
		self.__DATA = self.data

	def fetch_replies(self, connection=None):
		_log.debug('')
		if not self.data:
			return self
		notedict = dict((x['id'],x) for x in self.data)
		connection = connection or db.ConnectionWrapper()
		replies = connection._execute_query('SELECT * FROM Reply where note_id IN (%s)'\
		                                    % ','.join(map2(str,notedict.keys())),
		                                    query_name = 'q::NoteList.fetch_replies')
		for note in self.data:
			note['replies'] = []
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
                                force_include_notes = None,
                                include_shotnotes_with_sequence = True):
	"""
	Helper function to find notes by the entities (Shot, Asset, Version), or the tasks
	that they're linked to

	When fetching notes on shots, a join will be added to also get versions.

	When notes are loaded on the Task page, we will be getting *all* notes
	linked to the task's parent entity; not just the notes linked to that
	specific task. Might want to make this configgable
	"""
	# Todo 2017-04-16: When fething notes on tasks, we're asking for original entity, right?

	# RELATIONAL QUERY #
	tm = time.time()
	try:
		_log.debug('%s %s' % (link_type, parent_entity['_HASH']))
	except:
		_log.debug(link_type)

	Note, Shot = m.Note, m.Shot
	##if link_type=='Cut':
	##	# Cut page displays Shot notes
	##	link_type = 'Shot'
	if link_type=='Note':
		qshot.RAISE_HELL('Hey, you!')

	if isinstance(parent_entity, (int,long)):
		raise TypeError('parent_entity is int')

	if link_type == 'Task':
		# fottland request 2014-09-18
		link_type, linked_id = _get_linked_task_entity(parent_entity)
	else:
		##if parent_entity['entity_type'] == 'Cut':
		##	# Cut page displays Shot notes
		##	linked_id = parent_entity['shot']['id']
		##else:
		linked_id = parent_entity['id']

	table = next(
		(t for k, t in m.TABLES.items() if k.lower()==link_type.lower()), None
	) # some stupid table name case change somewhere

	joinedload = ['tasks', 'assetfiles'] # xeftt1
	if link_type=='Shot':
		joinedload=['versions', 'tasks', 'assetfiles']
	elif link_type=='Version':
		joinedload=['shots', 'versions', 'tasks']

	query = Note.query(joinedload=joinedload)
	query = query.join(table.notes)

	#if (include_shotnotes_with_sequence
	#	and link_type=='Version'
	#	and parent_entity['shot_id']):
	#	# We should actually join on both Shot and Version here, but that turned
	#	# into a horribly complex and much too heavy query. I'm sure there's a
	#	# better way to do this (or at least refactor to use subquery!), but
	#	# right now we just wanna make Arnten happy, so let's wing it
	#	shotnotes_query = (Note.query(Note.id)#, Note.subject, Shot.id, Shot.code)
	#						   .join(Shot.notes)
	#						   .filter(Shot.id==parent_entity['shot_id']))
	#	shotnotes_ids = shotnotes_query.all()
	#	force_include_notes = force_include_notes or []
	#	force_include_notes.extend([x[0] for x in shotnotes_ids])

	if force_include_notes:
		query = query.filter(or_(table.id==linked_id,
		                         Note.id.in_(force_include_notes)))
	else:
		query = query.filter(table.id==linked_id)

	if return_query:
		qshot.RAISE_HELL('return_query')
		return query

	notes = query.all()
	if (include_shotnotes_with_sequence
		and link_type=='Version'
		and parent_entity['shot_id']):
		shotnotes_query = Note.query(joinedload=['versions', 'tasks', 'assetfiles', 'sequences'],
		                            precommit=False)\
		                      .join(Shot.notes)\
		                      .filter(Shot.id==parent_entity['shot_id'])
		shotnotes = shotnotes_query.all()
		notes.extend(shotnotes)

	if link_type == 'Shot' and 'sequence_id' in parent_entity:
		# Show sequence notes on shots. I kind'a think that this is happening
		# elsewhere as well, but no time to deal with it
		seqnotes_query = Note.query(joinedload=['versions', 'tasks', 'assetfiles', 'sequences'],
		                            precommit=False)\
		                 .join(m.Sequence.notes)\
		                 .filter(m.Sequence.id==parent_entity['sequence_id'])
		seqnotes = seqnotes_query.all()
		for n in seqnotes:
			# Cheap hack to tell the NoteSummaryDelegate to paint the seqname
			n.SEQNOTE_ON_SHOTS_HACK_2021 = n.sequences[0].code
		notes.extend(seqnotes)

	elif link_type == 'Sequence' and include_shotnotes_with_sequence:
		shotnotes = m.Note.query(joinedload=['versions', 'tasks', 'assetfiles', 'shots'],
								precommit=False)\
	                      .join(m.Shot.notes)\
	                      .filter(m.Shot.sequence_id==linked_id)
		shotnotes = shotnotes.all()
		for n in shotnotes:
			# Cheap hack to tell the NoteSummaryDelegate to paint the shotname
			n.SHOTNOTE_ON_SEQ_HACK_2021 = n.shots[0].code
		notes.extend(shotnotes)

	notes2 = {}
	for note in notes:
		notes2[note.id] = note.extract()
	notes3 = NoteList(list(notes2.values()))
	tm_notes = time.time()-tm

	# fetch replies linked to the notes we got. The Note panel needs this in order
	# to display the replies. We *could* fetch it on mouseclick, but it might be
	# useful for displaying new replies in gui etc
	tm = time.time()
	notes3.fetch_replies()
	tm_replies = time.time()-tm
	#connection.close()
	_log.nag('Found {0} notes in {1:.2f} seconds'.format(len(notes), tm_notes))
	_log.nag('Found replies in {0:.2f} seconds'.format(sum([len(n['replies']) for n in notes]), tm_replies))
	return notes3

def attach_image(note, filepath, error_callback=None, photoshop_annotated=False, metadata=None):
	note = base.resolve('Note', note)
	import qshot.thumbnail as thumbnail_party # lazy import

	# Get existing attachmenta and add new one
	attachments = note._get_attachment()

	for i, attach in enumerate(attachments):
		if Path(attach[0]['thumbnail_origin']).exists():
			if Path(filepath).same(attach[0]['thumbnail_origin']):
				msg = ('Image already added: %s' % filepath)
				_log.debug(msg)
				if error_callback:
					error_callback(msg)
					return
				else:
					raise RuntimeError(msg)

	# TODO: the actual attachments data is simply the thumbnail dict.
	# This needs to be changed in order to support video files, Rv sessions
	# and other file types
	entry = thumbnail_party.create_note_thumbnail(note, filepath)
	if metadata:
		entry['data'] = metadata

	attachments.append([entry])
	# sqa attachment validator is called AFTER EventLog creator, wtf?
	note.attachment = attachments
	note.commit()
	return note, entry

def attach_file(note, filepath, error_callback=None, photoshop_annotated=False, metadata=None):
	filepath = Path(filepath)
	note = base.resolve('Note', note)
	isinstance(note, m.Note)

	files = sqh.json_decode(note.attached_files) or []

	from datetime import datetime
	files.append({
		'source_path': unicode(filepath),
		'cache_path': '',
		'added_by': qshot.LoggedInUser.shortname,
		'added_by_id': qshot.LoggedInUser.id,
		'added': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
		'file_modified': filepath.modified().str,
		'filesize_kb': filepath.size_kb(),
	})
	from qshot.thumbnail import copy_attachment_to_storage # yes, silly thing to use, but no point having two functions that do the same, no?
	cachefile = copy_attachment_to_storage('Note',
										   note.project.code, note.id,
										   filepath)
	files[-1]['cache_path'] = unicode(cachefile)

	note.attached_files = sqh.json_encode(files)
	note.commit()
	return note, files[-1]

def save_annotated_image(note, attachment, imagefile,
                         photoshop_annotated=False,
                         get_path_only=False):
	##self._log.debug('')
	# Each note may have multiple attachments; match the one we've annotated by
	# filename. Each attachment is a list, starting with the original, followed
	# by each annotated version. When we find the matching attachment, we
	# append it to the end of the list

	note = base.resolve('Note', note)
	all_attachments = extract_attachments(note.attachment)
	specific_attachment_to_update = attachment
	if isinstance(specific_attachment_to_update, (dict, qshot.sdict)):
		specific_attachment_to_update = [specific_attachment_to_update]
	attachment = None

	for attached in all_attachments:
		if (attached[0]['thumbnail_source'] \
            == specific_attachment_to_update[0]['thumbnail_source']):
			attachment = attached

	# save the attachment, oh but only if scribbling
	if get_path_only:
		import qshot.thumbnail.paths as tpaths
		tpaths = tpaths.get_thumbnail_paths('Note', note.projectname,
		                                    note.id, attached[0]['thumbnail_source'],
		                                    annotated = True)
		return tpaths['cache']

##		if copy_sourcefile:
##			imagefile = Path(imagefile).copy_to(cachedir)
##		elif move_sourcefile:
##			imagefile = Path(imagefile).move_to(cachedir)
		#imagefile = tpaths['cache']
		# Fixme: when calling from gui, make scribble save to a tempdir, then copy the file
		##imagefile.parent.mkdir()
		##scribbleWindow.scribbleArea.saveImage(filepath, 'png')

	import qshot.thumbnail as thumbnail_party
	thumb = thumbnail_party.create_note_thumbnail(note, imagefile)
	thumb['annotated'] = True
	if photoshop_annotated:
		thumb['photoshop_annotated'] = True

	attachment.append(thumb)
	note.attachment = all_attachments
	note.commit()


def remove_annotated_image(note, attachment, delete=False, revert_annotations=False, commit=True):
	# This is called by NoteEditArea.delete_attachment(), revert_annotations()
	# Each Note may have multiple attachments. Each attachment is a list,
	# starting with the original, followd by each annotated version.

	# This function is a bit outdated - some arguments have no effect. Fix later

	if delete == revert_annotations:
		raise qshot.exc.ArgumentError('delete and revert_annotation have the same value')

	note = base.resolve('Note', note)

	all_attachments = extract_attachments(note.attachment)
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
		note.attachment = to_keep
	else:
		note.attachment = ''

	if commit:
		note.commit()

	## Hack: Ensure that thumbnail is switched to existing attachments
	## Don't think it gets cleared
	#note.set_thumbnail()
	return note

##class Attachment(qshot.sdict):
##	def __repr__(self):
##		return "<Attachment '%s' at %s>" % (self.thumbnail_origin, id(self))
##
##def extract_attachments(data):
##	data2 = sqh.json_decode(data)
##	data3 = []
##	for entry in data2:
##		attachment_versions = []
##		data3.append(attachment_versions)
##		for attach_version in entry:
##			attachment_versions.append(Attachment(attach_version))
##	return data3

def extract_attachments(data):
	return sqh.json_decode(data, force_json=True) # type: list[list[dict]]


# Function shortcuts, to make finding usages more efficient
_create_note = create
_update_note = update

