from qshot.qsix import basestring, unicode, long, reload, map2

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
import qshot
NULL = qshot.NULL
import qshot.core
import qshot.core.context
import qshot.application
from qshot import Path
from qshot.qt import QtCore, QtGui, qthelpers as qth
import qshot.config.environment as qenv

if __name__=='__main__':
	from _init_qt import _show_splashscreen
	qapp, splashscreen = _show_splashscreen('notes.jpg')
	from qshot import loggers
	loggers.QSHOT_LOGGER.setLevel(loggers.NAG)

import qshot.api.note as api_note
import qshot.entities.note.__init__ as note_init
from qshot.entities.note import Constants as c
import qshot.entities.note.note_sidepanel as note_sidepanel
import qshot.entities.note.note_save as note_save

from qshot import loggers
_NOTES_LOGNAME = note_init._getLogName(__file__)

class NoteApplicationSignals(QtCore.QObject):
	"""
	Class that defines custom Qt signals for the Note Application.

	Attributes:
	    note_updated (QtCore.Signal): Signal emitted when a note is updated.
	        The signal sends a string message and a list of notes.
	"""
	note_updated = QtCore.Signal(str, list)

class NoteContext(qshot.core.context.Context):
	"""
	The Context is used throughout the application to keep track of the
	current entity (the parent of all the notes currently being displayed -
	e.g., task, shot) and all notes associated with it. All access of the
	current parent entity and its notes throughout the app is done by using
	the context's copy of this data.

	When an entity is selected in the parent gui (usually the QShot
	main window), the context is updated to reflect the new entity, and its
	notes are loaded from the database.

	Note (ha!) that `NoteContext` fetches notes from the database on its own,
	whereas creating and updating notes is done by the NoteApp. This may a
	bit too much responsibility for a context object to handsle, so we may
	change this in the futire.

	Upon initial creation, the context's `current_note` value is set to None.
	This value is set to a specific note when one is selected in the gui.

	**Parameters:**

	-   `entity`: The entity (e.g., task, shot) associated with the notes.
	-   `notes` (_deprecated_): A list of note dicts.
	-   `current_note`: The currently selected note.
	-   `app`: Reference to the parent application.
	-   `force_include_notes`: List of note IDs to forcefully include.
	-   `show_shotnotes`: Whether to display shot notes.

	"""
	_log = loggers.getLogger(_NOTES_LOGNAME+'NoteContext')

	def __init__(
	        self, entity,
	        notes=None,  # type: list[dict]
	        current_note=None, # type: dict
	        app=None, # type: NoteApplication | NoteguiApp
	        force_include_notes=None, # type: list[int]
	        show_shotnotes = False
	    ):
		"""
		Parameters:
		    entity (dict): The entity (e.g., Task, Shot, Asset) associated with the notes.
		    notes (list[dict], optional): Deprecated. Initial list of notes.
		    current_note (dict, optional): The note currently being viewed or edited.
		    app (NoteApplication, optional): Reference to the parent NoteApplication.
		    force_include_notes (list[int], optional): List of note IDs to include even if they are closed.
		    show_shotnotes (bool, optional): Whether to include shot notes in the context.
		"""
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
		self._show_shotnotes = show_shotnotes

		# Don't register Context to app; this class is recreated constantly
		self.appx = app # type: NoteApplication

		# If the entity is a Task, add a 'linked_entity' property to link it to a Shot or Asset
		if entity['entity_type']=='Task':
			# Hack - Must add `linked_entity` property to tasks, with entity code.
			#       This is needed by NotePanelHeader. Should be done by reader
			sourcedata = entity.copy()
			if sourcedata['shot_id']:
				# Link to Shot
				sourcedata['linked_entity'] = {
		            'entity_type': 'Shot',
		            'id': sourcedata['shot_id']}
			elif sourcedata['asset_id']:
				# Link to Asset
				sourcedata['linked_entity'] = {
		            'entity_type': 'Asset',
		            'id': sourcedata['asset_id']}
			else:
				# Raise an error if no linked entity is found
				qshot.RAISE_HELL('My Mommy told me not to, but I did it, I did it')

		# Hacky backward compatibility
		self.code = entity['code']
		self.id = entity['id']
		self.projectname = entity['projectname']

		self._log.nag('call load on NotePanel')

	def __repr__(self):
		"""
		Returns a string representation of the NoteContext instance,
		including entity id, number of notes, current note id, and memory address.
		"""
		note_ids = [n['id'] for n in self.notes]
		currr = self.current_note['id'] if self.current_note else None
		text = ("<%s(%s), # %s notes (%s) at %s>"
		        % (self.__class__.__name__, self._ID['entity'], len(note_ids), currr, hex(id(self))))
		return text

	def get_notes(self, closed=False):
		"""
		Fetches notes associated with the entity from the database.

		Parameters:
		    closed (bool): If True, includes closed notes; otherwise, only open notes.

		Returns:
		    list: A list of note dicts.
		"""
		self._log.nag('Fetch notes from db (NoteApplication.find_notes_by_linked_entity)')
		# Oh noes, the context is child of the app, but to find notes it
		# executes a method ON the app. How utterly unfunny :-(

		if self.entity_type=='PlayItem':
			# If the entity is a PlayItem, find notes on the associated Version
			linked_entity = {
			    'entity_type': 'Version',
			    'id': self.entity['version_id'],
			}
			if self.entity['shot_id']:
				# Add shot_id if available
				linked_entity['shot_id'] = self.entity['shot_id']
			else:
				# If shot_id is missing, use the version's shot_id
				linked_entity['shot_id'] = self.entity['version']['shot_id']

			# Fetch notes linked to the Version

			notes = self.appx.find_notes_by_linked_entity(
			    'Version', linked_entity,
			    show_shotnotes = self._show_shotnotes,
			    force_include_notes = self._force_include_notes
			)
		else:
			# Fetch notes linked to the entity
			notes = self.appx.find_notes_by_linked_entity(
			    self.entity_type,
			    self.entity,
			    show_shotnotes = self._show_shotnotes,
			    force_include_notes = self._force_include_notes
			)

		if closed:
			# Return note, whether they\re closed or not
			return notes
		else:
			# Filter out closed notes
			return [n for n in notes if not n['closed']]

	@property
	def notes(self):
		"""
		Property that lazily loads and caches all notes associated with the entity.

		Returns:
		    list: A list of all notes, including closed ones.
		"""
		# If notes haven't been loaded yet, fetch them
		#self._log.nag2('')
		if self._notes is None:
			self._notes = self.get_notes(closed=True)
			if self._force_include_notes:
				# Include forced notes even if they are closed
				self._open_notes = [x for x in self._notes
				                    if not x['closed'] or x['id'] in self._force_include_notes]
			else:
				# Only include open notes
				self._open_notes = [x for x in self._notes if not x['closed']]
			# Store closed notes separately
			self._closed_notes = [x for x in self._notes if x['closed']]
		return self._notes

	def set_current_note(self, note):
		"""
		Sets the current note in the context.

		Parameters:
		    note: The note to set as current. Can be a note dict,
		          a list containing one note, or a note id.

		Returns:
		    dict or None: The note that was set as current, or None if not found.
		"""
		# If note is a list, take the first element
		# If note is an integer (id), find the corresponding note
		# If note is provided but not in the current notes, raise an error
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

		# Set the current note
		self.current_note = note
		return note

	def _append_reply_to_note(self, note, reply):
		"""
		Append a reply to the given `note` or `self.current_note`.

		This is used when the user writes a reply, then switches to another
		note or entity without having saved first, in which case the reply
		is saved as part of the context switch.

		Parameters:
		    note (dict): The note to which the reply should be appended.
		    reply (str): The reply content.
		"""
		self._log.info('_append_reply_to_note %s' % self._note_text(note))

		# Use current_note if no note is passed in arguments
		note = note or self.current_note

		# Initialize the 'replies' list if it doesn't exist
		if 'replies' not in note:
			note['replies'] = []
		# Append the reply to the note
		note['replies'].append(reply)

	def _entity_text(self):
		"""
		Generates a textual representation of the entity for logging or display purposes.
		"""
		ent = self.entity
		return '<%s %s/%s (%s)>' % (ent['entity_type'], ent['projectname'],
		                            ent['code'], ent['id'])

	def _note_text(self, note=None):
		"""
		Generates a textual representation of a note for logging or display purposes.
		"""
		note = note or self.current_note
		if note:
			subject = note['subject'] or note['step']
			return 'Note %s/%s on %s' % (note['id'], subject[:66],
			                             self._entity_text())
		return 'None'

	def get_link_type(self, entity=None):
		"""
		Determines the link type for the given entity.

		Parameters:
		    entity (dict, optional): The entity to evaluate. Defaults to `self.entity`.

		Returns:
		    str: The link type (e.g., 'Shot', 'Asset', 'Version').
		"""
		entity = entity or self.entity

		assert entity == self.entity # fixme: would we ever want to pass entity as argument?
		entity_type = self.entity['entity_type']

		# Determine the link type based on entity_type
		if entity_type in ('Cut', 'Version'):
			linktype = 'Shot'
		elif entity_type == 'Note':
			linktype = entity['linked_entity_type']
		elif entity_type in ('Task', 'Assetfile'):
			linktype = entity['link_type']
		else:
			linktype = entity['entity_type']
		return linktype

	def _debug_info(self):
		"""
		Provides debugging information about the context.
		"""
		return {
		    '# context': repr(self),
		    '# context.entity': qshot._entity_hash(self.entity),
		    '# context.current_note': qshot._entity_hash(self.current_note)
		}

##if 'wqddwdwd' in __file__.lower():
##	from .note_application_2024 import BaseApp
##else:
##BaseApp = qshot.core.Application

class NoteApplication(qshot.core.Application):
	"""
	Main application class for managing notes.

	Provides core functionalities for creating, saving, and retrieving notes,
	as well as handling context changes and integrating with gui components.

	Parameters:
	    parent_app (Application, optional): The parent application instance.
	    parent_widget (QWidget, optional): The parent widget in the gui.
	    projectname (str, optional): The name of the project.
	    id_2018 (tuple, optional): Identifier for the application instance.
	"""
	_log = loggers.getLogger(_NOTES_LOGNAME+'.NoteApplication')

	def __init__(self, parent_app=None, parent_widget=None, projectname='', id_2018=None):
		self._log.info('NoteApplication(%s, %s' % (parent_app, parent_widget))
		##assert projectname not in (None,'')


		if not id_2018:
			id_2018 = (parent_app.id_2018[0], 'NoteApp-%s' % projectname)
		super(NoteApplication, self).__init__(parent_app, parent_widget, id_2018=id_2018)
		self._show_shotnotes = False

	def set_context(self, entity, force_include_notes=None, current_note=None):
		"""
		Sets the context for the application with the given entity.

		Parameters:
		    entity (dict): The entity to set as the context.
		    force_include_notes (list[int], optional): List of note IDs to include even if they are closed.
		    current_note (dict or int, optional): The current note to set.
		"""
		# If no entity is provided, clear the context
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
		# Quick hack. id, HASH and STR are set in  a lot of different places.
		# We'll standardize this in Qshot 3 (2018-05-12)
		if '_STR' not in entity:
			x = {'code': entity.get('code'),
				 'id': entity.get('id'),
				 'projectname': entity.get('projectname'),
				 'type': entity.get('entity_type')}
			entity['_STR'] = u'<{type} {projectname}/{code}>'.format(**x)
		self._log.debug(u'App set_context: %s' % entity['_STR'])

		# ---------------------------------------------------------------------

		# Create a new NoteContext with the entity
		self.context = NoteContext(entity, app=self,
		                           force_include_notes=force_include_notes,
		                           show_shotnotes = self._show_shotnotes)

		## hacky backw compatibility
		#self.context.code = entity['code']
		#self.context.id = entity['id']
		#self.context.projectname = entity['projectname']
		return self.context

	def force_reload_damnit(self):
		"""
		Forces the context to reload the notes, clearing any cached data.

		Useful when the underlying data may have changed and needs to be refreshed.
		"""
		self._log.debug('')

		# Store the current note id if any
		current_note = self.context.current_note
		if current_note:
			current_note = current_note['id']

		# Clear the cached notes and current note
		self.context._notes = None
		self.context.current_note = None

		# Reset the context with the current entity and note
		self.set_context(self.context.entity, current_note)

	def refresh_context(self, current_note=None):
		"""
		Refreshes the current context, reloading notes and updating the current note.

		Parameters:
		    current_note (dict or int, optional): The current note to set after refresh.
		"""
		self._log.debug('Refresh Context')

		# Get the note id if current_note is provided
		# Reset the context with the current entity and note
		note_id = current_note['id'] if current_note else None
		self.set_context(self.context.entity,
		                 current_note = note_id)

	def find_one(self, note_id, joinedload=None):
		"""
		Finds a single note by its database id.
		"""
		self._log.debug('Find one note (id: %i)' % note_id)
		from qshot.sql.model import Note
		return Note.find_one(Note.id==note_id, joinedload=joinedload)

	def _createNote(self, **kwargs):
		"""
		Internal method to create a new note with the provided arguments.


		Example:
		    {
		        'all_steps_hack': [{'entity_type': 'Step', 'code'='animatic', 'id': 110}, ...],
		        'author': u'Jo',
		        'auto_create_tasks': True,
		        'content': 'This is the main text',
		        'link_ids': 52849,
		        'link_type': 'Version',
		        'step': None,
		        'subject': u'My Funky Note',
		        'type': 'todo'
		    }

		Returns:
		    dict: The created note data.
		"""
		# Log the action with a truncated version of kwargs
		self._log.info('Create note %s' % unicode(kwargs)[:100])

		if kwargs.get('id'):
			raise qshot.exc.ArgumentError('Why are you passing id when creating a new note?')
		return self.SAVE(**kwargs)

	if 'dev' not in __file__:
		create = _createNote

	def save_reply(self, note, content, callback=None, refresh_context=True, caller=''):
		"""
		Saves a reply to a given note.

		Parameters:
		    note (dict): The note to which the reply is being added.
		    content (str): The reply content.
		    callback (function, optional): Function to call after saving.
		    refresh_context (bool, optional): Whether to refresh the context after saving.
		    caller (str, optional): Identifier for the caller (for logging purposes).

		Returns:
		    dict: The updated note data.
		"""
		self._log.important('Save reply on %s' % self.context._note_text())
		return self.SAVE(note, content=content, save_reply=True, callback=callback,
		                 refresh_context=refresh_context, caller=caller)

	def SAVE(self,
	         id = None, # type: int | None
	         link_type = NULL, # type: str | NULL
	         link_ids = None,
	         subject = NULL, # type: str | NULL
	         content = NULL, # type: str | NULL
	         status = NULL, # type: str | NULL
	         step = NULL, # type: str | NULL
	         type = NULL, # type: str | NULL
	         author = NULL,
	         save_reply = False,
	         auto_create_tasks = True,
	         all_steps_hack = None,
	         callback  =  None,
	         refresh_context = True,
	         caller = '',
	         commit=True):
		"""
		Saves a note or reply with the provided parameters.

		Parameters:
		    id (int, optional): The id of the note to update. If None, creates a new note.
		    link_type (str, optional): The type of entity the note is linked to.
		    link_ids (list[int], optional): IDs of the entities the note is linked to.
		    subject (str, optional): The subject of the note.
		    content (str, optional): The content of the note or reply.
		    status (str, optional): The status of the note.
		    step (str, optional): The step associated with the note.
		    type (str, optional): The type of the note (e.g., 'todo').
		    author (str, optional): The author of the note.
		    save_reply (bool, optional): Whether saving a reply instead of a note.
		    auto_create_tasks (bool, optional): Whether to automatically create tasks.
		    all_steps_hack (list, optional): A list of steps for a hacky workaround.
		    callback (function, optional): Function to call after saving.
		    refresh_context (bool, optional): Whether to refresh the context after saving.
		    caller (str, optional): Identifier for the caller (for logging purposes).
		    commit (bool, optional): Whether to commit the transaction.

		Returns:
		    dict: The saved note or reply data.
		"""
		self._log.info("Save Note, id:{id}, link_type:{link_type}, subject='{subject}'")
		loc = dict((k,v) for k, v in locals().copy().items() if v is not NULL and k!='self')

		result = note_save.APP_save(self, **loc)
		return result

	def _get_step_from_text(self, text, steps):
		"""
		Extracts the step from the provided text.

		Parameters:
		    text (str): The text to analyze.
		    steps (list): A list of available steps.

		Returns:
		    tuple: A tuple containing the first word and the matching step dict, if any.
		"""
		self._log.nag(text)

		# If no steps or no spaces or colons in text, return empty
		if (not steps\
		    or (' ' not in text and ':' not in text)):
			return '', None

		# Split the text to get the first word
		if ' ' not in text and ':' not in text:
			return '', None
		firstword = firstword2 = text.strip().split(' ')[0].split(':')[0].lower()

		# Handle synonyms
		if firstword=='clean':
			firstword2 = 'cleanup'
		if firstword=='edit':
			firstword2 = 'editorial'

		# Check if the first word matches any step code
		if firstword2 in [x['code'] for x in steps]:
			return firstword, [x for x in steps if x['code']==firstword2][0]
		return '', None

	def find_notes_by_linked_entity(self,
									link_type, # type: str
									linked_entity, # type: dict | Entity
	                                caller = '',
									replies = None,
	                                force_include_notes = None, # type: list[int]
	                                show_shotnotes = False
									):
		"""
		Finds notes linked to a specific entity.

		Parameters:
		    link_type (str): The type of entity the notes are linked to.
		    linked_entity (dict or Entity): The entity to find notes for.
		    caller (str, optional): Identifier for the caller (for logging purposes).
		    replies (bool, optional): Whether to include replies.
		    force_include_notes (list[int], optional): List of note IDs to include even if closed.
		    show_shotnotes (bool, optional): Whether to include shot notes.

		Returns:
		    list: A list of note dict.
		"""
		# FixMe: This method is kind'a redundant - move functionality to api_note.find_notes_by_linked_entity
		self._log.debug('')
		if replies is True:
			qshot.RAISE_HELL('find_notes_by_linked_entity not implemented argument: replies')

		# If the linked entity is a Note, return it directly
		if linked_entity['entity_type'] == 'Note':
			# Hacky. Suppose we're on the note page
			notes = [linked_entity]
		else:
			self._log.nag('show_shotnotes: %s' % show_shotnotes)
			notes = api_note.find_notes_by_linked_entity(link_type, linked_entity,
			                                             caller=caller, extract=True,
			                                             force_include_notes = force_include_notes,
			                                             include_shotnotes_with_sequence = show_shotnotes)

		# Ensure that content fields are initialized
		for n in notes:
			for k in ('versions', 'tasks', 'assetfiles'):
				if n.get(k):
					n['content'] = n['content'] or ''
		return notes

	def open_note(self):
		"""
		Opens a closed note, setting its 'closed' status to False.

		If the note is a sequence note that shows on all shots in the sequence,
		it prompts the user for confirmation.

		Returns:
		    dict: The updated note data.
		"""
		self._log.debug('')
		ctx = self.context

		# Check if the note is a sequence note on a shot entity
		if (ctx.entity['entity_type']=='Shot'
		    and ctx.current_note['linked_entity_type']=='Sequence'):
			if not self.gui.show_question(
			    ('This is a sequence note that is showing on all shots in the sequence. '
			     ' If you open it, it will be opened on all other shots in the same'
			     ' sequence as well. Do you wish to continue?'), 'Warning'):
				return

		# Find the note in the database. set `closed` to False and commit
		note_db = self.find_one(ctx.current_note['id'])
		note_db.closed = False
		note_db.commit()

		# Reset the context with the updated note
		self.set_context(ctx.entity, note_db.extract())
		return self.context.current_note

	def close_note(self):
		"""
		Closes an open note, setting its 'closed' status to True.

		If the note is a sequence note that shows on all shots in the sequence,
		it prompts the user for confirmation.

		Returns:
		    dict: The updated note data.
		"""
		self._log.debug('')
		ctx = self.context

		# Check if the note is a sequence note on a shot entity
		if (ctx.entity['entity_type']=='Shot'
		    and ctx.current_note['linked_entity_type']=='Sequence'):
			if not self.gui.show_question(
			    ('This is a sequence note that is showing on all shots in the sequence. '
			     ' If you close it, it will be closed on all other shots in the same'
			     ' sequence as well. Do you wish to continue?'), 'Warning'):
				return

		# Find the note in the database. set `closed` to False and commit
		note_db = self.find_one(ctx.current_note['id'])
		note_db.closed = True
		note_db.commit()
		note_data = note_db.extract()

		# Emit a signal if signals are connected
		if self.signals is not None:
			self.signals.note_updated.emit('closed', [note_data])

		# Force include the closed note and reset the context
		force_include = [note_data['id']]
		if self.context._force_include_notes:
			force_include.extend(self.context._force_include_notes)
		self.set_context(self.context.entity, note_data,
		                 force_include_notes=force_include)
		return self.context.current_note

	def play(self):
		"""
		Plays the media attached to the current note.

		If the note has attached asset files or versions, it opens them in the appropriate viewer.
		"""
		note = self.context.current_note
		if note.get('assetfiles'):
			# This overlaps with notewidgets.ThumbnailButton.onClicked
			# Refactor needed
			import qshot.entities.assetfile.page.gallery_viewer as viewer
			viewer.load(self.window, note['assetfiles'])
		elif note.get('versions'):
			# Play the attached version
			version = note['versions'][0]
			import qshot.fs as fs
			versionpath = fs.versionpath(version)
			import qshot.lib.helpers as h
			self.gui.setBusyCursor(restore=1000)
			h.subprocess(
			    r'{rv} -play "{v}"'.format(rv=qenv.get_rv(), v=versionpath)
			)
		else:
			raise Exception('play what')

	def send_note_mail(self, recipients, comment='', qt_widget=None,
	                   callback=None, error_callback=None):
		"""
		Sends an email with the note content to the specified recipients.

		Parameters:
		    recipients (list[str]): The email addresses of the recipients.
		    comment (str, optional): Additional comment to include in the email.
		    qt_widget (QWidget, optional): The Qt widget context (if running in gui).
		    callback (function, optional): Function to call after sending the email.
		    error_callback (function, optional): Function to call if sending fails.

		Returns:
		    Mailer: The mailer object handling the sending process.
		"""
		note = self.context.current_note
		import qshot.api.mail as mail
		# Send the note email
		mailer = mail.send_note_mail(note, recipients,
		                             qthread = qt_widget is not None,
	                                 qt_widget = qt_widget,
	                                 callback = callback,
	                                 error_callback = error_callback,
	                                 comment = comment)
		return mailer

	def connect_signals_2018(self, name, signal):
		"""
		Connects a signal to a method by name.

		Parameters:
		    name (str): The name of the method to connect to.
		    signal (QtCore.Signal): The signal to connect.

		Raises:
		    ArithmeticError: If the method does not exist.
		"""
		# Just trying this out
		func = getattr(self, name, None)
		if func is None:
			raise ArithmeticError('No signal')
		# Connect the signal to the method
		signal.connect(lambda x: func(**x))

	def open_attached_file(self, fileData):
		"""
		Opens an attached file from the note.

		Parameters:
		    fileData (dict): Data about the file to open, including the path.
		"""
		import os
		os.system('start '+fileData['cache_path'])

	def _debug_info(self):
		"""
		Provides debugging information about the application.

		Returns:
		    dict: A dict containing context and entity information for debugging.
		"""
		return self.context._debug_info()


class NoteGuiApp(NoteApplication):
	"""
	Subclass of NoteApplication that includes gui functionalities.

	Manages user interactions within a graphical interface, handling signals
	and updating the gui components based on the application's state.

	Parameters:
	    config_page: The configuration page for the application.
	    parent_app (Application, optional): The parent application instance.
	    parent_widget (QWidget, optional): The parent widget in the gui.
	    projectname (str, optional): The name of the project.
	    id_2018 (tuple, optional): Identifier for the application instance.
	"""
	_log = loggers.getLogger(_NOTES_LOGNAME+'NoteGuiApp')

	def __init__(self, config_page=None, parent_app=None,
	             parent_widget=None, projectname='', id_2018=None):
		self._log.info('NoteApplication(%s, %s' % (parent_app, parent_widget))
		super(NoteGuiApp, self).__init__(parent_app, parent_widget, projectname, id_2018)

		self._threads = []
		self.config_page = config_page
		self.attachments = AttachmentManager(self)

		# Initialize signals if parent_widget is provided
		if parent_widget:
			self.signals = NoteApplicationSignals(parent_widget)
		else:
			self.signals = None

	def build(self, parent):
		"""
		Builds the gui components of the application.

		Parameters:
		    parent (QWidget): The parent widget in the gui.

		Returns:
		    NoteWidget: The main window of the note application gui.
		"""
		self._log.debug('')
		tm = time.time()
		import qshot.entities.note.note_sidepanel as note_sidepanel

		# Create the NoteWidget (main window)
		self.window = note_sidepanel.NoteWidget(parent, APPX=self,
		                                        config_page = self.config_page)

		# Connect signals to execute commands
		self.window.note_signal.connect(lambda *x: self.execute_command(*x))
		self.window.box.note_signal.connect(lambda *x: self.execute_command(*x))

		# Alias to the form (note edit area)
		self.form = self.window.box

		self._log.info('Built Notepanel in %s' % round(time.time()-tm, 3))
		return self.window

	def set_context(self, entity,
	                current_note = None,
	                refresh_gui = True,
	                force_refresh_gui = False,
	                force_include_notes = None):
		# BUG 2022: Seems note panel may be loaded by both
		#           NoteTab.loadPanel() and by LoadManager.loadNotes()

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
			self._log.nag('Call loadNotesGrid2 (%i notes)' % len(notes))
			self.window.noteGrid.loadNotesGrid2(notes,
			                                self.context.current_note)
		if form:
			self._log.nag('Call loadNoteForm2: %s' % self.context._note_text())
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
		elif what == c.TOGGLE_SHOW_SHOTNOTES:
			self._show_shotnotes  = args['state']
			self.refresh_context()
		elif what in (c.TOGGLE_SHOW_CLOSED, 'refresh_context'):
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

	def SAVE(self, *args, **kwargs):
		result = super(NoteGuiApp, self).SAVE(*args, **kwargs)
		if self.signals:
			if kwargs.get('save_reply'):
				self.signals.note_updated.emit('save_reply', [result])
			elif not kwargs.get('id'):
				self.signals.note_updated.emit('create_note', [result])
			else:
				self.signals.note_updated.emit('update_note', [result])
		return result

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
			pasta = Path.gettempdir() + '/qshot_note_paste'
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

	def preferences(self, objectName):
		if self._parent_app:
			prefs = self._parent_app.preferences2018
			return prefs.children.get(objectName, {})
		return {}

	def save_preferences(self, objectName, data):
		prefs = self._parent_app.preferences2018
		savedPrefs = prefs.children.get(objectName, {})
		savedPrefs.update(data)
		prefs.children[objectName] = savedPrefs


DROP_FILETYPES=('jpg jpeg png gif tga tif tiff exr dpx cr2').split(' ') # move to central config
class AttachmentManager(object):
	_log = loggers.getLogger(_NOTES_LOGNAME+'.AttachmentManager')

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

		import qshot.qt.widgets.dialogs as qt_dialogs
		if not qt_dialogs.filepath_unicode_check(gui, filepath):
			return
		self.app.gui.setBusyCursor()

		if filepath.split('.')[-1].lower() in DROP_FILETYPES:
			api_note.attach_image(note = self.app.context.current_note,
				                  filepath = filepath,
				                  error_callback = self.app.show_error,
				                  photoshop_annotated = False,
				                  metadata = None)
		else:
			api_note.attach_file(note = self.app.context.current_note,
			                     filepath = filepath,
			                     error_callback = self.app.show_error,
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
		clipboard = QtGui.QApplication.clipboard()
		mimedata = clipboard.mimeData()

		if mimedata.hasImage():
			path = (Path().tempdir() / 'pasted_image.png').append_date(now=True)
			image = QtGui.QApplication.clipboard().image()
			image.save(path)
			imagepaths = [path]
		elif mimedata.hasUrls():
			imagepaths = [url.toLocalFile() for url in mimedata.urls()]
		else:
			if not silent:
				self.app.show_warning('No image found in memory')
			return

		self.app.gui.setBusyCursor(10000)
		for path in imagepaths:
			self.attach_image(path)
		self.app.gui.setArrowCursor()

	def screengrab(self, *x):
		self._log.debug('')
		def callback(self, images):
			self.attach_image(images[-1])
			for image in map2(Path, images):
				image.remove()
		import qshot.qt.tank.screen_grab as tankthumb
		dlg = tankthumb.ScreenGrabDialog(self.app.window)
		dlg.grabbedImages.connect(lambda images: callback(self, images))
		dlg.capture()
		dlg.exec_()

	def show_in_viewer(self, mediaItems, startAt):
		import qshot.entities.assetfile.page.gallery_viewer as viewer
		viewer.load(self.app.window, mediaItems, startAt,
		            showGalleryStatusWidgets=False)

	def play_version(self, version):
		import qshot.gui.pages.playback as playback
		rv = playback.do_rv(entity_type = 'Version',
		                    entities = [version],
		                    playback_settings = self.app._parent_app.preferences2018.playPrefs,
		                    error_callback = self.app.show_error)
		if rv:
			rv.play()

def _camel_to_snake(name):
	""" http://stackoverflow.com/questions/1175208/elegant-python-function-to-convert-camelcase-to-snake-case """
	import re
	s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
	return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()
