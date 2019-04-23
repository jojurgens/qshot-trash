# -*- coding: utf-8-*-
from __future__ import print_function
"""BUGS:
* When reverting/deleting attachments, doesn't update until switch entity (sometimes)
* Step not saved on Sequence notes, or not shown in grid
* Craete Note step combo not always showing steps
* q007.0_s001.0 imageviewer not showing all
* ImageViewer esc/close
* Copy/paste doesnt paste linked version
* Note step menus doesn't work on Version page, only on shot page
* Save version notes: Version not showing until whole thing reloaded
"""

import time
import datetime as dt
import warnings
import weakref
import qshot
NULL = qshot.NULL
import qshot.core
import qshot.context
import qshot.application
from qshot import Path
from qshot.qt import QtCore, QtGui

if __name__=='__main__':
	from _init_qt import _show_splashscreen
	qapp, splashscreen = _show_splashscreen('notes.jpg')
	import qshot.loggers2
	if qshot.loggers2.LOGLEVEL > qshot.loggers2._LEVELS['NAG']:
		qshot.loggers2.LOGLEVEL = qshot.loggers2._LEVELS['NAG']

import qshot.api.note as api_note
import qshot.entities.note.__init__ as note_init
import qshot.entities.note.note_sidepanel as note_sidepanel
import qshot.entities.note.note_scratch as note_scratch

from qshot.loggers2 import getLogger
_LOGNAME = note_init.getLogName(__file__)

class NoteApplicationSignals(QtCore.QObject):
	note_updated = QtCore.Signal(str, list)

class NoteContext(qshot.context.Context):
	_log = getLogger(_LOGNAME+'NoteContext')

	def __init__(self, entity, notes=None, current_note=None,
	             app=None, force_include_notes=None):
		self._log.debug('NoteContext: %s' % entity['_STR'])
		super(NoteContext, self).__init__(entity, entity['project'])
		if notes:
			raise DeprecationWarning('notes argument')

		self._notes = None
		self._open_notes   = None
		self._closed_notes = None
		assert current_note is None
		self.current_note = None
		self._force_include_notes = force_include_notes

		# Dont register Context to app, this class is recreated constantly
		self.appx = app
		isinstance(self.appx, NoteApplication)

		if entity['entity_type']=='Task':
			# hack - Must add `linked_entity` property to tasks, with entity code.
			#       This is needed by NotePanelHeader. Should be done by reader
			sourcedata = entity.copy()
			if sourcedata['shot_id']:
				sourcedata['linked_entity'] = {
		            'entity_type': 'Shot',
		            'id': sourcedata['shot_id']}
			elif sourcedata['asset_id']:
				sourcedata['linked_entity'] = {
		            'entity_type': 'Asset',
		            'id': sourcedata['asset_id']}
			else:
				qshot.RAISE_HELL('My Mommy told me not to, but I did it, I did it')

		self._log.debug('call load on NotePanel')

	def __repr__(self):
		note_ids = [n['id'] for n in self.notes]
		currr = self.current_note['id'] if self.current_note else None
		text = ("<%s(%s), # %s notes (%s) at %s>"
		        % (self.__class__.__name__, self._ID['entity'], len(note_ids), currr, hex(id(self))))
		return text

	def get_notes(self, closed=False):
		self._log.nag('Fetch notes from db (NoteApplication.find_notes_by_linked_entity)')
		notes = self.appx.find_notes_by_linked_entity(self.entity_type,
		                                             self.entity,
		                                             force_include_notes=self._force_include_notes)
		if closed:
			return notes
		else:
			return [n for n in notes if not n['closed']]

	@property
	def notes(self):
		#self._log.nag2('')
		if self._notes is None:
			self._notes = self.get_notes(closed=True)
			if self._force_include_notes:
				self._open_notes = [x for x in self._notes
				                    if not x['closed'] or x['id'] in self._force_include_notes]
			else:
				self._open_notes = [x for x in self._notes if not x['closed']]
			self._closed_notes = [x for x in self._notes if x['closed']]
		return self._notes

	def set_current_note(self, note):
		if isinstance(note, list):
			note = note[0]
		if isinstance(note, (int,long)):
			notes = [n for n in self.notes if n['id']==note]
			if notes:
				note = notes[0]
			else:
				note = None
		else:
			if note and note['id'] not in [n['id'] for n in self.notes]:
				raise qshot.exc.ArgumentError('Note %i is not among the currently loaded notes' % note['id'])
		self._log.debug('set_current_note %s' % self._note_text(note))
		self.current_note = note
		return note

	def _append_reply_to_note(self, note, reply):
		"""
		Append a reply to given `note` or `self.current_note`. This is used when
		user writes a reply, then switches to another note or entity without having
		saved first, in which case the reply is saved as part of the context switch.
		"""
		self._log.info('_append_reply_to_note %s' % self._note_text(note))
		note = note or self.current_note
		if 'replies' not in note:
			note['replies'] = []
		note['replies'].append(reply)

	def _entity_text(self):
		ent = self.entity
		return '<%s %s/%s (%s)>' % (ent['entity_type'], ent['projectname'],
		                            ent['code'], ent['id'])

	def _note_text(self, note=None):
		note = note or self.current_note
		if note:
			subject = note['subject'] or note['step']
			return 'Note %s/%s on %s' % (note['id'], subject[:66],
			                             self._entity_text())
		return 'None'

	def get_link_type(self, entity=None):
		entity = entity or self.entity
		assert entity == self.entity # fixme: would we ever want to pass entity as argument?
		entity_type = self.entity['entity_type']
		if entity_type in ('Cut', 'Version'):
			linktype = 'Shot'
		elif entity_type == 'Note':
			linktype = entity['linked_entity_type']
		elif entity_type in ('Task', 'Assetfile'):
			linktype = entity['link_type']
		else:
			linktype = entity['entity_type']
		return linktype


class NoteApplication(qshot.core.Application):
	_log = getLogger(_LOGNAME+'.NoteApplication')

	def __init__(self, parent_app=None, parent_widget=None, projectname='', id_2018=None):
		self._log.info('NoteApplication(%s, %s' % (parent_app, parent_widget))
		##assert projectname not in (None,'')
		if not projectname:
			projectname #qshot.RAISE_HELL('passed projectname to NoteApp')

		if not id_2018:
			id_2018 = (parent_app.id_2018[0], 'NoteApp-%s' % projectname)
		qshot.core.Application.__init__(self, parent_app, parent_widget, id_2018=id_2018)

		if parent_widget:
			self.signals = NoteApplicationSignals(parent_widget)
		else:
			self.signals = None

	def set_context(self, entity, force_include_notes=None, current_note=None):
		if not entity:
			self.context = None
			return
        # ---------------------------------------------------------------------
		# Dirty hack to ensure we got required data on entity. Not needed in gui
		# mode, but we do need it when running app standalone
		"""
		try:
			for k in ('code','id','projectname','project'):
				entity[k]
		except:
			from qshot.api._base import resolve_one
			entity = resolve_one(entity['entity_type'], entity)
			entity = entity.extract()
		"""
		# Quick hack. ID, HASH and STR are set in  a lot of different places.
		# We'll standardize this in Qshot 3 (2018-05-12)
		if '_STR' not in entity:
			x = {'code': entity.get('code'),
				 'id': entity.get('id'),
				 'projectname': entity.get('projectname'),
				 'type': entity.get('entity_type')}
			entity['_STR'] = u'<{type} {projectname}/{code}>'.format(**x)
		self._log.info(u'App set_context: %s' % entity['_STR'])

        # ---------------------------------------------------------------------

		self.context = NoteContext(entity, app=self,
		                           force_include_notes=force_include_notes)

		# hacky backw compatibility
		self.context.code = entity['code']
		self.context.id = entity['id']
		self.context.projectname = entity['projectname']
		return self.context

	def force_reload_damnit(self):
		self._log.debug('')
		current_note = self.context.current_note
		if current_note:
			current_note = current_note['id']
		self.context._notes = None
		self.context.current_note = None
		self.set_context(self.context.entity, current_note)

	def refresh_context(self):
		self._log.debug('Refresh Context')
		current_note = self.context.current_note
		ctx = self.set_context(self.context.entity)
		if current_note:
			ctx.set_current_note(current_note['id'])

	def find_one(self, note_id, joinedload=None):
		self._log.debug('Find one note (id: %i)' % note_id)
		from qshot.sql.model import Note
		return Note.find_one(Note.id==note_id, joinedload=joinedload)

	def create(self, **kwargs):
		"""
		Args example: ::

		 {'all_steps_hack': [{'entity_type': 'Step', 'code'='animatic', 'id': 110},
		 					{'entity_type': 'Step', 'code'='editorial', 'id': 108},
		 					...],
		  'author': u'Jo',
		  'auto_create_tasks': True,
		  'content': 'This is the main text',
		  'link_ids': 52849,
		  'link_type': 'Version',
		  'step': None,
		  'subject': u'My Funky Note',
		  'type': 'todo'}
		"""
		self._log.important('Create note %s' % unicode(kwargs)[:100])
		if kwargs.get('id'):
			raise qshot.exc.ArgumentError('Why are you passing id when creating a new note?')
		return self.SAVE(**kwargs)

	def save_reply(self, note, content, callback=None, refresh_context=True, caller=''):
		self._log.important('Save reply on %s' % self.context._note_text())
		return self.SAVE(note, content=content, save_reply=True, callback=callback,
		                 refresh_context=refresh_context, caller=caller)

	def SAVE(self, id=None, link_type=NULL, link_ids=None,
	         subject=NULL, content=NULL, status=NULL, step=NULL,
	         type=NULL, author=NULL, save_reply = False,
	         auto_create_tasks = True, all_steps_hack=None,
	         callback = None, refresh_context=True, caller='',
	         commit=True):
		self._log.important("Save Note, id:{id}, link_type:{link_type}, subject='{subject}'")
		#loc = dict((k,v) for k,v in locals().items() if v is not NULL and k!='self')
		result = note_scratch.APP_save(**locals())

		if self.signals:
			if save_reply:
				self.signals.note_updated.emit('save_reply', [result])
			elif not id:
				self.signals.note_updated.emit('create_note', [result])
			else:
				self.signals.note_updated.emit('update_note', [result])
		return result

	def _get_step_from_text(self, text, steps):
		self._log.nag(text)
		if (not steps\
		    or (' ' not in text and ':' not in text)):
			return '', None

		if ' ' not in text and ':' not in text:
			return '', None
		firstword = firstword2 = text.strip().split(' ')[0].split(':')[0].lower()
		if firstword=='clean':
			firstword2 = 'cleanup'
		if firstword=='edit':
			firstword2 = 'editorial'

		if firstword2 in [x['code'] for x in steps]:
			return firstword, [x for x in steps if x['code']==firstword2][0]
		return '', None

	def find_notes_by_linked_entity(self, link_type, linked_entity,
	                                caller='', replies=None,
	                                force_include_notes = None):
		# FixMe: This method is kind'a redundant - move functionality to api_note.find_notes_by_linked_entity
		self._log.debug('')
		if replies is True:
			self._log.warn('find_notes_by_linked_entity not implemented argument: replies')
		link_type = linked_entity['entity_type']
		if linked_entity['entity_type'] == 'Note':
			# hacky. Suppose we're on the note page
			notes = [linked_entity]
		else:
			# fottland request 2014-09-18 - show ALL notes when selecting a task,
			# not just for that task's step

			shotnotes = (self.window.show_shotnotes_checkBox.isChecked()
		                 if link_type=='Sequence' else False)

			notes = api_note.find_notes_by_linked_entity(
			    link_type, linked_entity,
			    caller=caller, extract=True,
			    force_include_notes = force_include_notes,
			    include_shotnotes_with_sequence = shotnotes)

		for n in notes:
			for k in ('versions','tasks','assetfiles'):
				if n.get(k):
					n['content'] = n['content'] or ''
		return notes

	def open_note(self):
		self._log.debug('')
		from qshot.sql.model import Note
		note = self.context.current_note # rollbar
		note_id = note['id'] # rollbar

		if (self.context.entity['entity_type']=='Shot'
		    and note['linked_entity_type']=='Sequence'):
			if not self.show_question(
			    ('This is a sequence note that is showing on all shots in the sequence. '
			     ' If you open it, it will be opened on all other shots in the same'
			     ' sequence as well. Do you wish to continue?'), 'Warning'):
				return

		note = self.find_one(note_id)
		note.closed = False
		note.commit()

		self.set_context(self.context.entity, note.extract())
		return self.context.current_note
	def close_note(self, note=None):
		self._log.debug('')
		from qshot.sql.model import Note
		note = self.context.current_note
		note_id = note.get('ID', note['id']) # rollbar

		if (self.context.entity['entity_type']=='Shot'
		    and note['linked_entity_type']=='Sequence'):
			if not self.gui.show_question(
			    ('This is a sequence note that is showing on all shots in the sequence. '
			     ' If you close it, it will be closed on all other shots in the same'
			     ' sequence as well. Do you wish to continue?'), 'Warning'):
				return

		note = self.find_one(note_id)
		note.closed = True
		note.commit()

		if self.signals is not None:
			self.signals.note_updated.emit('closed', [note])

		force_include = [note.id]
		if self.context._force_include_notes:
			force_include.extend(self.context._force_include_notes)
		self.set_context(self.context.entity, self.context.current_note,
		                 force_include_notes=force_include)
		return self.context.current_note

	def play(self):
		note = self.context.current_note
		if note.get('assetfiles'):
			# This overlaps with notewidgets.ThumbnailButton.onClicked
			# Refactor needed
			import qshot.entities.assetfile.page.gallery_viewer as viewer
			viewer.load(self.window, note['assetfiles'])
		elif note.get('versions'):
			version = note['versions'][0]
			import qshot.fs as fs
			versionpath = fs.versionpath(version)
			import qshot.lib.helpers as h
			self.gui.setBusyCursor(restore=1000)
			h.subprocess(r'c:\qvisten_pipeline\programfiles\rv\bin\rv.exe -play "%s"' % versionpath)
		else:
			raise Exception('play what')

	def send_note_mail(self, recipients, comment='', qt_widget=None, callback=None, error_callback=None):
		try:
			import qshot.api.mail as mail
			mailer = mail.send_note_mail(self.context.current_note, recipients,
				                         qt_widget = qt_widget,
				                         callback = callback,
				                         error_callback = error_callback,
				                         comment = comment)
			return mailer
		except Exception as err:
			self.gui.show_error("Sending mail failed.")


	def connect_signals_2018(self, name, signal):
		"""Just trying this out"""
		func = getattr(self, name, None)
		if func is None:
			raise ArithmeticError('No signal')
		signal.connect(lambda x: func(**x))


def __send_reply_mail(note, reply_text, reply_id, widget=None):
	self._log.info('')
	import qshot.entities.user.find as find_user
	users = dict((usr['shortname'], usr)
                 for usr in find_user.CachedQueries().users)
	note_author = users.get(note['author'])
	if not note_author:
		return
	note_author_mail = 'jojurgens@gmail.com'

	SUBJECT = '%s replied to note on %s %s - %s' % (qshot.LoggedInUser.name.capitalize(),
                                                     note['linked_entity_type'],
                                                     note['link_code'],
                                                     note['subject'])
	self
	data = note.copy()
	data.update({
        'reply_text': reply_text,
        'reply_id': reply_id})

	BODY = u"""
        {reply_text}<br>
        <br>
        <hr>
        <br>
        <h3>Original Note:</h3>
        {subject}<br>
        {author}, {created_at}<br>
        <br>
        <br>
        {content}
        <hr>
        <font color=grey><i>Don't delete this line when replying:<br>
        note.id:{id},reply.id:{reply_id}</i></font>

        """.format(**data)

	mail = {
        'recipient':  note_author_mail,
        'author':     qshot.LoggedInUser.name.capitalize(),
        #'attachments': attachments,
        'subject':    SUBJECT,
        'text':       BODY,
        'data':       BODY
    }
	if widget:
		from qshot.apps.bug_report.bug_report_scratch import SendMailThread
		self.send_mail_thread = SendMailThread(self, **mail)
		self.send_mail_thread.start()
	else:
		raise Exception('reply mail')


class NoteGuiApp(NoteApplication):
	# Subclass of NoteApplication that is used when running in gui mode.
	# This is *not* the same as `qshot.core.application.Gui` - which is a
	# collection of gui related methods owned by the app

	_log = getLogger(_LOGNAME+'NoteGuiApp')

	def __init__(self, config_page=None, parent_app=None,
	             parent_widget=None, projectname='', id_2018=None):
		super(NoteGuiApp, self).__init__(parent_app, parent_widget, projectname, id_2018)
		self._threads = []
		self.config_page = config_page
		self.attachments = Attachments(self)

	def build(self, parent):
		self._log.debug('')
		tm = time.time()
		import qshot.entities.note.note_sidepanel as note_sidepanel
		self.window = note_sidepanel.NoteWidget(parent, APPX=self,
		                                        config_page = self.config_page)
		self.window.note_signal.connect(lambda *x: self.execute_command(*x))
		self.window.box.note_signal.connect(lambda *x: self.execute_command(*x))
		self.form = self.window.box
		self._log.info('Built Notepanel in %s' % round(time.time()-tm, 3))

		return self.window

	def set_context(self, entity,
	                current_note = None,
	                refresh_gui = True,
	                force_refresh_gui = False,
	                force_include_notes = None):
		if entity=='NO_NOTES_CLEAR_PANEL': # hack, obviously
			self.clear_context()
			return

		isinstance(self.window, note_sidepanel.NoteWidget)

		if self.window and not force_refresh_gui:
			# Save note/reply if required
			if self.window.form.checkForUnsavedChanges():
				return

		if hasattr(self.window,'show_closed_notes_checkBox'):
			show_closed = self.window.show_closed_notes_checkBox.isChecked()
		else:
			show_closed = True

		# Call the main set_context method
		NoteApplication.set_context(self, entity) # super
		ctx = self.context

		# Set the current note on context. This doesn't serve any purpose
		# when not running in gui
		self._log.debug('Start loading context in gui')
		if current_note:
			ctx.set_current_note(current_note)
		elif ctx.notes:
			notes = sorted(ctx.notes, key=lambda x: x['created_at'])
			if notes:
				# Again, this is mainly useful in a gui context: When setting
				# the current note, we don't want to set a closed note as current
				# unless closed notes are currently displayed in gui
				if show_closed:
					ctx.set_current_note(notes[-1])
				else:
					open_notes = [x for x in notes if not x['closed']]
					if open_notes:
						ctx.set_current_note(open_notes[-1])
					else:
						ctx.set_current_note(None)
			else:
				ctx.set_current_note(None)
		else:
			ctx.set_current_note(None)

		# TODO: Move the rest to NoteGui when done
		# TODO: Select correct row after toggling showing closed notes
		if (refresh_gui or force_refresh_gui) and self.window:
			tm = time.time()

			notes = ctx.notes if show_closed else ctx._open_notes
			self._log.debug('Found %i notes to show in gui. Showing closed notes: %s'
			                % (len(notes), show_closed)) # debug log helper
			if notes:
				self.load_gui(notes=notes, panel=True, grid=True,
				              form=True, caller='set_context')
			else:
				self.window.clearWholeShit(caller='set_current_note')
			# Always populate the stepCombo in NewNoteForm - whether we have a note or not
			self.form.gui.combo_step.populate(ctx)

			self.window.headerWidget.setText(ctx.entity_type, ctx.entity) # setEntity
			self.window._refreshClosedNotesCheckbox(len(ctx._closed_notes))
			self._log.debug('Finished loading context in gui in %0.3f seconds' % (time.time()-tm))
		return ctx

	def set_current_note(self, note):
		# Save note/reply if required
		if self.window.form.checkForUnsavedChanges():
			return
		self._log.debug('')
		self.context.set_current_note(note)
		if not note:
			self.window.box.clearNoteEdit()
		else:
			self.load_gui(form=True, caller='set_current_note')

	def load_gui(self, panel=False, grid=False, form=False,
	             caller='', force_refresh_gui=False, notes=None):
		self._log.debug("App.load_gui panel=%s, grid=%s, form=%s, caller=%s'" \
                        % (panel, grid, form, caller))
		self.window.setBusy(True)
		if panel:
			self._log.important('Load NotePanel - context: %s' % self.context)
			self.window.loadNotePanel2(self.context)
		if grid:
			self._log.debug('Call loadNotesGrid2 (%i notes)' % len(notes))
			self.window.noteGrid.loadNotesGrid2(notes,
			                                self.context.current_note)
		if form:
			self._log.debug('Call loadNoteForm2: %s' % self.context._note_text())
			self.window.form.loadNoteForm2(self.context,
                                           force_refresh_gui=force_refresh_gui)
		self.window.setBusy(False)

	def execute_command(self, what, args):
		self._log.info("execute_command '%s' %s" % (what, unicode(args)[:100]))
		what = _camel_to_snake(what)
		if what=='copy_note':
			self.copy_note()
		elif what=='paste_note':
			self.paste_note()
		elif what=='paste_image':
			self.attachments.paste_image()
		elif what=='paste_image_with_warning':
			self.attachments.paste_image(silent=False)
		elif what=='restart_app':
			self.restart_app()
		elif what=='open_note':
			self.open_note()
		elif what=='close_note':
			self.close_note()
		elif what=='toggle_show_closed':
			self.refresh_context()
		elif what=='refresh_context':
			self.refresh_context()
		elif what=='set_current_note':
			self.set_current_note(args)
		elif what=='save_reply':
			self.SAVE(save_reply=True, **args)
		elif what=='remove_attachment':
			self.attachments.remove(**args)
		elif what=='show_scribble':
			self.attachments.show_scribble(**args)
		elif what=='revert_annotations':
			self.attachments.revert_annotations(**args)
		elif what=='show_in_viewer':
			self.attachments.show_in_viewer(**args)
		elif what=='play_version':
			self.attachments.play_version(**args)
		else:
			super(NoteGuiApp, self).execute_command(what, args)

	def clear_context(self, refresh_gui=True):
		# todo: Check if we need saving
		NoteApplication.clear_context(self) # super
		if refresh_gui:
			# NO you twat, there's still an entity that we want to be able
			#to write notes on, so don't clear whole thing
			self.window.clearWholeShit()
##			# Hack: loadingGrid_blockSignals prevents NoteWidget._onGridSelectionChanged()
##			#       from firing set_current_note so that we end up with multiple calls
##			self.window.loadingGrid_blockSignals = True
##			self.window.noteGrid.clear()
##			self.window.box.clearNoteEdit(force_refresh_gui=True)
##			# clear clearNoteEdit does this: self.window.box.set_create_note_mode('no_notes', 'NoteWidget.load 2')
##			del(self.window.loadingGrid_blockSignals)

	def copy_note(self):
		self._log.info('')
		from qshot.qt import QtGui,QtCore,Qt

		form = self.form
		if not form._note_values:
			self.show_info('No note selected')
			return

		data = dict((x, self.context.current_note.get(x))
		            for x in ('subject', 'content', 'type', 'step',
		                      'attachment', 'author', 'status', '_thumbnail'))

		clipboard = QtGui.QApplication.clipboard()
		text = u'{subject}\n{content}'.format(**data)
		clipboard.setText(text)

		if not isinstance(data['step'], basestring):
			copied_note['step'] = copied_note['step']['code']

		pastefile = Path.gettempdir().mkfile('qshot_note_paste').write(data, pickle=True)

		check_paste = pastefile.read(pickle=True)
		if check_paste != data:
			raise qshot.exc.QshotError('saved paste doesnt match copied note')

	def _i_haz_paste_lol(self):
		try:
			pasta = Path.gettempdir() / 'qshot_note_paste'
			if pasta.exists():
				mod = pasta.modified().datetime
				if (dt.datetime.now() - mod).seconds > (60*60*8):
					# Ignore the file if it's more than 8 hours old
					pasta.remove()
					return None
				return pasta.read(pickle=True)
			return None
		except:
			return None

	def paste_note(self):
		self._log.info('')
		form = self.form
		data = self._i_haz_paste_lol()
		if not data:
			self.show_warning('Could not find any paste data')
			return

		# Remove attachments, and recreate them afterwards
		attachments = data.pop('attachment', None)

		data = dict((k,data[k]) for k in ('subject','content','status','step','type') if k in data)
		linked = self.context.entity

		note = self.SAVE(id = None,
		                 link_type = linked['entity_type'],
		                 link_ids = [self.context.entity['id']],
		                 auto_create_tasks = True, **data)

		if attachments:
			for att in attachments:
				path = att[-1]['thumbnail_source']
				if Path(path).exists():
					self.attachments.attach_image(path)

	def restart_app(self):
		self._log.info('')
		current = self
		import qshot.entities.note.note_application as note_application
		reload(note_application) # ok

		app = note_application.NoteGuiApp()
		for k in app._preserve_attrs:
			setattr(app, k, getattr(current, k))
		current.window.NoteApp = app
		current.form.NoteApp = app

		if app._parent_widget:
			app._parent_widget.appx = app

		for widget in app.registry.connected_widgets_list:
			if hasattr(widget, 'note_signal'):
				widget.note_signal.disconnect()
				widget.note_signal.connect(lambda *x: app.execute_command(*x))
		current.__dict__ = {}
		return app


class Attachments(object):
	_log = getLogger(_LOGNAME+'.Attachments')

	def __init__(self, app):
		self.app = app # APP OK 2018-10-27
		isinstance(app, NoteApplication)

	def attach_image(self, filepath):
		self._log.info(filepath)
		gui = self.app.window

		if (not self.app.context.current_note
		    or not self.app.context.current_note['id']):
			from qshot.qt import QtGui, QtCore, Qt
			QtGui.QMessageBox.information(gui, 'Note not saved',
				                          'Notes must be saved before images can be added to them',
				                           QtGui.QMessageBox.Ok)
			return

		note_id = self.app.context.current_note['id'] # rollbar

		import qshot.qt.widgets.dialogs as qt_dialogs
		if not qt_dialogs.filepath_unicode_check(gui, filepath):
			return
		self.app.gui.setBusyCursor()

		api_note.attach_image(note = self.app.context.current_note,
		                      filepath = filepath,
		                      error_callback = self.app.gui.show_error,
		                      photoshop_annotated = False,
		                      metadata = None)
		self.app.force_reload_damnit()
		self.app.gui.setArrowCursor()

	def show_scribble(self, attachment):
		import qshot.qt.scribble as scribble
		sourcefile = attachment[0]['thumbnail_source']
		self.scribbleWindow = scribble.ScribbleWindow(None, sourcefile, doSaveFile=False)
		self.scribbleWindow.show()
		self.scribbleWindow.signal_saveFile.connect(
		    lambda: self.save_annotated_image(self.scribbleWindow, attachment[0]))

	def save_annotated_image(self, scribbleWindow, attachment):
		self._log.debug('')
		self.scribbleWindow.hide()
		# Each note may have multiple attachments; match the one we've annotated
		# by filename. Each attachment is a list, starting with the original,
		# followed by each annotated version. When we find the matching attachment,
		# we append it to the end of the list
		self.app.gui.setBusyCursor()
		filepath = api_note.save_annotated_image(self.app.context.current_note,
	                                             attachment, '',
	                                             get_path_only = True)

		scribbleWindow.scribbleArea.saveImage(filepath, 'png')
		api_note.save_annotated_image(self.app.context.current_note,
	                                  attachment, filepath)
		##	note_id = self.app.context.current_note['id']
		##	note = self.app.find_one(note_id)
		##		self.app.setArrowCursor()
		##		                               self.app.context.current_note['projectname'],
		##		                               self.app.context.current_note['id'],
		self.app.force_reload_damnit()
		self.app.gui.setArrowCursor()

	def revert_annotations(self, attachment):
		self._log.info('')
		if self.app.window:
			msg = ('Are you sure you want to restore the original version'
			       ' of this image without annotations?')
			reply = self.app.gui.show_question2(msg, 'Restore original',
			                                    move_to_cursor=True)
			if reply == QtGui.QMessageBox.No:
				return

		self.app.gui.setBusyCursor()
		note_id = self.app.context.current_note['id'] # rollbar
		api_note.remove_annotated_image(self.app.context.current_note,
		                                attachment, revert_annotations=True)
		self.app.refresh_context()
		self.app.gui.setArrowCursor()

	def remove(self, attachment):
		self._log.info('')
		if self.app.window:
			msg = 'Are you sure you want to remove this attachment?'
			reply = self.app.gui.show_question2(msg, 'Delete attachment',
			                                    move_to_cursor=True)
			if reply == QtGui.QMessageBox.No:
				return
		self.app.gui.setBusyCursor()

		note_id = self.app.context.current_note['id']
		api_note.remove_annotated_image(note_id, attachment, delete=True)
		self.app.refresh_context()
		self.app.gui.setArrowCursor()

	def paste_image(self, silent=True):
		mimedata = QtGui.QApplication.clipboard().mimeData()
		if mimedata.hasImage():
			path = (Path().tempdir() / 'pasted_image.png').append_date(now=True)
			image = QtGui.QApplication.clipboard().image()
			image.save(path)
			imagepaths = [path]
		elif mimedata.hasUrls():
			imagepaths = [url.toLocalFile() for url in mimedata.urls()]
		else:
			if not silent:
				self.app.gui.show_warning('No image found in memory')
			return

		self.app.gui.setBusyCursor(10000)
		for path in imagepaths:
			self.attach_image(path)
		self.app.gui.setArrowCursor()

	def screengrab(self, *x):
		self._log.debug('')
		def callback(self, images):
			self.attach_image(images[-1])
			for image in map(Path, images):
				image.remove()
		import qshot.qt.tank.screen_grab as tankthumb
		dlg = tankthumb.ScreenGrabDialog(self.app.window, restrict_16_9=False)
		dlg.grabbedImages.connect(lambda images: callback(self, images))
		dlg.capture()
		dlg.exec_()

	def show_in_viewer(self, mediaItems, startAt):
		import qshot.entities.assetfile.page.gallery_viewer as viewer
		viewer.load(self.app.window, mediaItems, startAt,
		            showGalleryStatusWidgets=False)

	def play_version(self, version):
		import qshot.gui.pages.playback as playback
		rv = playback.do_rv('Version', [version],
		                    self.app._parent_app.global_config['playback'],
		                    self.app.gui.show_error)
		if rv:
			rv.play()


def _camel_to_snake(name):
	""" http://stackoverflow.com/questions/1175208/elegant-python-function-to-convert-camelcase-to-snake-case """
	import re
	s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
	return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()


class _NoteDemoDialog(QtGui.QDialog):
	def __init__(self, parent=None):
		super(NoteDemoDialog, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		self.gui = _NoteDemoWindow(self)
		lay.addWidget(self.gui)


class _NoteDemoWindow(QtGui.QWidget):
	_showDebugWidget = False
	def __init__(self, parent=None, app=None, config_page=None, showToc=True):
		super(_NoteDemoWindow, self).__init__(parent)
		self.appOld = NoteGuiApp(parent_widget=self, config_page=config_page,
		                         projectname='kutoppen',
		                         id_2018=[qshot.__id2__, 'NoteDemo'])
		try:
			self.appOld.gui.window = self
		except AttributeError:
			self.appOld.window = self

		self.config_page = config_page

		self.noteWidget = self.appOld.build(self)

		lay = QtGui.QHBoxLayout(self)
		if showToc:
			self.addToc()
			lay.addWidget(self.tocWidget)
		lay.addWidget(self.noteWidget)
		#self.appOld.restoreSettings()
		self.setWindowTitle('Note Browser')

		for hotkey, callback in [
	        ('Ctrl+S',      'Save Note'),
	        ('Ctrl+N',      'Create Note'),
	        ('Ctrl+K',      'Close Note'),
	        ('Ctrl+R',      'Reply'),
	        ('Ctrl+G',      'Focus Grid'),
	        ('Ctrl+E',      'Focus Subject Line')]:
			action = QtGui.QAction(self)
			action.setShortcut(hotkey)
			action.triggered.connect(lambda x, k=hotkey:
		                             self.noteWidget._on_hotkey_pressed(k))
			self.addAction(action)

	def addToc(self):
		import qshot.qt.projexui.xtreewidget as xtreewidget
		self.tocWidget = xtreewidget.assetList(self, self.config_page['projectname'],
		                                       cached=False)
		self.tocWidget.setMinimumWidth(150)
		self.tocWidget.setMaximumWidth(200)
		self.tocWidget.itemClicked.connect(self.onTocClicked)

	def onTocClicked(self, item, colnum):
		print(item.text(colnum))
		entity = item.data(0, 0)
		self.appOld.set_context(entity, refresh_gui=True)


def demoWindow():
	from qshot.qt import QtGui, QtCore, Qt
	from qshot.qt.darkscheme import applyScheme
	import qshot.qt.qthelpers as qth
	from qshot.application import QshotApp
	import qshot.icons2 as qicons

	config_page = {'app_id': ('qScripts', 'qShot_2.3'),
	               'gridConfig': {'enableDragXXX': True,
	                              'initialView': '',
	                              'thumbnailRatio': 1.7777777699999999},
	               'name': 'NotePanel',
	               'page_type': 'Shot',
	               'projectname': 'kutoppen',
	               'objectName2018': '3ie39w3uidj'
	               }

	def on_note_updated(action, note):
		print('on_note_updated', action, note)
		dhdh = 1021

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

	demoWidget = _NoteDemoWindow(None, config_page=config_page)
	demoWidget.resize(500,1000)
	demoWidget.move(100,50)
	demoWidget.appOld.signals.note_updated.connect(lambda *x: on_note_updated(*x))
	qth.addWidgetToolTips(demoWidget)
	applyScheme(demoWidget, style='Plastique')
	demoWidget.show()
	qapp.exec_()


if __name__=='__main__':
	demoWindow()
