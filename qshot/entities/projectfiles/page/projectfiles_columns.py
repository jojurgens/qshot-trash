import time
from qshot.qt import QtGui
from qshot.qgrid.columns import Column
from qshot.loggers import register_logger, get_logname
import qshot.qgrid.data
import qshot.qgrid.delegates
import qshot.qgrid.columns as qgrid_columns
import qshot.qgrid.data as qgrid_data
import qshot.entities.qgrid as qqgrid
import qshot.config_tasks as conftasks
import qshot.icons2 as qicons
_LOGNAME = get_logname(__file__)


class ProjectFilesIconCell(qgrid_data.Cell):

	def __init__(self, *args, **kwargs):
		self._steps = conftasks.get_steps_all()
		self.PIXMAP = {}
		super(ProjectFilesIconCell, self).__init__(*args, **kwargs)

	def setCellData(self):
		tm = time.time()

		code = self._columnConfig.code
		data = self._rowSourceData.get(code)
		self.value =  self.value_sort = self.value_display = data or ''

		img = None
		#if code=='status' and self._rowSourceData['closed']:
		#	img = _ICONS['status']['closed']
		if self.value:
			if code=='category':
				if data == 'Master':
					img = qicons.gui.checkbox_12_blue
				elif data == 'Public':
					img = qicons.gui.checkbox_12_green
			elif code=='step':
				step = self._steps.get(data)
				if step:
					img = step.icon
			elif code=='code':
				if data.lower().endswith('.ma'):
					img = qicons.filetypes.ma
				elif data.lower().endswith('.mb'):
					img = qicons.filetypes.mb
				elif data.lower().endswith('.xgen'):
					img = qicons.filetypes.txt
				elif data.lower().endswith('.yaml'):
					img = qicons.filetypes.csv
				elif data.lower().endswith('.py'):
					img = qicons.filetypes.py
				elif not data[-3] == '.':
					img = qicons.folders.folder

		if img:
			if img not in self.PIXMAP:
				self.PIXMAP[img] = QtGui.QPixmap(img)
			self.pixmap = self.PIXMAP[img] # do it like other delegates, should be a method

		self._time = time.time()-tm
		return self.value_display


def _delegate_getColors(data, fontColor, backgroundColor):
	rowData = data._rowSourceData
	if rowData['entity_type'] == 'ProjectFile':
		if not rowData['exists']:
			fontColor = QtGui.QColor(133,133,133)
		elif rowData['category'] == 'Public':
			fontColor = QtGui.QColor('#75e194') # green
		elif rowData['category'] == 'Master':
			fontColor = QtGui.QColor('#7ab6f4') # blue

	return fontColor, backgroundColor

class ProjectFileDelegate(qshot.qgrid.delegates.BaseDelegate):
	def getColors(self, painter, option, index, data, *args, **kwargs):
		fontColor, backgroundColor = \
		    super(ProjectFileDelegate, self).getColors(painter, option, index, data, **kwargs)
		return _delegate_getColors(data, fontColor, backgroundColor)

class ProjectFileIconDelegate(qqgrid.IconTextDelegate):
	def getColors(self, painter, option, index, data, *args, **kwargs):
		fontColor, backgroundColor = \
		    super(ProjectFileIconDelegate, self).getColors(painter, option, index, data, **kwargs)
		return _delegate_getColors(data, fontColor, backgroundColor)



IS_DEV = False
class ColumnConfig(qgrid_columns.ColumnConfig):#import qshot.qgrid.grid_delegate as delegate
	__debug = register_logger(_LOGNAME + '.ColumnConfig').debug
	def __init__(self, projectname=None, **swallow):
		self.__debug('')
		SM = projectname in ('hakkebakke','solan3')
		_columns_config = [
			('hack',          '.',        'str',   False,  {'width':15, 'hidden':True, 'private':True}),
			('code',          'Path',     'str',   False,  {'cellClass': ProjectFilesIconCell,
		                                                    'cellDelegateClass': ProjectFileIconDelegate}),
			('id',            '',         'id',    False,  {'width':15, 'hidden':True, 'private':True}), # stupid qgrid needs it
			('step',          '',         'str',   False,  {'cellClass': ProjectFilesIconCell,
		                                                    'cellDelegateClass': ProjectFileIconDelegate}),
			('is_master',     'Master',   'str',   False,  {'hidden':True, 'private':True}),
			('is_public',     'Public',   'str',   False,  {'hidden':True, 'private':True}),
			('is_file',       'File',     'str',   False,  {'hidden':True, 'private':True}),
			('is_dir',        'Folder',   'str',   False,  {'hidden':True, 'private':True}),
		    ('type',          '',         'str',   False,  {'hidden':True}),
		    ('category',      '',         'str',   False,  {'hidden':True}),
##		                                                    'cellClass': ProjectFilesIconCell,
##		                                                    'cellDelegateClass': ProjectFileIconDelegate}),
			('exists',        '',         'bool',  False,  {'hidden':True}),
			('date',          '',         'str',   False,  {}),
			('file_type',     '',         'str',   False,  {'hidden':True})
		]

		colWidths = {' ': 30,
		             'category': 58,
		             'code': 410,
		             'date': 111,
		             'exists': 39,
		             'file_type': 54,
		             'hack': 0,
		             'id': 10,
		             'is_dir': 10,
		             'is_file': 10,
		             'is_master': 10,
		             'is_public': 10,
		             'step': 62,
		             'type': 50}

		self.args = {'defaultColumnWidths': colWidths,
		             'gridConfig': {},
		             'no_grouping': ['code']}

		self.columns = []
		columnconfig = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
				    'cellDelegateClass': config.get('cellDelegateClass', ProjectFileDelegate),
				    #'cellClass': ProjectFilesIconCell,
##				    'tooltip': cuts.HELP.get(code,''),
##				    #'toolTip': cuts.HELP.get('code',''),
##					#'grouping': code not in  no_grouping,

					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)
				#col['headerName'] = code

				#if code in self.defaultColumnWidths:
				#	col['width'] = self.defaultColumnWidths[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, Column):
					raise TypeError(str(entry))
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self._columns_config = _columns_config
		self.do_that_thing()
		#self.columns_by_name = dict([(c['name'], c) for c in self.columns])


	def get_nicename(self, name): # not touched
		return ' '.join([x.capitalize() for x in name.split('_')])