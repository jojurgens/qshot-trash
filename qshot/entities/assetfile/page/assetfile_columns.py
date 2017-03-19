import sys, time
_MAYA = False#'maya' in sys.executable
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
from qshot.qgrid.columns import Column
import qshot.qgrid.data
from qshot.entities.task.page.task_summary import TaskSummaryColumn
from qshot.gui.datatypes.thumbnail import ThumbnailColumn
from qshot.qt.color import Color2

IS_DEV = False
edit = True

class SummaryCell(qshot.qgrid.data.Cell):
	def set_data(self):
		tm = time.time()

		import qshot.entities.version.page.version_columns as kuk
		try:
			kuk.SummaryCell_setDATA(self)
		except Exception as err:
			if CONFIG.IS_DEV:
				self.value_display = repr(err)
			else:
				self.value_display = self._rowSourceData['code']

		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

class RenderSummaryCell(qshot.qgrid.data.Cell):
	def set_data(self):
		tm = time.time()

		import qshot.entities.version.page.version_columns as kuk
##		if 0:
####			if not self._rowSourceData['data']:
####				self.value_display = ''
####				return ''
####			data = self._rowSourceData['data'].copy()
####
####			data.update({'date':'?', 'ext': '?', 'age': '?'})
####			if data['file_modified']:
####				data['date'] = str(data['file_modified']).split(' ')[0]
####			data['age'] = h.time_ago(data['file_modified'])
####			if data['path_origin']:
####				data['ext']  = data['path_origin'].split('.')[-1]
####			elif data['path']:
####				data['ext']  = data['path'].split('.')[-1]
####
####			data['f'] = '<b><font color=grey>'
####			data['ff'] = '<font></b>'
####			text = ' '
####			if data['status']:
####				text = '<img src=":/status/{status}"> '.format(**data)
####			text += '<b><font color="lightBlue">%s<font></b><br>' % data['name']
####			if data['version']:
####				text += '{f}Version:{ff} {version}<br>'.format(**data)
####			if  data['type']:
####				text += '{f}Type:{ff} {type}<br>'.format(**data)
####			text += ('{f}Date:{ff} {date} ({age})<br>'
####					 '{f}Added By:{ff} {created_by_str}<br>').format(**data)
####			self.value = data['code']
####			self.value_display = text
####			return text
		try:
			kuk.RenderSummaryCell_setDATA(self)
		except Exception as err:
			self.value_display = 'RenderSummaryCell error: '+repr(err)
##			if CONFIG.IS_DEV:
##				self.value_display = 'RenderSummaryCell error: '+repr(err)
##			else:
##				self.value_display = self._rowSourceData['code']
		self._time = time.time()-tm
		return self.value_display
	setGridDatax = set_data

class ColumnConfig(object):#import qshot.qgrid.grid_delegate as delegate

	def __init__(self, projectname='', gridConfig=None,  **swallow):
		# TODO: Need to pass ENTIRE project dict, WITH future implementation of projectConfig
		_audit_column = {'hidden': True,
		                 'textColor': Color2('grey'),
		                 'columnGroup': 'Auditing'}

		_audit_column_wordwrap = {'hidden': True, 'columnGroup': 'Auditing', 'wordwrap':True}

		_columns_config = [
			('hack',          '.',         'str',      False,   {'hidden':True, 'width':15, 'private':True}),
			ThumbnailColumn(gridConfig=gridConfig),
			('id',            '',          'id',       False  , {'hidden':True}),
			('projectname',    'Project',   'str',      False, _audit_column),

			#('created_at',     '',          'str',      False, _audit_column),
			('created_by_id',  '',          'str',      False, _audit_column),
			#('created_by_str', '',          'str',      False, _audit_column),

			('updated_at',     '',          'str',      False, _audit_column),
			('updated_by_id',  '',          'str',      False, _audit_column),
			('updated_by_str', '',          'str',      False, _audit_column),

			('project_id',     '',          'int',      False, _audit_column),
			('asset_id',       '',          'int',      False, _audit_column),
			('sequence_id',    '',          'int',      False, _audit_column),
			('shot_id',        '',          'int',      False, _audit_column),
			('take_id',        '',          'int',      False, _audit_column),
			('file_created',   '',          'str',      False, _audit_column),
			('frame',          '',          'str',      False, _audit_column),
			('link_code',      '',          'str',      False, _audit_column),
			('link_type',      '',          'str',      False, _audit_column),
			('step',           '',          'str',      False, _audit_column),
			('show_in_project_gallery','',  'bool',     True, _audit_column),
		    ('_thumbnail',     'Thumbnail Text','str',  True,  _audit_column_wordwrap),

		    ('code',          '',          'str',      True  , {'hidden':True}),
		    ('summary',       '',          'str',      False  , {'html': True, 'cellClass': SummaryCell}),
		    ('render',        '',          'str',      False  , {'html': True, 'cellClass': RenderSummaryCell}),
		    ('comment',       '',          'str',      True   , {'wordwrap': True, 'lineBreaks': True}),
		    ('name',          '',          'str',      True   , {'hidden':True}),
		    ('type',          '',          'str',      True   , {'hidden':True}),
		    ('version',       '',          'str',      True   , {'hidden':projectname!='knutsen'}),
		    ('status',        '',          'str',      False  , {'hidden':True}),
		    ('status_changed','',          'datetime', False  , {'hidden':True}),
		    ('format',        '',          'str',      True   , {'hidden':True}),
		    ('file_modified', 'Modified',  'datetime', False  , {'hidden':True}),
		    ('file_size_pretty', 'Size',   'datetime', False  , {'hidden':True}),
		    ('created_at',  'Date Added',  'datetime', False  , {'hidden':True}),
		    ('created_by_str', 'Added By', 'str',      False  , {'hidden':True}),
		    ('path_origin',    'Path',     'str',      False  , {'hidden':True, 'wordwrap': 1}),
		    ('path',           'Path Qshot Cache','str',False , {'hidden':True, 'wordwrap': 1,
		                                                         })
		]
		_widths = {'code': 244,
		           'comment': 278,
		           'created_at': 111,
		           'created_by_str': 50,
		           'file_modified': 65,
		           'file_size_pretty': 84,
		           'format': 50,
		           'id': 30,
		           'name': 231,
		           'path': 0,
		           'path_origin': 10,
		           'render': 111,
		           'status': 50,
		           'summary': 237,
		           'thumbnail': 142,
		           'type': 73,
		           'version': 85}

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