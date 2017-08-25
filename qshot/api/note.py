# -*- coding: utf-8-*-
__all__ = ['create', 'set_step', 'attach_image', 'modify_attachments',
           'find_notes_by_linked_entity']
import sys
import qshot
import qshot.config as CONFIG
import qshot.sql.model as m
import qshot.api._base as base
Note = m.Note
from qshot import Path

_logger = base.register_logger(base.get_logname(__file__))
DEBUG = _logger.debug
CRITICAL = _logger.critical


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
        shots          = None,
        tasks          = None,
        ticket         = False,

        auto_create_tasks = False, # project, shot, asset, task
        commit = True):
	'''Creates a Note.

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

	CRITICAL('create NOTE')
	if assets and shots:
		raise Exception(u'cannot link to åssets and shøts at the same time')

	# todo: if step AND tasks: check match
	args = locals().copy()

	if not subject and not content:
		raise ValueError('Subject and content fields are empty')

	import qshot.lib.helpers as h
	code = subject and h.str_safe(subject) or h.str_safe(content)
	code = code[:255]
	DEBUG("set code: '%s'"%code)


	links = []
	# get database records for passed entities (may be list of ints or dicts)
	assets = base.resolve_entities('Asset', assets, project)
	shots  = base.resolve_entities('Shot',  shots, project)
	tasks  = base.resolve_entities('Task',  tasks, project)
	project = base.resolve_entity('Project', project)

	#if type=='sticky':
	#	_check_sticky_count(assets, shots, tasks)

	for name, things in [('asset',assets), ('shot',shots),('tasks',tasks)]:
		if len(things)>1:
			raise NotImplementedError(
			    'Notes can be linked to one %s only for the time being'%name)

	if tasks and tasks[0].link_type!='stupid_tasknote_hack'\
	   and not assets and not shots:
		# try to figure out shot or asset based on what the task is linked to
		if len(tasks)==1:
			linked = tasks[0].get_linked()
			if linked and linked.entity_type=='Shot':
				shots = [linked]
			elif linked and linked.entity_type=='Asset':
				assets = [linked]
			else:
				raise ValueError('Unable to resolve linked entity')

	if not any([ticket, assets, shots, tasks]):
		if CONFIG.IS_DEV:
			raise ValueError(u'Note must be linked to an asset or a shot')
		else:
			print ValueError(u'Note must be linked to an asset or a shot')
##	if assets:
##		linked = NOTE.assets = assets
##		NOTE.linked_entity_type = 'Asset'
##		NOTE.link_code = ','.join([x.code for x in assets])
##	elif shots:
##		linked = NOTE.shots = shots
##		NOTE.linked_entity_type = 'Shot'

	NOTE = m.Note(code=code)

	if tasks and tasks[0].link_type=='stupid_tasknote_hack':
		NOTE.link_code = tasks[0]['code']
		NOTE.tasks = tasks
	elif not ticket:
		if assets:
			linked = NOTE.assets = assets
			#NOTE.linked_entity_type = 'Asset'
			#NOTE.link_code = ','.join([x.code for x in assets])
		elif shots:
			linked = NOTE.shots = shots
			#NOTE.linked_entity_type = 'Shot'
		else:
			raise ValueError(u'Note must be linked to an asset or a shot')

	#if not ticket:
		NOTE.link_code = ','.join([x.code for x in linked])
		NOTE.linked_entity_type = linked[0]['entity_type']

		# SET PROJECT
		if not project:
			if len(linked) != 1:
				raise ValueError(('Can only auto set project when Note is linked '
					              'to a single entity'))
			project = linked[0].project
		elif project != linked[0].project:
			raise Exception('project mismatch')
		NOTE.project = project


		# if tasks arent passed BUT step is, auto link to corresponding task
		# lots of issues here once we start suipporting multople tasks per step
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

	if author is not None \
	   and (hasattr(author, 'shortname') or isinstance(author, dict)):
		NOTE.author = author['shortname']
	else:
		NOTE.author = author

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

##def filepath_unicode_check(widget, path):
##	#LOG('')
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
##		return False
##	return True


def find_notes_by_linked_entity(link_type,
                                parent_entity,
                                extract=False,
                                caller='',
                                return_query=False):
	'''Helper function to find notes by the ProjectEntities or tasks that they're linked to'''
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

	query = Note.query()\
                    .join(table.notes)\
                    .filter(table.id==linked_id)

	result = query.all()
	if return_query:
		return query
	elif extract:
		return [x.extract() for x in query.all()]
	else:
		return query.all()




##	import imp, sys
##	import qshot
##	test = imp.load_module('test', *imp.find_module('api_note', [qshot.testdir]))
##	test._run()
