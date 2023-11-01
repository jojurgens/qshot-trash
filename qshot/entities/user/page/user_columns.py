from __future__ import print_function

import qshot
from qshot import qgrid
from qshot import loggers
from qshot.qsix import range2


class ColumnConfig(qgrid.columns.ColumnConfig):
	_log = loggers.getLogger(__name__ + '.ColumnConfig')

	def __init__(self, project, gridConfig):
		"""
		NEW COLUMNS 2023-10:
		    title         = sq.Column(sq.Unicode(255),default=u'')
		    remote        = sq.Column(sq.Boolean,     default=0)
		    postcode      = sq.Column(sq.Integer)
		    address       = sq.Column(sq.Unicode(256),default=u'')
		    city          = sq.Column(sq.Unicode(87), default=u'')
		    country       = sq.Column(sq.Unicode(16), default=u'')
		    nationality   = sq.Column(sq.Unicode(32), default=u'')
		    languages     = sq.Column(sq.Unicode(128), default=u'')
		    start_date    = sq.Column(sq.DateTime)
		    end_date      = sq.Column(sq.DateTime)
		    payment_type  = sq.Column(sq.String(13))
		"""


		_columns_config = [
		    # code            name           type     editable  hidden   html   config
			('hack',          '.',           'str',   False,    {'width':15, 'hidden':True, 'private':True}),
			('thumbnail',     '',       'thumbnail',  False,    {}),
			('id',            'Database id',  'int',  False,    {'hidden': True, 'columnGroup': 'Database'}),
			#('fm',           fm+'id',        'int',  True,     {'hidden': True, 'columnGroup': 'Database'}),
			('tb',            'TidsBanken id','int',  True,     {'hidden': True, 'columnGroup': 'Database'}),
			#('fm_shortname', fm+'Shortname', 'str',  True,     {'hidden': True, 'columnGroup': 'Database'}),
			#('fm_nickname',  fm+'Nickname',  'str',  True,     {'hidden': True, 'columnGroup': 'Database'}),
			('firstname',     'First Name',   'str',  True,     {'hidden': True, 'multiEdit':False}),
			('lastname',      'Last Name',    'str',  True,     {'hidden': True, 'multiEdit':False}),
			('name',          '',             'str',  True,     None),
		    #('code',         '',             'str',  True,     {'hidden': True, 'multiEdit':False}),
		    ('shortname',     'Shortname',    'str',  True,     {'hidden': False,'multiEdit':False}),
			('login',         'Computer Login','str', True,     {'hidden':False}),
		    #('aliases',      '',             'str',  True,     {'hidden': True, 'multiEdit':True}),
		    #('signature',    'Signature',    'str',  True,     {'hidden': True, 'multiEdit':False}),
			('email',         '',             'str',  True,     {'multiEdit':True}),
			('email_private', 'Email Private','str',  True,     {'multiEdit':True}),
			('phone',         '',             'str',  True,     {'multiEdit':True}),
			#('shotgun_status''',             'str',  True,     {'hidden': not IS_DEV}),
			#('tag_str',      'Tags',         'str',  True,     {'wordwrap':True}),
			('title',         '',             'str',   True,    {'multiEdit':True}),
		    ('payment_type'   '',             'str',   True,    {'hidden': True, 'multiEdit':True}),
			('active',        '',             'bool',  True,    None),
			('start_date',    '',             'date',  True,    {'hidden': True, 'multiEdit':False}),
			('end_date',      '',             'date',  True,    {'hidden': True, 'multiEdit':False}),
		    ('long_gone',     '',             'bool',  True,    {'hidden': True}),
		    ('assign_tasks',  '',             'bool',  True,    {}),
		    ('qshot_user',    '',             'bool',  True,    {}),
		    ('remote',        '',             'bool',  True,    {}),
		    ('location',      '',             'str',   True,    {}),
			#('name_os',       'Computer Username','str', True, {'hidden':True}),
		    ('info',          '',                 'str', True, {'wordwrap':True})

		]

		columns_width = {'active': 44,
		                 'code': 40,
		                 'email': 139,
		                 'email_private': 152,
		                 'firstname': 60,
		                 'hack': 0,
		                 'id': 20,
		                 'info': 101,
		                 'lastname': 40,
		                 'login': 50,
		                 'long_gone': 50,
		                 'name': 142,
		                 'phone': 70,
		                 'sg': 40,
		                 'shotgun_status': 40,
		                 'tag_str': 144,
		                 'thumbnail': 27,
		                 'timetracker_id': 40}


		self.columns = []
		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				code, name, datatype, editable, config = entry
				config = config or {}

				col = {
					'code':     code,
					'name':     code,
					#'grouping': code not in  no_grouping,
					'nicename': name or self.get_nicename(code),
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)

				if code in columns_width:
					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				#if not isinstance(entry, qgrid.columns.ColumnConfig):
				#	raise TypeError(str(entry))
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self._add_auditing_columns()

	def _phone_dataSetter():
		print([ phonestr[start:start+3] for start in range2(0, len(phonestr), 3) ])
