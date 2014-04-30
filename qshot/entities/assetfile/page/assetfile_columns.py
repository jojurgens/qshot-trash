import sys
edit = True#'jj' in __file__
_MAYA = False#'maya' in sys.executable
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
from qshot.entities.task.page.task_cell import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn

import qshot.qt.icons as qicons
IS_DEV = False
class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', gridConfig=None,  **swallow):
		_columns_config = [
			('hack',          '.',         'str',      False,   {'width':15, 'hidden':True, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',            '',          'id',       False,   {'hidden': not IS_DEV}),
		    ('code',          '',          'str',      False  , {'wordwrap': 1}),
		    ('name',          '',          'str',      False  , {'hidden': True, 'wordwrap': 1}),
		    ('type',          '',          'str',      False  , {}),
		    ('status',        '',          'str',      False  , {}),
		    ('format',        '',          'str',      False  , {}),
		    #('tag_str',       'Tags',      'str',      False  , {'wordwrap': 1}),
		    ('file_modified', 'Modified',  'str',      False  , {}),
		    ('file_size_pretty', 'Size',   'str',      False  , {}),
		    ('created_at', 'Date Added',  'str',      False  , {}),
		    ('created_by_str', 'Added By',   'str',      False  , {}),
		    ('path_origin',    'Path',      'str',      False  , {'wordwrap': 1}),
		    ('path',           'Path qShot Cache',      'str',      False  , {'wordwrap': 1, 'private':True})
		]
		_widths = {'code': 293,
		           'file_modified': 65,
		           'file_size_pretty': 84,
		           'hack': 0,
		           'id': 0,
		           'name': 271,
		           'path': 214,
		           'status': 50,
		           'tag_str': 50,
		           'thumbnail': 27,
		           'type': 50}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
					#'grouping': code !  no_grouping,
				    'width':    _widths.get(code, 50),
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

##				if code in columns_width:
##					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])

	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])



if __name__=='__main__':
	from qshot.sql.model import Assetfile
	files = Assetfile.find(Assetfile.projectname==None)
	for f in files:
		if f.project:
			f.projectname = f.project.code
			print f.projectname
	Assetfile.commit()