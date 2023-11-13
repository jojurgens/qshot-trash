from __future__ import print_function
import qshot
from qshot import qgrid
import qshot.icons2 as qicons
import qshot.gui.widgets.tagEditor as tagEditor
import qshot.gui.widgets.loginWidget as login

class ColumnConfig(qgrid.columns.ColumnConfig2):
	def getColumnsData(self):
		EDIT = True
		HIDDEN = {'hidden':True}

		columns = [
			('hack',                   '.',                      'str',    False,    {'hidden':True, 'private':True}),
			('id',                     'Qshot id',               'int',    False,    HIDDEN),
			('category',               '',                       'str',    True,     {}),
			('code',                   '',                       'str',    EDIT,     HIDDEN),
			('name',                   '',                       'str',    EDIT,     {}),
##			tagEditor.TagColumn4(),
			#('primary_owner_name',    'Owner/Location',         'str',    EDIT,     {}),
			('username',              'User',                    'str',    False,    {'cellContextMenu': UserListMenu,
																					  'showMenuOnSingleClick': True,
																					  'showMenuOnSingleClickWhenMultipleSelected': True}),
			('last_login',            'Logged In',               'str',    False,    {}),
			('last_login_registered', 'Last Login\nRegistered',  'date',   False,    {'hidden': True}),
			('user_id',                '',                       'int',    False,    {'hidden': True}),
			('monthly_price',          '',                       'int',    False,    {}),

			('qshot',                     '\nDeploy',            'str',    EDIT,    {'columnGroup': 'Pipeline', 'headerIconPath': qicons.film.clapper_blue}),
			('qshot_branch',              '\nBranch',            'str',    True,    {'columnGroup': 'Pipeline', 'headerIconPath': qicons.film.clapper_blue}),
			#('qshot_master',              '\nMaster',            'str',    EDIT,    {'columnGroup': 'Pipeline', 'headerIconPath': qicons.film.clapper_blue}),
			#('qshot_35',                  '\nAlpha',             'str',    EDIT,    {'columnGroup': 'Pipeline', 'headerIconPath': qicons.film.clapper_blue}),
			('qshot_last_launch',         'Last\nUsed',          'str',    EDIT,    {'columnGroup': 'Pipeline', 'headerIconPath': qicons.film.clapper_blue}),
			('qshot_last_launchtime',     'Launch\nTime',        'date',   EDIT,    {'columnGroup': 'Pipeline', 'headerIconPath': qicons.film.clapper_blue}),
			('qshot_last_launch_maya',    'Maya Last\nUsed',     'str',    EDIT,    {'columnGroup': 'Pipeline', 'headerIconPath': qicons.film.clapper_blue}),
			('qshot_last_launchtime_maya','Maya Launch\nTime',   'date',   EDIT,    {'columnGroup': 'Pipeline', 'headerIconPath': qicons.film.clapper_blue}),
			('location',                   '',                   'str',    EDIT,    {}),
			#('linux',                      '',                   'bool',   True,    {}),
			('os',                         '',                   'str',    True,    {}),

			('device_type',                'Type',                'str',    EDIT,   {'columnGroup': 'Hardware', 'hidden': True}),
			('ip_address',                  '',                   'str',    EDIT,   {'columnGroup': 'Hardware', 'hidden': True}),
			('manufacturer',                '',                   'str',    False,  {'columnGroup': 'Hardware'}),
			('processor_type',              'CPU type',           'str',    False,  {'columnGroup': 'Hardware', 'hidden': True}),
			('gpu',                         'GPU',                'str',    False,  {'columnGroup': 'Hardware', 'hidden': True}),
			('raw_model',                   '',                   'str',    False,  {'columnGroup': 'Hardware', 'hidden': True}),
			('human_readable_memory',       'RAM',                'int',    False,  {'columnGroup': 'Hardware'}),
		]
		#('python_benchmark',       'Python\nBenchmark','int',   EDIT,      {'columnGroup': 'Hardware'}),
		#('qshot_maya',            'Qshot\nMaya',      'str',   EDIT,       {'columnGroup': 'Pipeline', 'hidden': True}),
		#('python',                 'Python\nVersion',  'str',   EDIT,      {'columnGroup': 'Software', 'hidden': True}),# 'headerIconPath': qicons.logos.python}),
		#('python_deploy',          'Python\nDeploy',   'str',   EDIT,      {'columnGroup': 'Software', 'hidden': True}),# 'headerIconPath': qicons.logos.python}),
		#('rv',                     'Rv\nVersion',      'str',   EDIT,      {'columnGroup': 'Pipeline', 'hidden': True}),#, 'headerIconPath': qicons.logos.rv}),
		#('maya2020',               'Maya\n2020',       'str',   EDIT,      {'columnGroup': 'Software', 'hidden': True}),
		#('maya2022',               'Maya\n2022',       'str',   EDIT,      {'columnGroup': 'Software', 'hidden': True}),
		return columns

	def getSettingsData(self):
		args = {
			'defaultColumnWidths': {
				'category': 95,
				'code': 148,
				'created_at': 94,
				'created_by_str': 100,
				'device_type': 91,
				'gpu': 165,
				'human_readable_memory': 54,
				'ip_address': 74,
				'last_login': 119,
				'location': 102,
				'manufacturer': 103,
				'name': 169,
				'os': 118,
				'processor_type': 197,
				'qshot': 51,
				'qshot_35': 87,
				'qshot_branch': 53,
				'qshot_last_launch': 80,
				'qshot_last_launchtime': 112,
				'qshot_master': 82,
				'raw_model': 122,
				'rv': 57,
				'tagstr': 126,
				'updated_at': 158,
				'updated_by_str': 106,
				'username': 73
			}
		}
		return args


	def _add_auditing_columns(self, defaultWidths=None,
		                      auditColumnsVisible=None, columnCodes=None, **kwargs):
		colummn_names = [c['code'] for c in self.columns]
		for code, name, datatype in [
	        ('created_by_str',    'Registered by',  'userlist'),
	        ('created_at',        'Registered on',  'date'),
	        ('updated_by_str',    'Updated by',  'userlist'),
	        ('updated_at',        'Updated on',  'date')]:
			if code not in colummn_names:
				entry = self._create_column_entry(
					code = code,
					name = name, datatype = datatype,
					defaultWidths = defaultWidths,
					editable = False,
					hidden  =  code in ('created_by_str','updated_by_str'),
					auditing  =  True,
					columnGroup = 'Auditing'
				)
			self.columns.append(entry)


class UserListMenu(login.UserListMenu):
	def userSelected(self, user):
		self.hideHideHideDamnit = True
		super(UserListMenu, self).userSelected(user)
		self.close()

	def showEvent(self, event):
		if hasattr(self, 'hideHideHideDamnit'):
			self.hide()
		else:
			super(UserListMenu, self).showEvent(event)

