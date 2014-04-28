import qshot.entities.qgrid
import qshot.entities.note.page.note_columns as note_columns
IS_DEV = True
class ColumnConfig(note_columns.ColumnConfig):

	def _config(self, *x):
		return [
		    ('hack',          '.',         'str',    False,   {'width':15, 'hidden':True, 'private':True}),
			('id',            '',          'id',     False,   {'hidden': not IS_DEV}),

			('status',        '',          'str',    False,    {'hidden': False,
		                                                        'cellClass': note_columns.NoteIconCell,
		                                                        'cellDelegateClass': qshot.entities.qgrid.IconTextDelegate}),

			('closed',        '',          'bool',    False,    {'hidden': True}),

			('created_at',    'Date',      'str',    False,    {}),
			#('status',        'S',         'str',   False,    {'cellClass': TaskSummaryCell, 'cellDelegateClass': task_cell.IconTextDelegate, 'cellContextMenu': task_menu.TaskSummaryMenu}),
			('author',        '',          'str',    False,    {}),
			#('to',            '',          'str',    False,    {}),
			('reply_count',   'Replies',   'int',    False,    {}),
			('subject',       '',          'str',    False,    {}),
			('content',       '',          'str',    False,    {})]