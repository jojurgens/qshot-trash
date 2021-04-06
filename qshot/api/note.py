# -*- coding: utf-8-*-
from __future__ import print_function
__all__ = ['create_note', 'set_step', 'attach_image', 'save_annotated_image',
           'remove_annotated_image', 'find_notes_by_linked_entity']
import sys, time
import qshot
import qshot.config as CONFIG
import qshot.sql.model as m
Note = m.Note
from qshot import Path
import qshot.lib.helpers as h

if qshot.debug.API_REORGANIZE:
	from .. import db
	from .. import _base as base
else:
	import db
	import _base as base
	from update import _set_record_value
import task as api_task

import qshot.loggers2 as loggers
_log = loggers.getLogger(loggers.getLogName(__file__))


def create_note( subject        = '',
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

	   create_note(**{'assetfiles': None,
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
	project = base.resolve_entity('Project', project)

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

	# Subject, content, author etc are handled by update_note(), which is called
	# at the end of this function, so just store it in a dict. This function
	# only deals with the values that can't be changed once they have been set -
	# such as linked entities, project, etc
	data = dict(subject=subject, content=content, author=author, status=status,
	            closed=closed, type=type)
	data = dict((k,v) for k,v in data.items() if v not in (None,''))
	del(subject, content, author, status, closed, type)

	if not step and slates:
		# We only have the shoot step on slates on kardemomme
		data['step'] = step = 'shoot'

	# Set the note's code automatically to a sanitized version of the subject or content text
	# todo 2017-04: Maybe project/entity/date would be better?
	if data.get('subject'):
		code = h.str_safe(data['subject'])
	else:
		code = h.str_safe(data.get('content') or 'note')
	code = code[:255]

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

##	# Each shot may only have a single sticky note
##	# Todo: Handle this in gui first, or provide an error callback
##	if type=='sticky':
##		_check_sticky_count(assets, shots, tasks)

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
					'Notes can be only be linked to a single %s' % typ.lower()[:-1])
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

	NOTE = _TempNotePlaceHolder(code)

	# We do not add the note to the session just yet, in case any exceptions
	# are raised further down
	note_links = {}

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


	# `update_note((])` sets remaining columns - subject, content, author, status, type, step
	update_note(NOTE, caller='create_note', commit=False, **data)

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

	# Redesigned the auto-linking of tasks, so that it's done by qshot.sql.events
	# after the note itself has been committed.
	if tasks:
		qshot.RAISE_HELL('Passed tasks to create_note()')

	# Step needs to be set *after* we've linked to parent entity, tasks, etc
	# - since the Note.step validator needs to know this in order to link to
	# the coresponding task.
	if not ticket:
		# If tasks aren't passed BUT step is, auto link to corresponding task.
		# There will be lots of issues with this once we start supporting
		# multiple tasks per step
		if all([x.entity_type in ('Shot', 'Asset') for x in linked_entities]):
			real_note.set_task_step(step)
			"""
			if not tasks and step:
				# todo: Assert that the passed step actually exists on given project
				real_note.set_task_step(step, auto_create_tasks)

			elif tasks:
				real_note.link_tasks_to_note(tasks)
				if all([t.step==tasks[0].step for t in tasks]):
					real_note.set_task_step(tasks[0].step, auto_create_tasks)
			"""

	if commit:
		real_note.commit()

	return real_note
create = create_note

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


##	if assfile.step:
##		step = assfile.step
##		if step == 'denoise':
##			step = 'cleanup'
##		if step == 'render':
##			step = 'light'
##
##		note.set_task_step(step, auto_create_tasks)
##		#version_tasks = linked['versions'][0].shot.tasks
##		#NOTE.tasks = [x for x in version_tasks if x.step==version_step]

# ------------------------------------------------------------------------------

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

	d = dict(subject=subject, content=content, author=author, status=status,
	         closed=closed, type=type, step=step)
	del(subject, content, author, status, closed, type, step)

	if '_TempNotePlaceHolder' not in str(note):
		# _TempNotePlaceHolder is used by create_note() to avoid getting a dirty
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

	for k,v in d.items():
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

def set_step(notes, step, commit=True, auto_create_tasks=True):
	_log.debug('')
	import qshot.config.tasks.step
	m.Note._CHECK_NOTEWIDGET_BUG = True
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
			del(m.Note._CHECK_NOTEWIDGET_BUG)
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


def __DEPRECATED_attach_image(note, path):
	#if not filepath_unicode_check(self, path):
	#	return
	_log.debug('')
	attachment = note.attachment or []
	if attachment:
		if isinstance(attachment, basestring):
			attachment = eval(attachment)

	for i, attach in enumerate(attachment):
		if Path(attach[0]['thumbnail_origin']).exists():
			if Path(path).same(attach[0]['thumbnail_origin']):
				print('Image already added: '+path)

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


def __DEPRECATED_modify_attachments(note, attachment, delete=False, remove_annotations=False, commit=True):
	# This is called by NoteEditArea.delete_attachment(), remove_annotations()
	# Each Note may have multiple attachments. Each attachment is a list,
	# starting with the original, followd by each annotated version.
	_log.debug('')

	if delete == remove_annotations:
		raise qshot.exc.ArgumentError('delete and revert_annotation have the same value')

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
	source_copy = thumbnail.copy_source_image_th25('Note',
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
			print( err)
	try:
		thumbfile.rename(thumbfile_new_name)
		thumb['thumbnail_path'] = thumbfile_new_name
	except Exception as err:
		print( err)
	return thumb


def set_thumbnail_from_entity(note, attachment=None, commit=True): # from 3.5
	from _all import NoteEntity, resolve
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
			from qshot import Path
			import datetime
			attached = eval(attachment)[0][0]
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
		import qshot.reader_new as read
		versions = read.add_master_version_to_shot(n['shots'],
	                                               step = n['step'] or 'date',
	                                               inject = True)
		print('add_master_version_to_shot')
		if versions:
			setattr(note, '_thumbnail', versions.values()[0].DATA['_thumbnail'])
			changed = True

	elif note.assets:
		if n['_thumbnail'] != n['assets'][0].DATA['_thumbnail']:
			setattr('_thumbnail', n['assets'][0].DATA['_thumbnail'])
			changed = True

	if commit and changed:
		note.commit()

def __filepath_unicode_check(widget, path):pass
##	try:
##		str(path)
##	except:
##		if any([x in path.lower() for x in (u'æ',u'ø',u'å')]):
##			message =  u'The imågæ ør følder påth cøntåins illægål chåråctærs'
##		else:
##			message =  (u'The image or folder path contains illegal characters.<br>'
##			            'Only use A to Z, underscore, hyphen and numbers')
##
##		try:
##			chars = []
##			for x in path:
##				try:
##					str(x)
##					chars.append(x)
##				except:
##					chars.append(u'<font color=orange>%s</font>'%x)
##			message += '<br><br>' + ''.join(chars)
##		except:
##			pass
##
##		QtGui.QMessageBox.critical(widget, "You KNOW that's not allowed!",
##		                           message, QtGui.QMessageBox.Ok)


from UserList import UserList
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
		                                    % ','.join(map(str,notedict.keys())),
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

	if link_type=='Cut':
		# Cut page displays Shot notes
		link_type = 'Shot'
	if link_type=='Note':
		return
	if isinstance(parent_entity, (int,long)):
		raise TypeError('parent_entity is int')

	# note branch 2018-05-13
	"""
	if link_type == 'Task':
		# fottland request 2014-09-18
		# Here we're assuming that `linked_entity` has been set on the task.
		try:
			link_type = parent_entity['linked_entity']['entity_type']
			linked_id = parent_entity['linked_entity']['id']
		except KeyError:
			# We should do it like this always, but no time to test if it works
			# in all scenarios at this point
			link_type = parent_entity['link_type']
			linked_id = parent_entity[link_type.lower()+'_id']
	"""
	if link_type == 'Task':
		# fottland request 2014-09-18
		link_type, linked_id = _get_linked_task_entity(parent_entity)
	else:
		if parent_entity['entity_type'] == 'Cut':
			# Cut page displays Shot notes
			linked_id = parent_entity['shot']['id']
		else:
			linked_id = parent_entity['id']

	table = m.TABLES[link_type]
	if link_type=='Shot':
		# xeftt1
		query = Note.query(joinedload=['versions','tasks','assetfiles'])
	else:
		query = Note.query(joinedload=['tasks','assetfiles'])

	query = query.join(table.notes)
	if force_include_notes:
		query = query.filter(m.or_(table.id==linked_id,
		                           Note.id.in_(force_include_notes)))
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
	rquery.all()
	if return_query:
		return query
	"""

	if return_query:
		return query

	#connection = db.ConnectionWrapper()
	#notes = connection._execute_query(query, entity_type='Note',
	#                           query_name = 'q::find_notes_by_linked_entity')

	# We need to do this with a full blown SqlAlchemy queries, or we just get
	# too much trouble with the joined loading. This will be fixed once we merge
	# the api/entity refactor
	notes = query.all()
	#test = dict((n.id, n) for n in notes)[33485]
	#test = test.__dict__['versions']

	if link_type == 'Shot' and 'sequence_id' in parent_entity:
		# Show sequence notes on shots. I kind'a think that this is happening
		# elsewhere as well, but no time to deal with it
		seqnotes = m.Note.query(joinedload=['versions','tasks','assetfiles'])\
	                     .join(m.Sequence.notes)\
	                     .filter(m.Sequence.id==parent_entity['sequence_id'])
		seqnotes = seqnotes.all()
		notes.extend(seqnotes)

	elif link_type == 'Sequence' and include_shotnotes_with_sequence:
		shotnotes = m.Note.query(joinedload=['versions','tasks','assetfiles'])\
	                      .join(m.Shot.notes)\
	                      .filter(m.Shot.sequence_id==linked_id)
		shotnotes = shotnotes.all()
		for x in shotnotes:
			# Cheap hack to tell the NoteSummaryDelegate to paint the shotname
			x['SHOTNOTE_ON_SEQ'] = True
		notes.extend(shotnotes)

	notes2 = [x.extract() for x in notes]
	notes3 = NoteList(notes2)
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
		# 2.7.2
		if link_type=='Shot' and extract:
			# Append any sticky sequence notes
			import time
			tm = time.time()
			seqnotes = Note.query(joinedload=['versions','tasks','assetfiles'])\
				           .join(m.Sequence.notes)\
				           .filter(m.Sequence.id==parent_entity['sequence_id'],
				                   Note.type=='sticky')
			seqnotes = [x.extract() for x in seqnotes.all()]
			for x in seqnotes:
				x['SEQNOTE_ON_SHOTS'] = parent_entity['seqname']
			notes.extend(seqnotes)
			pr int 'Add seq query {0:.2f}'.format(time.time()-tm)
		return notes
	else:
		return query.all()
"""


def attach_image(note, filepath, error_callback=None, photoshop_annotated=False, metadata=None):
	note = base.resolve('Note', note)
	import qshot.thumbnail as thumbnail_party # lazy import

	attachment = note.attachment or []
	if attachment: # if note has existing attachments, add this one to the list
		if isinstance(attachment, basestring):
			attachment = eval(attachment)

	for i, attach in enumerate(attachment):
		if Path(attach[0]['thumbnail_origin']).exists():
			if Path(filepath).same(attach[0]['thumbnail_origin']):
				msg = ('Image already added: %s' % filepath)
				if error_callback:
					error_callback(msg)
					return
				else:
					raise RuntimeError(msg)

	# So far, the actual attachment data is simply the thumbnail dict.
	# This needs to be changed in order to support video files, Rv sessions
	# and other file types
	entry = thumbnail_party.create_note_thumbnail(note, filepath)
	if metadata:
		entry['data'] = metadata

	attachment.append([entry])
	note.attachment = unicode(attachment)
	note.commit()
	return note, entry

	##self._form.signal_request_reload.emit(note_id)
	#self app.force_reload_damnit()
	#self app.setArrowCursor()

def save_annotated_image(note, attachment, imagefile,
                         photoshop_annotated=False,
                         get_path_only=False):
	##self._log.debug('')
	# Each note may have multiple attachments; match the one we've annotated by
	# filename. Each attachment is a list, starting with the original, followed
	# by each annotated version. When we find the matching attachment, we
	# append it to the end of the list
	##self app.setBusyCursor()
	##note_id = self app.context.current_note['id']
	##note = self app.find_one(note_id)

	note = base.resolve('Note', note)
	all_attachments = eval(note.attachment)
	specific_attachment_to_update = attachment
	if isinstance(specific_attachment_to_update, dict):
		specific_attachment_to_update = [specific_attachment_to_update]
	attachment = None

	for attached in all_attachments:
		if (attached[0]['thumbnail_source'] \
            == specific_attachment_to_update[0]['thumbnail_source']):
			attachment = attached
##	if not attachment:
##		self app.setArrowCursor()
##		raise Exception('dkslkdlsdlk')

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
	note.attachment = str(all_attachments)
	note.commit()

	### stupid hack
	##self app.force_reload_damnit()
	###self app.context._notes = None
	###self.signal_request_reload.emit(note_id)
	##self app.setArrowCursor()


def remove_annotated_image(note, attachment, delete=False, revert_annotations=False, commit=True):
	# This is called by NoteEditArea.delete_attachment(), revert_annotations()
	# Each Note may have multiple attachments. Each attachment is a list,
	# starting with the original, followd by each annotated version.

	# This function is a bit outdated - some arguments have no effect. Fix later

	if delete == revert_annotations:
		raise qshot.exc.ArgumentError('delete and revert_annotation have the same value')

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
