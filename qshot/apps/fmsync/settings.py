##import MySQLdb
##import MySQLdb.cursors
##from sync_hours_helpers import _log1, _log2, _log3, _log_error, _log_warn
##CURSOR, CONNECTION = None, None
##
##class Credentials(object):
##	@classmethod
##	def qshot_test(cls):
##		from qshot.sql.database import DATABASE_SETTINGS
##		ip = DATABASE_SETTINGS['mysql_hostname']
##		user = DATABASE_SETTINGS['mysql_user']
##		pw = DATABASE_SETTINGS['mysql_password']
##		db = 'qshot4_dev'
##		return [ip, user, pw, db]
##
##	@classmethod
##	def fm(cls):
##		raise RuntimeError('slkdlsdlskldkd')
##		ip = "10.40.10.1"
##		user = "qa_filemaker_jo"
##		pw = "j0k3RKhy10eEvpfinTE4rqsL"
##		db = "qa_filemaker"
##		return [ip, user, pw, db]
##
##	@classmethod
##	def fm_test(cls):
##		raise RuntimeError('slkdlsdlskldkd')
##		x = cls.fm()
##		x[-1] = 'qa_filemaker_test'
##		return x
##
##def connect_fm(set_globals=False):
##	global CURSOR, CONNECTION
##	CONNECTION = MySQLdb.connect(cursorclass=MySQLdb.cursors.DictCursor,
##	                             *Credentials.qshot_test())
##
##	CONNECTION = CONNECTION.cursor()
##	return CONNECTION
##
##def execute_fm_query(querystr, commit=False, use_default_connection=True):
##	if use_default_connection:
##		cursor = CURSOR
##		connection = CONNECTION
##		close = False
##	else:
##		connection = connect_fm()
##		cursor = connection.cursor()
##		close = True
##
##	cursor.execute(querystr)
##	result = cursor.fetchall()
##
##	querystr = querystr.replace('\n', ' ').replace('\t', ' ')
##	if querystr.lower().startswith('select'):
##		_log3('Found %i rows in FileMaker with query "%s"' % (len(result), querystr))
##	else:
##		_log3('Executed query "%s"' % querystr)
##
##	if commit:
##		connection.commit()
##
##	if close:
##		connection.close()
##	return result
##
##
##
##class FileMaker(object):
##	def __init__(self, **kwargs):
##		self.__dict__ = kwargs
##
##	def __getitem__(self, key):
##		return self.__dict__[key]
##
##	def _get_fm_stuff(self):
##		self.fm_project = self.get_fm_project()
##		if not self.fm_project:
##			self.errors.append('Found no project in FileMaker')
##			return
##
##		self.fm_activity = self.get_fm_activity()
##		if self.errors:
##			#self.fm_hours = None
##			return
##
##		self.fm_hours = self.get_fm_hours_row()
##
##	def _get_fm_stuff(self):
##		self.fm_project = self.get_fm_project()
##		if not self.fm_project:
##			self.errors.append('Found no project in FileMaker')
##			return
##
##		self.fm_activity = self.get_fm_activity()
##		if self.errors:
##			#self.fm_hours = None
##			return
##
##		self.fm_hours = self.get_fm_hours_row()
##
##	def get_fm_project(self):
##		query = 'SELECT * FROM qa_projects WHERE id=%s' % self.fm_project_id
##		project = execute_fm_query(query)
##		if project:
##			return project[0]
##
##	def get_fm_activity(self):
##		"""
##		While Qshot tasks have steps that are just a text string, FM has
##		corresponding activites on a per project basis. For assets, these are
##		grouped by asset tyoe, so that we have separate activiities for char:model,
##		char:rig, and so on. So we need to match on just step for sequences -
##		and asset type + step for assets"""
##		query = SELECT_FM_ACTIVITY.format(**self.__dict__)
##		result = execute_fm_query(query)
##		logmsg =  'for {fm_project[name]}/{step}/{_asset_types}'.format(**self.__dict__)
##		if not result:
##			_log3('Found no fm activity %s. Once more, with feeling...' % logmsg)
##			query2 = SELECT_FM_ACTIVITY.format(_asset_types='prop',
##											   step=self.step,
##											   fm_project_id=self.fm_project_id)
##			result = execute_fm_query(query2)
##
##		if len(result) > 1:
##			self.errors.append('Found more than one matching activity %s' % logmsg)
##			_log_error(self.errors[-1])
##			return
##		if not result:
##			self.errors.append('Found no matching activity %s' % logmsg)
##			_log_error(self.errors[-1])
##			return
##
##		_log2('Found fm activity %s %s' % (result[0]['Name'], logmsg))
##		return result[0]
##
##	def get_fm_hours_row(self):
##		"""Get the qa_hours row that corresponds to current project/step/user/day"""
##		if self.errors:
##			self.errors.append('Unable to get fm hours row')
##			_log1(self.errors[-1])
##			return
##
##		query = SELECT_FM_HOURS.format(year=self.date.year,
##									   month=self.date.month, **self.__dict__)
##		result = execute_fm_query(query, 'get_fm_hours_row')
##		if result:
##			assert len(result)==1
##			return result[0]