import time, os, sys
import qshot.config_tasks as config_tasks
import qshot.qgrid2.columns as qgrid_columns
import qshot.entities.task.page.task_columns as task_columns
import qshot.entities.note.page.note_cell as note_cell
import qshot.entities.note.page.note_delegates as note_delegates



class ColumnConfig(qgrid_columns.ColumnConfig):

	def _config(self, junior=False):
		visible = not junior
		from qshot.qt.color import Color2
		config = [
		    (' ',               '',             'str',    False,    {'private':True}),
			('id',              '',             'id',     False,    {}),
		    ('thumbnail',       '',           'thumbnail',False,    {'width':63, 'hidden':True,
		                                                             'cellDelegateClass': note_delegates.NoteThumbnailDelegate}),
			('type',            '',             'str',    False,    {'cellClass': note_cell.NoteIconCell}),
		    ('project_entity',  'Project/Entity','str',   False,    {'cellClass': note_cell.ProjectEntityCell}),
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
		    ('author_date',     'Auth/Date',    'str',    False,    {'html': True,
		                                                             'cellClass': note_cell.AuthorDateSummary}),

		    ('projectname',     'Project',      'str',    False,    {'hidden': True}),

			('link_code',       'Entity',       'str',    False,    {'cellClass': note_cell.EntityCell}),
		    task_columns.TaskStepColumn(gridConfig=666,
				                        width = 20,
				                        hidden = True),
		    ('author',          '',             'str',    False,    {}),

			('status',          '',             'str',    False,    {'cellClass': note_cell.NoteIconCell}),

			('closed',          '',             'bool',   False,    {}),
		    ('reply_count',     'Replies',      'int',    False,    {'cellClass': note_cell.ReplyCell}),
			('created_at',      'Date',         'date',   False,    {}),

			('subject',         '',             'str',    True,     {}),
			('content',         '',             'str',    True,     {'wordwrap': True,
		                                                             'html': True,
		                                                             'cellClass': note_cell.ContentCell,
		                                                             'lineBreaks': True,
		                                                             'showCellTooltip': True}),
			]
		return config


	def __init__(self, projectname='', junior=False, **swallow):

		_columns_config = self._config(junior)


		_widths = {' ': 0,
		           'author': 57,
		           'author_date': 62,
		           'closed': 45,
		           'content': 287,
		           'created_at': 81,
		           'hack': 0,
		           'id': 35,
		           'link_code': 105,
		           'project_entity': 121,
		           'projectname': 57,
		           'reply_count': 27,
		           'status': 20,
		           'step': 27,
		           'subject': 158,
		           'thumbnail': 84,
		           'type': 27}

		no_grouping = ['code', 'thumbnail','id','hack', 'path_thumbnail','path_thumbnail_source',]
		columns_hide = {}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				hide = code not in ('project_entity','summary')
				if junior:
					hide = code != 'summary'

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