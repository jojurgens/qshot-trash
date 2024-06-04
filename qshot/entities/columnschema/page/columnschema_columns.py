import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot import qgrid
from qshot.qt.widgets.editDataTable import DataTableDialog

class ColumnConfig(qgrid.columns.ColumnConfig):

	def __init__(self, project, gridConfig):
		self._columns_config = [
			('hack',            '.',                'str',  False,  {'width':15, 'hidden':True, 'private':True}),
			('id',              '\nId',             'id',   False,  {}),
		    ('code',            '\nCode',           'str',  True,   {'hidden': True}),
		    ('name',            'Gui\nLabel',       'str',  True,   {}),
		    ('link_type',       'Link\nType',       'str',  qshot.DEBUGMODE,   {}),
		    ('datatype',        'Data\nType',       'str',  qshot.DEBUGMODE,   {}),
		    ('category',        '\nCategory',       'str',  True,   {}),
		    ('default_value',   'Default\nValue',   'str',  True,   {}),
		    ('default_visible', 'Default\nVisible', 'bool', True,  {}),
		    ('gui_visible',     'Visible\nin Gui',  'bool', True,  {}),
		    ('description',     '\nDescription',    'str',  True,   {}),
		    ('projectname',     'Project\nName',    'str',  True,   {}),
			('list_values',     'List\nValues',     'str',  True,   {'cellDelegateClass': ListValueDelegate}),

		]
		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {
		        'code': 228,
		        'datatype': 50,
		        'description': 208,
		        'link_type': 50,
		        'name': 132,
		        'projectname': 352,
		        'tagstr': 96,
		        'updated_by_str': 0
		        },
		    'columns_hide': {},
		    'tooltips': {
		        'priority': 'Change severity:  0=same, 1=dialogue, 2=actions, 3=sets or larger',
		    }
		}
		self.do_that_thing()
		self.columns_by_name['created_by_str']['hidden'] = False
		self.columns_by_name['created_at']['hidden'] = False


class ListValueDelegate(qgrid.delegates.BaseDelegate):
	def createEditor(self, parent, option, index):
		item = index.internalPointer()  # type: qgrid.TreeItem
		item, colConfigX, rowDataX, cellDataX = item.rowObject.getRowData(index, item)
		if item.isGroupingRow:
			return
		value = (cellDataX['value'] or '').split(',')
		self.editWidget = DataTableDialog(parent, value)
		self.editWidget.show()

		def editFinished(values):
			model = self.parent().model()
			text = u','.join([x.strip() for x in values if x.strip()])
			model.setData(index, text, QtCore.Qt.EditRole)
			model.layoutChanged.emit()
		self.editWidget.finished.connect(editFinished)