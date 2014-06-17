import sys
_MAYA = False#'maya' in sys.executable
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
import qshot.qgrid.data
from qshot.entities.task.page.task_cell import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn

IS_DEV = False
edit = True

class SheMale(qshot.qgrid.data.Cell):
	def set_data(self):
		import qshot.entities.version.page.version_columns as kuk
		try:
			return kuk.SheMale_setDATA(self)
		except Exception as err:
			if CONFIG.IS_DEV:
				self.value_display = repr(err)
			else:
				self.value_display = self._rowSourceData['code']
			return self.value_display

class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', gridConfig=None,  **swallow):
		# TODO: Need to pass ENTIRE project dict, WITH future implementation of projectConfig
		_columns_config = [
			('hack',          '.',         'str',      False,   {'hidden':True, 'width':15, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',            '',          'id',       False  , {'hidden':True}),
		    ('code',          '',          'str',      False  , {'hidden':True}),
		    ('summary',       '',          'str',      False  , {'html': True, 'cellClass': SheMale}),
		    ('comment',       '',          'str',      True   , {'wordwrap': True, 'lineBreaks': True}),
		    ('name',          '',          'str',      True   , {'hidden':True}),
		    ('type',          '',          'str',      True   , {'hidden':True}),
		    ('version',       '',          'str',      True   , {'hidden':projectname!='knutsen'}),
		    ('status',        '',          'str',      False  , {'hidden':True}),
		    ('format',        '',          'str',      False  , {'hidden':True}),
		    ('file_modified', 'Modified',  'str',      False  , {'hidden':True}),
		    ('file_size_pretty', 'Size',   'str',      False  , {'hidden':True}),
		    ('created_at',  'Date Added',  'str',      False  , {'hidden':True}),
		    ('created_by_str', 'Added By', 'str',      False  , {'hidden':True}),
		    ('path_origin',    'Path',     'str',      False  , {'hidden':True, 'wordwrap': 1}),
		    ('path',           'Path Qshot Cache','str',False , {'hidden':True, 'wordwrap': 1, 'private':True})
		]
		_widths = {'code': 293,
		           'file_modified': 65,
		           'file_size_pretty': 84,
		           'hack': 0,
		           'id': 0,
		           'name': 271,
		           'path': 214,
		           'status': 50,
		           'tagstr': 50,
		           'summary': 180,
		           'thumbnail': 90,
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
				if entry.code in _widths:
					entry.width = _widths[entry.code]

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