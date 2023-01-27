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
		    'defaultColumnWidths': {' ': 35,
									'bonus': 286,
									'code': 160,
									'cost_day': 63,
									'description': 72,
									'label_en': 129,
									'label_no': 119,
									'location': 114,
									'requirements': 49,
									'responsibility': 137},
		    'columns_hide': [],
		    'tooltips': {}
		}
		self.do_that_thing()