import time, os, sys
import qshot.icons2 as qicons
import qshot.config_tasks as config_tasks
import qshot.qgrid2.columns as qgrid_columns
import qshot.lib.helpers as h
import qshot.entities.task.page.task_columns as task_columns
import qshot.gui.columns.icon_columns as icon_columns
import qshot.entities.note.page.note_delegates as note_delegates

class ColumnConfig(qgrid_columns.ColumnConfig):

	def _config(self, gridConfig):
		#from qshot.qt.color import Color2
		config = [
		    (' ',               '',                 'str',      False,      {'private':True}),
			('id',              '',                 'id',       False,      {}),
		    ('thumbnail',       '',                 'thumbnail',False,      {'width': 88,
		                                                                     'cellDelegateClass': note_delegates.NoteThumbnailDelegate}),
			('type',            '',                 'str',      False,      {'dataSetter': self._get_type,
		                                                                     'cellDelegateClass': note_delegates.NoteIconDelegate}),
		    ('project_entity',  'Project/Entity',   'str',      False,      {'dataSetter': self._get_project_and_entity,
		                                                                     'cellDelegateClass': note_delegates.NoteIconDelegate}),
		    ('author_date',     'Auth/Date',        'str',      True,       {'html': True,
		                                                                     'cellDelegateClass': note_delegates.NoteHtmlDelegate,
		                                                                     'dataSetter': self._get_author_date}),
		    ('summary',         'Summary',          'str',      False,      {'cellDelegateClass': note_delegates.NoteSummaryDelegate}),
		    ('author',          '',                 'str',      False,      {}),
			('created_at',      'Date',             'datetime', False,      {}),
		    ('projectname',     'Project',          'str',      False,      {}),
			('link_code',       'Entity',           'str',      False,      {'dataSetter': self._get_entity,
		                                                                     'cellDelegateClass': note_delegates.NoteIconDelegate}),
			('sequence',       'Sequence',          'str',      False,      {'dataSetter': self._get_sequence}),
		    task_columns.TaskStepColumn(gridConfig=666, width=20, hidden=True),
		    ('author',          '',                 'str',      False,      {}),
			('closed',          '',                 'bool',     False,      {}),
		    ('reply_count',     'Replies',          'int',      False,      {'dataSetter': self._get_reply_count}),
			('subject',         '',                 'str',      True,       {'wordwrap': True, 'html': True, 'lineBreaks': True,
		                                                                     'datasetter': self._get_subject,
		                                                                     'cellDelegateClass': note_delegates.NoteHtmlDelegate,}),
			('content',         '',                 'str',      True,       {'wordwrap': True, 'html': True, 'lineBreaks': True,
		                                                                     'dataSetter': self._get_content,
		                                                                     'cellDelegateClass': note_delegates.NoteHtmlDelegate,
		                                                                     'showCellTooltip': True}),
			]
		return config

	def __init__(self, projectname, gridConfig):
		self._entityTypeIcons = {
		        'Asset': qicons.shotgun.Asset.QPixmap,
		        'Shot': qicons.shotgun.Shot.QPixmap,
		        'Sequence': qicons.qshot.Sequence.QPixmap,
		        'Version':  qicons.qshot.Version.QPixmap
		}
		self._noteTypeIcons = dict((k, ic.QPixmap)
		                    for k, ic in note_delegates._ICONS['type'].items())
		_columns_config = self._config(gridConfig)

		_widths = {'author': 61,
		           'author_date': 62,
		           'closed': 45,
		           'content': 287,
		           'created_at': 81,
		           'created_by_str': 50,
		           'id': 40,
		           'link_code': 132,
		           'project_entity': 121,
		           'projectname': 72,
		           'reply_count': 45,
		           'status': 44,
		           'step': 20,
		           'subject': 158,
		           'summary': 737,
		           'thumbnail': 90,
		           'type': 27,
		           'updated_at': 50,
		           'updated_by_str': 50}

		no_grouping = ['code', 'thumbnail','id','hack', 'path_thumbnail','path_thumbnail_source',]
		columns_hide = {}
		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}
				if gridConfig.get('junior'):
					hide = code != 'summary'
				else:
					hide = code not in ('thumbnail','project_entity','author_date','summary')

				col = {
					'code':     code,
					'name':     code,
					'grouping': code not in  no_grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   hide,
				    'width':    _widths.get(code, 50),
				    'hasIconsHack': config.get('hasIconsHack') is True
				}
				if 'cellDelegateClass' not in col:
					col['cellDelegateClass'] = note_delegates.NoteTextDelegate
				config.pop('hidden',None)
				if config:
					col.update(config)
				self.columns.append(col)
			else:
				if not isinstance(entry, qgrid_columns.Column):
					raise TypeError(str(entry))
				self.columns.append(entry)

		auditing_columns = self._add_auditing_columns()
		for col in auditing_columns:
			if 'cellDelegateClass' not in col:
				col['cellDelegateClass'] = note_delegates.NoteTextDelegate

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])

	def _get_type(self, item, rowObject, colConfig, rowData):
		noteType = rowData['type'] or ''
		return {
		    'value': noteType,
		    'sort': noteType or 'zzzZZZzzz',
		    'display': noteType,
		    'pixmap':  self._noteTypeIcons.get(noteType)
		}

	def _get_project_and_entity(self, item, rowObject, colConfig, rowData):
		data = dict((k, rowData[k]) for k in ('projectname','linked_entity_type','link_code'))
		result = {
		    'value': data,
		    'sort': u'{projectname} {linked_entity_type} {link_code})'.format(**data),
		    'display': u'{link_code}\n({projectname})'.format(**data),
		    'group': u'{link_code} / ({projectname})'.format(**data),
		    'pixmap':  self._entityTypeIcons.get(data['linked_entity_type'])
		}
		#if rowData['closed']:
		#	result['display'] = '<font color=yellow>%s</font>' % result['display']
		return result

	def _get_entity(self, item, rowObject, colConfig, rowData):
		data = dict((k, rowData[k]) for k in ('linked_entity_type','link_code'))
		result = {
		    'value': rowData['link_code'],
		    'sort': rowData['link_code'] or 'zzzZZZzzz',
		    'display': rowData['link_code'] or '',
		    'group': rowData['link_code'] or 'None',
		    'pixmap': self._entityTypeIcons.get(data['linked_entity_type'])
		}
		return result

	def _get_sequence(self, item, rowObject, colConfig, rowData):
		if rowData['linked_entity_type']=='Shot':
			seq = rowData['link_code'].split('_')[0]
			if seq:
				result = dict((k, seq) for k in ('value','sort','display','group'))
				return result
		return qgrid_columns.EMPTY_CELL


	def _greyIfClosed(self, key, item, rowObject, colConfig, rowData):
		result = {
		    'value': rowData[key],
		    'sort': rowData[key].lower() if rowData[key] else '',
		    'display': rowData[key],
		    'group': rowData[key]
		}
		if rowData['closed']:
			result['display'] = '<span style="color:rgb(170,170,170)">%s</span>' % result['display']
		return result

	def _get_content(self, item, rowObject, colConfig, rowData):
		return self._greyIfClosed('content', item, rowObject, colConfig, rowData)

	def _get_subject(self, item, rowObject, colConfig, rowData):
		return self._greyIfClosed('subject', item, rowObject, colConfig, rowData)

	def _get_author_date(self, item, rowObject, colConfig, rowData):
		data = {
		    'author': rowData['author'] or '',
		    'created_at': rowData['created_at'] or '',
		    'datestr': '',
		    'closed': rowData['closed'],
		    }
		d = rowData['created_at']
		if d:
			try:
				data['datestr'] = '%s<br>%s' % (d.strftime('%b %d'), h.time_ago(d))
			except:
				pass
		# Uni
		try:
			result = {
			    'value': data,
			    'sort': (data['author'] or '', str(data['datestr'] or '')),
			    'group': '{author}<br>{datestr}'.format(**data),
			    'display': ('<font color=grey>{author}<br>{datestr}</font>'
			                if data['closed'] else
			                '{author}<br><font color=grey>{datestr}</font>').format(**data)}
		except UnicodeEncodeError:
			auth = data['author'].encode('utf8')
			result = {
			    'value': data,
			    'sort': (data['author'] or '', str(data['datestr'] or '')),
			    'group': '{0}<br>{datestr}'.format(auth, **data),
			    'display': ('<font color=grey>{0}<br>{datestr}</font>'
			                if data['closed'] else
			                '{0}<br><font color=grey>{datestr}</font>').format(auth, **data)}

		return result

	def _get_reply_count(self, item, rowObject, colConfig, rowData):
		count = rowData['reply_count']
		display = str(count) if count else ''
		return {
		    'value': count,
		    'display': display
		}

	def _get_created_at(self, item, rowObject, colConfig, rowData):
		d = rowData['created_at']
		return {
		    'value': d,
		    'display': '%s\n%s' % (d.strftime('%b %d'), h.time_ago(d)),
		    'sort': str(d or 'zzzZZZzzz')
		}