import datetime as dt
import qshot
from qshot.qt import QtGui

from qshot import api
import qshot.sql.model as m

#from qshot.entities.shot.page.shot_actions import *
import qshot.entities.shot.form.shotform_assetboxes as assetboxes

from qshot import loggers
from qshot.qsix import basestring, long, map2
LOG = loggers.getLogger(__name__)

COPY_SHOTDATA  = 'copy_shotdata'
COPY_ASSETS    = 'copy_assets'
PASTE_SHOTDATA = 'paste_shotdata'
PASTE_BREAKDOWN= 'paste_breakdown'
PASTE_ASSETS   = 'paste_assets'
PASTE_VFXDATA  = 'paste_vfxdata'
PASTE_TAGS     = 'paste_tags'
CLEAR_BREAKDOWN = 'clear_shotdata'
CLEAR_VFXDATA  = 'clear_vfxdata'
CLEAR_ASSETS   = 'clear_assets'
CLEAR_ALL_SHOTDATA = 'clear_all_shotdata'
COPY_SHOTDATA_HACK = 'PASTE SHOT'

# copied from qshot\entities\shot\form\shotform_actions.py
# not in use yet

class FormSaver(object):
	_debugMode = 'dev' in __file__
	_dry_run = False
	_log = LOG

	def __init__(self, operation, shots, widget, callback=None, **kwargs):
		self._log.debug('init %s - operation=%s, %i shots' % (self.__class__.__name__, operation, len(shots)))
		self._operation = operation
		self._shots = shots
		self._shots_resolved = None
		self._undo = {}
		self._widget = widget
		self._running = False
		self._callback = callback
		self._args = kwargs

	def _resolve(self):
		self._shots_resolved = api.resolve('Shot', self._shots)

	def _before_execute(self):
		self._running = True
		self._result = Result()

	def _after_execute(self):
		if self._callback:
			self._callback(self)

	def execute(self):
		# remember to include this when subclassing:
		"""
		self._before_execute()
		doingMyThingsHere()
		self._after_execute()
		self._log.info(self.report())
		"""
		raise NotImplementedError('%s.execute() must be implemented on child class' % self.__class__.__name__)

	def setattr(self, shot, colname, value):
		undo = self._undo.setdefault(shot.id, {})
		current_value = shot[colname]
		if current_value != value:
			self._result.add(shot)

			if isinstance(current_value, (basestring, int, long, float, dt.date, dt.datetime)) or current_value is None:
				undo[colname] = current_value
			else:
				# Brute force attempt to store entity
				undo[colname] = _entity_hash(current_value)
			if not self._dry_run:
				shot[colname] = value

			log_value = ("'%s'" % value) if isinstance(value, basestring) else value
			self._log.debug("setattr %s = %s on %s" % (colname, log_value, shot))
			return True
		return False

	def undo(self):
		if not self._undo:
			return
		self._log.debug('Undo %s' % self.__class__.__name__)

		for shot_id, entries in self._undo.items():
			shot = api.resolve_one('Shot', shot_id)
			for colname, values in entries.items():
				if values == []:
					set_value = []
					self._log.debug("restore %s = [], on shot %s" % (colname, shot.code))
				elif isinstance(values, (tuple, list)):
					entity_type = values[0]['entity_type']
					#entity_ids = [x['id'] for x in values]
					set_value = api.resolve(entity_type, values)
					self._log.debug("restore %s = %s, on shot %s"
							  % (colname, [x['id'] for x in values], shot.code))
				elif isinstance(values, dict):
					set_value = api.resolve_one(values['entity_type'], values['id'])
					self._log.debug("restore %s = %s, on shot %s" % (colname, values['id'], shot.code))
				else:
					set_value = values
					log_value = ("'%s'" % values) if isinstance(values, basestring) else values
					self._log.debug("restore %s = %s on shot %s" % (colname, log_value, shot.code))

				if not self._dry_run:
					shot[colname] = set_value

		if not self._dry_run:
			m.Shot.commit()
			self._undo = {}

		if self._callback:
			self._callback(self)

	def report(self):
		if isinstance(self._result, basestring):
			return self._result
		else:
			return self._result.message(self._operation)

	def show_popup(self, timeout=None, closable=True):
		self._log.nag('')
		from qshot.qt.gpl.message import PopupMessageWidget
		if not self.report():
			text = 'No changes made'
			timeout = 2000
		else:
			text = self.report()
			if text=='Nothing to paste':
				timeout = 1000
			else:
				text += (' <a href="undo">Undo</a> <a href="close">'
						 '<img src=":/icons/transparent.png">'
						 '<img src=":/icons/close.png">'
						 '<img src=":/icons/transparent.png"></a>')
		if 'dev' in __file__:
			text += '<br>%s' % str(self)
		self._do_show_popup(text, timeout)

	def _do_show_popup(self, text, timeout):
		# Flask.app.pushPopup()
		from qshot.qt.gpl.message import PopupMessageWidget
		popup = self._popup = PopupMessageWidget(self._widget)
		popup.linkClicked.connect(lambda x: self._popup_link_clicked(x))
		popup.showMessage(text, timeout=timeout)

		wdg = self._widget#.gui.mainSplitter
		from qshot.qt import QtCore
		popup.updatePosition(QtCore.QPoint((wdg.x()+wdg.width()/2)-50, 0))
		popup.show()

	def _popup_link_clicked(self, link):
		#self._log.debug(link)
		self._log.nag(link)
		if link=='undo':
			self.undo()
		self._close()

	def _close(self):
		# Flask.app.closePopup()
		if hasattr(self, '_popup'):
			self._popup.close()
			self._popup.hide()
		self._running = False

'''
class ClearShotData(FormSaver):#(QtGui.Dialog):
	"""
	Remove breakdown data from shot - meaning all stuff we edit in the
	ShotForm panel - not editorial, tasks, etc.
	"""
	_breakdown_columns = [
		#('tagstr',       ''),
		('sm_anim',      ''),
		('sm_camera',    ''),
		('sm_moco',      ''),
		('sm_notes',     ''),
		('sm_passes',    ''),
		#('sm_prop_anim', ''),
		('sm_rig',       ''),
		('sm_set',       ''),
		('time_of_day',  ''),
		('title',        ''),
	]
	_vfx_columns = [
		('sm_vfx',      ''),
		('sm_mattepaint', '')
		]
	_main_columns = [
		('tagstr',      ''),
		]

	def execute(self):
		self._log.debug('Execute %s' % self.__class__.__name__)
		self._before_execute()
		asstype = self._args.get('asset_type')

		if not self._shots_resolved:
			self._resolve()
		operation, shots = self._operation, self._shots_resolved

		for shot in shots:
			if operation==CLEAR_ASSETS:
				if shot.assets:
					if asstype:
						assets = [ass for ass in shot.assets if ass.type.lower()!=asstype.lower()]
						removed_assets = [ass for ass in shot.assets if ass.type.lower()==asstype.lower()]
						if removed_assets:
							self._result.add(removed_assets)
						else:
							continue
					else:
						assets = []
						self._result.add(shot.assets)

					self.setattr(shot, 'assets', assets)
			##else:
			##	if operation==CLEAR_ALL_SHOTDATA:
			##		self.setattr(shot, 'assets', [])

			if operation in (CLEAR_BREAKDOWN, CLEAR_ALL_SHOTDATA, CLEAR_VFXDATA):
				columns = []

				for col, default in self._main_columns:
					columns.append(('main', col, default))
				for col, default in self._breakdown_columns:
					columns.append(('breakdown', col, default))
				for col, default in self._vfx_columns:
					columns.append(('vfx', col, default))

				for typ, col, default in columns:
					if (operation==CLEAR_ALL_SHOTDATA
						or (typ=='breakdown' and operation==CLEAR_BREAKDOWN)
						or (typ=='vfx' and operation==CLEAR_VFXDATA)):
						self.setattr(shot, col, default)

		if not self._dry_run:
			shots[0].commit()

		self._log.info(self.report())
		if self._callback:
			self._callback(self)
'''

class CopyPasteShotData(FormSaver):

	_breakdown_columns = [
		#'description', # used for edl
		#'shotgroup_id', # ?
		'tagstr',
		'sm_anim',
		'sm_camera',
		'sm_moco',
		'sm_notes',
		'sm_passes',
		#'sm_prop_anim',
		'sm_rig',
		'sm_set',
		'time_of_day',
		'title',
	]
	_vfx_columns = [
		'sm_vfx',
		'sm_mattepaint',
		]

	_paste_assets = None
	_paste_shotdata = None

	def execute(self, operation=''):
		self._log.debug('Execute %s' % self.__class__.__name__)
		self._before_execute()

		operation = operation or self._operation
		if operation==COPY_ASSETS:
			self.copy_assets()
		elif operation==PASTE_ASSETS:
			self.paste_assets()
		elif operation==COPY_SHOTDATA:
			self.copy_shotdata()
		elif operation in (PASTE_BREAKDOWN, PASTE_SHOTDATA, PASTE_TAGS, PASTE_VFXDATA):
			# 	def paste_shotdata(self, shotdata=True, vfx=True, tags=True):
			self.paste_shotdata(breakdown = operation in (PASTE_SHOTDATA, PASTE_BREAKDOWN),
								vfx = operation in (PASTE_SHOTDATA, PASTE_VFXDATA),
								tags = operation in (PASTE_SHOTDATA, PASTE_TAGS))

		if operation.startswith('clear') or operation.startswith('paste'):
			self._log.info(self.report())
		self._after_execute()

	def resolve(self, assets=False):
		joinedload = ['assets'] if assets else None
		shot_ids = [s['id'] for s in self._shots]
		self._shots_resolved = m.Shot.find(m.Shot.id.in_(shot_ids), joinedload=joinedload)
		return self._shots_resolved

	def copy_shotdata(self):
		shot = self._shots[0]
		data = self.__class__._paste_shotdata = {}

		for col in self._breakdown_columns + self._vfx_columns:
			data[col] = shot.get(col) or ''

		shot_info = 'Shot info copied from %s' % shot[col]
		if shot_info not in data['sm_notes']:
			if data['sm_notes']:
				data['sm_notes'] += '\n\n'
			data['sm_notes'] += 'Shot info copied from %s' % shot['code']

	def paste_shotdata(self, breakdown=True, vfx=True, tags=True):
		paste = {}
		def add_value(shot, col):
			paste_value, current_value = self._paste_shotdata[col], shot[col]
			if paste_value != current_value:
				paste.setdefault(shot['id'], {})
				paste[shot['id']][col] = paste_value

		for s in self._shots:
			if breakdown:
				[add_value(s, col) for col in self._breakdown_columns]
			if vfx:
				[add_value(s, col) for col in self._vfx_columns]
			if tags: # merge or overwrite?
				add_value(s, 'tagstr')

		if not paste:
			self._result = 'Nothing to paste'
		else:
			shots = api.resolve('Shot', list(paste.keys()))
			for s in shots:
				paste_shotdata = paste.get(s['id'], {})
				for col, value in paste_shotdata.items():
					self.setattr(s, col, value)
			if not self._dry_run:
				shots[0].commit()
		if self._callback:
			self._callback(self)

	def __copy_notes(self):
		for note in source_shot.notes:
			new_note = m.Note()
			for col in [qshot.constants.THUMBNAIL,
						'attachment',
						'author',
						'closed',
						'code',
						'content',
						'created_at',
						'created_by_id',
						'created_by_str',
						'linked_entity_type',
						'project_id',
						'projectname',
						'retired',
						'status',
						'step',
						'subject',
						'type',
						'updated_at',
						'updated_by_id',
						'updated_by_str']:
				new_note[col] = note[col]
			new_note.link_code = target_shot.code
			new_note.shots = [target_shot]
			new_note.add_to_session()
			new_note.commit()

	def copy_assets(self):
		shot_ids = [s['id'] for s in self._shots]
		self._shots_resolved = m.Shot.find(m.Shot.id.in_(shot_ids), joinedload=['assets'])

		shot_assets = []
		for shot in self._shots:
			# We'll assume this is an entity with attr Shot._assets - meaning Entity, not sql record
			# This won't be a problem in Qshot 3.5 - both have same column name
			for ass in shot[qshot.RELX+'assets']:
				entry = _entity_hash(ass)
				if entry not in shot_assets:
					shot_assets.append(entry)
		self.__class__._paste_assets = shot_assets

	def paste_assets(self):
		def _get_paste():
			paste = {}
			all_assets = []
			assettype = self._args.get('asset_type')
			for shot in self._shots:
				shot_assets = [{'code': ass['code'], 'id': ass['id']} for ass in shot[qshot.RELX+'assets']]
				stuff_to_paste = False
				for ass in self.__class__._paste_assets:
					#entry = {'code': ass['code'], 'id': ass['id']}
					if assettype and ass['type'].lower() != assettype.lower():
						continue
					if ass not in shot_assets:
						shot_assets.append(ass)
						self._result.add(ass)
						self._result.add(shot)
						stuff_to_paste = True

				if stuff_to_paste:
					all_assets.extend(shot_assets)
					paste[shot['id']] = sorted(shot_assets, key=lambda x: x['code'])
			return paste, all_assets
		if self.__class__._paste_assets:
			paste, all_assets = _get_paste()
		else:
			paste = None

		if not paste:
			self._result = 'Nothing to paste'
			return

		asset_ids = sorted(set([ass['id']
								for shot_assets in paste.values()
								for ass in shot_assets]))

		# Get all assets we're pasting from db, and shots we're pasting on
		assets_db = dict((x.id, x) for x in m.Asset.find(m.Asset.id.in_(asset_ids)))
		shot_ids = list(paste.keys())
		shots_db  = dict((x.id, x) for x in m.Shot.find(m.Shot.id.in_(shot_ids),
														joinedload=['assets']))

		#if not self._dry_run:
		for shot_id, assets_to_paste in paste.items():
			shot_db = shots_db[shot_id]
			assets_to_paste_db = [assets_db[ass['id']] for ass in assets_to_paste]

			# Store currently assigned assets on shot
			self._undo.setdefault(shot_db.id, {})
			self._undo[shot_db.id]['assets'] = [{'entity_type': 'Asset', 'id': ass.id}
												for ass in shot_db.assets]
			if not self._dry_run:
				shot_db.assets = assets_to_paste_db

		if not self._dry_run:
			shot_db.commit()


class Result(object):
	def __init__(self):
		self.all_entities = []

	def add(self, entities):
		if not isinstance(entities, (list, api.EntityList)):
			entities = [entities]

		etype = entities[0]['entity_type']
		entries = self.__dict__.setdefault(etype, [])
		hashes = _entity_hash(entities)
		for ehash in hashes:
			if ehash not in entries:
				entries.append(ehash)
			if ehash not in self.all_entities:
				self.all_entities.append(ehash)

	def count(self, entity_type):
		return len(self.__dict__.get(entity_type, []))

	def message(self, operation):
		if operation.startswith('clear'):
			return self._message_clear(operation)
		elif operation.startswith('paste'):
			return self._message_paste(operation)
		else:
			qshot.RAISE_HELL('Unknown operation: %s' % operation)
		return 'Did stuff'

	def _message_paste(self, operation):
		if self.all_entities:
			if operation==PASTE_ASSETS:
				msg = ('Added {count_assets} {assets}'
					   ' to {count_shots} {shots}')
			elif operation.startswith('paste_'):
				msg = 'Pasted data on {count_shots} {shots}'
			else:
				qshot.RAISE_HELL('Unknown paste operation: %s' % self._operation)
			return self._format_message(msg)
		return 'Nothing to paste'

	def _message_clear(self, operation): # clear
		op = operation
		msg = ['Cleared']
		count_shots = self.count('Shot')
		if op == CLEAR_ALL_SHOTDATA:
			##if self['assets']:
			##	msg.append('assets, breakdown and vfx data')# % len(self['assets']))
			msg.append('all shot data')
		elif op==CLEAR_ASSETS:
			if self.count('Asset'):
				msg.append('{count_assets} {assets}')
		elif op==CLEAR_BREAKDOWN:
			if count_shots:
				msg.append('breakdown data')
		elif op==CLEAR_VFXDATA:
			if count_shots:
				msg.append('vfx data')
		else:
			raise KeyError(op)

		if count_shots:
			msg.append('from {count_shots} {shots}')
			msg = self._format_message(' '.join(msg))
			return msg
		else:
			return ''

	def _format_message(self, text):
		count_assets = self.count('Asset')
		count_shots = self.count('Shot')
		return text.format(count_assets = count_assets,
						   count_shots = count_shots,
						   assets = 'asset' + ('' if count_assets==1 else 's'),
						   shots  = 'shot' + ('' if count_shots==1 else 's'),
						   #plural_assets = '' if count_assets==1 else 's',
						   #plural_shots  = '' if count_shots==1 else 's'
						   )

def _entity_hash(entities):
	return_list = True
	if not isinstance(entities, (tuple, list)):
		entities = [entities]
		return_list = False
	enthashes = qshot._entity_hash(entities, update_entity=False)
	for i, entity in enumerate(entities):
		try:
			enthashes[i]['type'] = entity['type']
		except:
			pass
	if return_list:
		return enthashes
	else:
		return enthashes[0]

def _refresh_gui_callback(cmd):
	LOG.debug('Executing callback from '+str(cmd))
	if ((cmd._operation.startswith('paste')
		 or cmd._operation.startswith('clear'))
		and cmd._result!='Nothing to paste'):
		cmd._widget.reloadPanels(reloadGrid=True)
		cmd._widget.grid.MODEL.layoutChanged.emit()
		cmd._widget.repaint()
		#cmd._widget.grid.viewManager.currentView.repaint()
		#QtGui.QApplication.processEvents() # fix for Anfinn

def _run_command(class_, operation, shots, widget=None, args=None):
	if widget:
		# When running in gui, store a refeference to the command instance, so that
		# we can hide the popuplabel net time a command is run
		import weakref
		widget.__dict__.setdefault('_commands2020', [])
		for cmd in widget._commands2020:
			if cmd._running:
				cmd._close()
	args = args or {}
	cmd = class_(operation, shots, widget, callback=_refresh_gui_callback, **args)
	cmd.execute()

	if widget and cmd._result and (operation.startswith('paste') or operation.startswith('clear')):
		cmd.show_popup()
		widget._commands2020.append(weakref.proxy(cmd)) # maybe just the popup
	return cmd


def clear_shotdata(operation, shots, widget, args):
	LOG.info("clear_shotdata('%s', %s" % (operation, map2(str, [s['id'] for s in shots])))
	_run_command(ClearShotData, operation, shots, widget, args)

def copy_paste(operation, shots, widget, args):
	LOG.info("copy_paste('%s', %s" % (operation, map2(str, [s['id'] for s in shots])))
	_run_command(CopyPasteShotData, operation, shots, widget, args)
