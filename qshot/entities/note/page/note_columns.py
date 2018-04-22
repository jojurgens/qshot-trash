import time, os, sys
import qshot.config_tasks as config_tasks
import qshot.qgrid2.columns as qgrid_columns
import qshot.entities.task.page.task_columns as task_columns
import qshot.entities.note.page.note_cell as note_cell
import qshot.entities.note.page.note_delegates as note_delegates
import qshot.entities.task.page.task_cell as task_cell
from qshot.gui.columns.status import StatusColumn



class ColumnConfig(qgrid_columns.ColumnConfig):

	def _config(self, gridConfig):
		#from qshot.qt.color import Color2
		config = [
		    (' ',               '',                 'str',      False,      {'private':True}),
			('id',              '',                 'id',       False,      {'hidden':True}),
		    ('thumbnail',       '',                 'thumbnail',False,      {'width': 88,
		                                                                     'cellDelegateClass': note_delegates.NoteThumbnailDelegate}),
			('type',            '',                 'str',      False,      {'cellClass': note_cell.NoteIconCell}),
		    ('project_entity',  'Project/Entity',   'str',      False,      {'cellClass': note_cell.ProjectEntityCell}),
		    ('summary',         'Summary',      'str',    False,    {'cellClass': note_cell.NoteSummaryCell,
		                                                             ##'customGridColors': {
		                                                             ##    'id': 398938398,
		                                                             ##    'gridLines':   Color2([45,45,45]),
		                                                             ##    'rowDark':     Color2([57,57,57]),
		                                                             ##    'rowLight':    Color2([53,53,53]),
		                                                             ##    #'rowSelected': Color2([255,1,255]),
		                                                             ##    #'rowSelectedBlue': Color2([1,255,255]),
		                                                             ##    'rowHover':    Color2([36,50,87]),
		                                                             ##    'hoverCells':  Color2([62,76,52])
		                                                             ##},
		                                                             'cellDelegateClass': note_cell.NoteSummaryDelegate}),
		    ('author_date',     'Auth/Date',        'str',      True,       {'html': True,
		                                                                     'cellClass': note_cell.AuthorDateSummary}),
		    ('author',          '',                 'str',      False,      {}),
			('created_at',      'Date',             'datetime', False,      {'cellClass': note_cell.DateCell}),

		    ('projectname',     'Project',          'str',      False,      {'hidden': True}),

			('link_code',       'Entity',           'str',      False,      {'cellClass': note_cell.EntityCell}),
		    task_columns.TaskStepColumn2018(gridConfig=666, width=20, hidden=True),
		    ('author',          '',                 'str',      False,      {}),

			#('status',          '',                 'str',      True,      {'cellClass': note_cell.NoteIconCell}),
		    StatusColumn(),

			('closed',          '',                 'bool',     False,      {}),
		    ('reply_count',     'Replies',          'int',      False,      {'cellClass': note_cell.ReplyCell}),
			('created_at',      'Date',             'date',     False,      {}),

			('subject',         '',                 'str',      True,       {}),
			('content',         '',                 'str',      True,       {'wordwrap': True,
		                                                                     'html': True,
		                                                                     'cellClass': note_cell.ContentCell,
		                                                                     'lineBreaks': True,
		                                                                     'showCellTooltip': True}),
			]
		return config


	def __init__(self, projectname, gridConfig):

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
					hide = code not in ('thumbnail','project_entity','summary')

				col = {
					'code':     code,
					'name':     code,
					'grouping': code not in  no_grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   hide,
				    'width':    _widths.get(code, 50)
				}
				if 'cellDelegateClass' not in col:
					col['cellDelegateClass'] = note_cell.NoteRowDelegate

				if config:
					col.update(config)
				self.columns.append(col)
			else:
				if not isinstance(entry, qgrid_columns.Column):
					raise TypeError(str(entry))
				self.columns.append(entry)

		self._add_auditing_columns()
		self.columns_by_name = dict([(c['name'], c) for c in self.columns])


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])