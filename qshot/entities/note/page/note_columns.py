import time, os, sys
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
import qshot.qgrid.data
import qshot.qgrid.columns
import qshot.entities.qgrid
import qshot.qgrid.columns as qgrid_columns
import qshot.entities.task.page.task_columns as task_columns
import qshot.qgrid.delegates
from qshot.gui.datatypes.thumbnail import FilmStripColumn
import qshot.entities.note.page.note_cell as note_cell




class EntityColumn(qshot.qgrid.columns.Column): # same'ish as TaskCodeColumn
	_defaults = {
	    #'datatype': 'str',
	    'name': 'link_code',
	    'editable': False,
	    'nicename': 'Entity',
	    'cellClass': note_cell.EntityCell,
	    'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
	    #'cellContextMenu': None
	}


##def columnEntry(code, name, datatype='str', editable=False, visible=True, **config):
##	return [code,
##	        name or code.replace('_',' ').capitalize(),
##	        datatyp, editable, not visible, config]


class ColumnConfig(qgrid_columns.ColumnConfig):

	def _config(self, junior=False):
		visible = not junior
		config = [
		    ('hack',            '.',            'str',    False,    {'private':True}),
			('id',              '',             'id',     False,    {}),

		    FilmStripColumn(width=63, hidden=junior),

			('type',            '',             'str',    False,    {'cellClass': note_cell.NoteIconCell,
		                                                             'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate}),
		    ('all_the_shit',    'Summary',      'str',    False,    {'cellClass': note_cell.AllShitCell,
		                                                             'cellDelegateClass': note_cell.AllShitDelegate}),
		    ('project_entity',  'Project/Entity','str',   False,    {'cellClass': note_cell.ProjectEntityCell,
		                                                             'cellDelegateClass': note_cell.ProjectEntityDelegate}),
		    ('author_date',     'Auth/Date',    'str',    False,    {'html': True,
		                                                             'cellClass': note_cell.AuthorDateSummary}),

		    ('projectname',     'Project',      'str',    False,    {'hidden': True}),

			('link_code',       'Entity',       'str',    False,    {'cellClass': note_cell.EntityCell,
		                                                             'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate}),
		    task_columns.TaskStepColumn(gridConfig=666,
				                        width = 20,
				                        hidden = junior),
		    ('author',          '',             'str',    False,    {}),

			('status',          '',             'str',    False,    {'cellClass': note_cell.NoteIconCell,
		                                                             'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate,
		                                                             'hidden': True}),

			('closed',          '',             'bool',   False,    {}),
		    ('reply_count',     'Replies',      'int',    False,    {'cellClass': note_cell.ReplyCell}),
			('created_at',      'Date',         'str',    False,    {'cellClass': note_cell.DateCell}),

			('subject',         '',             'str',    True,     {}),
			('content',         '',             'str',    True,     {'wordwrap': True,
		                                                             'html': True,
		                                                             'cellClass': note_cell.ContentCell,
		                                                             #'goddamnColorHack__setColorBasedOnValue': True,
		                                                             'lineBreaks': True,
		                                                             'showToolTip': True}),

			#('status',        'S',         'str',   False,    {'cellClass': TaskSummaryCell, 'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate, 'cellContextMenu': task_menu.TaskSummaryMenu}),
			#('to',            '',          'str',    False,    {}),
			]
##			('assets',     '',    'str',    False,    {'hidden':True}),
##			('shots',      '',    'str',    False,    {'hidden':True}),
##			('tasks',      '',    'str',    False,    {'hidden':True}),

		if junior:
			for entry in config:

				if isinstance(entry, tuple):
					entry[4]['hidden'] = entry[0] != 'all_the_shit'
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
		if junior:
			_widths.update({
			    'created_at': 45,
			    'status': 20,
			    'step': 20,
			    'type':   20,
			    'author': 50,
			    'subject': 200,
			    'content': 220})

		no_grouping = ['code', 'thumbnail','id','hack', 'path_thumbnail','path_thumbnail_source',]
		columns_hide = {}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
					'grouping': code not in  no_grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
				    'width':    _widths.get(code, 50)
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)
				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				self.columns.append(entry)

		self._add_auditing_columns()
		self.columns_by_name = dict([(c['name'], c) for c in self.columns])


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])