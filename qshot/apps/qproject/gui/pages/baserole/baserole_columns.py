from qshot import qgrid

class ColumnConfig(qgrid.columns.ColumnConfig):
	def __init__(self, project, gridConfig):

		self._columns_config = [
			# code,             name  datatype  editable,  hidden  config
			('id',             '',    'int',       False,  False,  {}),
			('order',          '',    'int',       True,   False,  {}),
			('code',           '',    'str',       True,   False,  {}),
			('label_no',       '',    'str',       True,   False,  {}),
			('label_en',       '',    'str',       True,   False,  {}),
			('location',       '',    'str',       True,   False,  {}),
			('category',       '',    'str',       True,   False,  {}),
			('cost_day',       '',    'int',       True,   False,  {}),
			('description',    '',    'str',       True,   False,  {}),
			('responsibility', '',    'str',       True,   False,  {}),
			('requirements',   '',    'str',       True,   False,  {}),
			('bonus',          '',    'str',       True,   False,  {}),
		]

		self.args = {
		    'gridConfig': gridConfig or {},
		    'no_grouping': [],
		    'defaultColumnWidths': {},
		    'columns_hide': [],
		    'tooltips': {}
		}
		self.do_that_thing()