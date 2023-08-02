from __future__ import print_function, division

import os, sys
import datetime as dt
if sys.version_info.major==3:
	basestring = str

opd = os.path.dirname
sys.path.insert(0, opd(opd(__file__))) # sys.path hack allowed
import _qshot_bootstrap
sys.path.pop(0) # sys.path hack allowed

def startup():
	if not _qshot_bootstrap.__started__:
		_qshot_bootstrap.set_sys_path()
		_qshot_bootstrap.__started__ = dt.datetime.now()

# ------------------------------------------------------------------------------
_USER_REST_TEST = False # 'dev' in __file__
class LoggedInUser(object):
	_USERNAME = _qshot_bootstrap.USERNAME
	_USER = None

	@classmethod
	def _rest_hack(cls, filters):
		from qshot.api._base import DEFAULT_USER_COLUMNS
		from qshot import _api_request
		_api_request('qclock/qshot/info')
		users = _api_request('qclock/qshot/users',
		                     filters = filters,
		                     columns = DEFAULT_USER_COLUMNS)
		return users

	def _get_user(cls):
		import qshot, qshot.constants, qshot.startup
		if cls._USERNAME in ('qshot', 'qube', 'deadline', 'admin'):
			if cls._USER is None or cls._USER.code not in ('qshot', 'qube', 'deadline'):
				from qshot.sql.model import User
				user = User.find_one(User.code=='qshot',
				                     precommit=False) # this causes some problems with events.py, it seems
				return cls._set_user_properties(user)
			return cls._USER

		if not cls._USER:
			if qshot.REST or _USER_REST_TEST:
				users = cls._rest_hack([['login', 'is', cls._USERNAME]])
			else:
				# Do not precommit this query - User may be fetched by an SqlAlchemy
				# event in the middle of another commit!
				from qshot.sql.model import User
				users = User.find(User.login==cls._USERNAME,
					              precommit=False)

			if not users:
				# Once more, with feeling
				if qshot.REST or _USER_REST_TEST:
					users = cls._rest_hack([['email', 'is', cls._USERNAME+'@qvisten.no']])
				else:
					from qshot.sql.model import User
					users = User.find(User.email==cls._USERNAME+'@qvisten.no',
						              precommit=False)

			if len(users)==1:
				return cls._set_user_properties(users[0])
			else:
				if qshot.REST or _USER_REST_TEST:
					users = cls._rest_hack([['shortname', 'is', "Unknown User"]])
				else:
					from qshot.sql.model import User
					users = User.find(User.shortname=='Unknown User',
						              precommit=False)
				if users:
					return cls._set_user_properties(users[0])
				elif os.getenv('QSHOT_SQLITE'):
					demo_user = qshot.startup.create_default_user('Demo User')
					return cls._set_user_properties(demo_user)
				else:
					# Do we have any users at all
					users = User.find()
					if len(users)==1:
						# Probably a brand new Qshot installation
						return cls._set_user_properties(users[0])
					elif not users:
						default_user = create_default_user(name='qshot')
						return cls._set_user_properties(default_user)

		try:
			return cls._USER
		except Exception as err:
			# SQA sometimes raises exc.InvalidRequestError(Can't reconnect until invalid transaction is rolled back"
			if 'until invalid transaction is rolled back' in str(err):
				from qshot.sql.helpers import disaster_recovery
				disaster_recovery('LoggedInUser InvalidRequestError')
				return cls._get_user()

	_get_user = classmethod(_get_user)

	def _set_user_properties(cls, user):
		from qshot.core.support import _entity_hash
		cls._USER = user
		if hasattr(user, 'extract'):
			cls._userdata = user.extract()
		else:
			if isinstance(user, dict):
				cls._userdata = user
			else:
				cls._userdata = user.__dict__
		cls._userhash = _entity_hash(user)
		return user
	_set_user_properties = classmethod(_set_user_properties)

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	def _get_username(cls):
		import qshot
		qshot.RAISE_HELL('username')
		return cls._get_user()['shortname']
	_get_username = classmethod(_get_username)

	def _get_user_shortname(cls):
		return cls._get_user()['shortname']
	_get_user_shortname = classmethod(_get_user_shortname)

	def _get_user_id(cls):
		return cls._get_user()['id']
	_get_user_id = classmethod(_get_user_id)

	def _get_userdata(cls):
		cls._get_user()
		return cls._userdata
	_get_userdata = classmethod(_get_userdata)

	name       = _ClassProperty(_get_user_shortname, None)
	user       = _ClassProperty(_get_user, None)
	id         = _ClassProperty(_get_user_id, None)
	shortname  = _ClassProperty(_get_user_shortname, None)
	data       = _ClassProperty(_get_userdata, None)

	@classmethod
	def set_user(cls, user):
		if isinstance(user, dict):
			user = _LoggedInUserData(user)
		cls.clear(refetch=False)

		if isinstance(user, basestring):
			cls._USERNAME = user
			return cls._get_user()
		else:
			if isinstance(user, dict):
				user = _LoggedInUserData(user)

			cls._USERNAME = user['login']
			cls._USER = user

		cls._set_user_properties(user)
		return user


	@classmethod
	def clear(cls, refetch=True):
		# Used by replace_sessions, since user instance on this will belong to
		# an expired session. Though seriously, why would we need cls._USER to
		# be an SqlAlchemy instance?
		import qshot
		if qshot.REST or _USER_REST_TEST:
			return
		cls._USER = None
		if hasattr(cls, '_userdata'):
			del cls._userdata, cls._userhash

		if refetch:
			# Get user again immediately. Up until now, we've done this lazily when
			# it's needed, but there are some edge cases where a new Sqlalchemy
			# record gets created and THEN the user is fetched during record
			# creation in order to set the created_by property. This may lead to
			# problems with the new sqa instance not being committed yet
			cls._get_user()

	@classmethod
	def _refetch_from_db(cls):
		"""Fetch SqlAlchemy record for currently logged in user"""
		# The _USER property on this class is an SqlAlchemy instance, which causes
		# some problems every now and then when session is replaced and the user
		# record belongs to a closed session. There are ways to deal with this,
		# but really, this ought to just be boring dict data in any case. So we
		# will gradually switch to using _userdata dict everywhere and then just
		# fetch the user from db when we need it
		usr = User.find_one(User.id==cls.id, precommit=False)
		cls._set_user_properties(cls)
		return usr

class _LoggedInUserData(object):
	def __init__(self, data):
		self.__dict__ = data.copy()
	def __getitem__(self, key):
		return self.__dict__[key]
	def __setitem__(self, key, value):
		self.__dict__[key] = value


def create_default_user(name='', commit=False):
	"""
	Create current user (qshot.LoggedInUser) so that tests running with an
	empty SqLite db won't fail.
	"""
	global USERNAME
	os.environ['DONT_SET_USER'] = '1'
	if not name:
		name = os.getenv('USER', os.getenv('USERNAME', '')).lower()
	else:
		if os.name=='nt': # windows/posix hack - probably redundant
			os.environ['USER'] = name
		else:
			os.environ['USERNAME'] = name

	import qshot
	import qshot.startup as startup
	import qshot.sql.model as m

	USERNAME = name
	qshot.USERNAME = name

	user = m.User.find(m.User.login==name, precommit=False)
	if not user:
		user = m.User(code=name, name=name, shortname=name,
			          email= name+'@qvisten.no', login=name)
		user.add_to_session()
		user.commit()
	else:
		user = user[0]
	startup.LoggedInUser.set_user(user)
	del os.environ['DONT_SET_USER']
	return user

# -----------------------------------------------------------------------------

def get_environment(sys_path=True, minimal=False):
	# C:\Python27\Lib\site-packages\pandas\util\_print_versions.py
	import sys
	import qshot
	from qshot.sql.session import SESSION
	import sqlalchemy
	import datetime as dt

	syspath= sorted([p for p in sys.path if 'python2' not in p.lower()
	                 and p.lower() not in ('c:/','c:\\')])
	syspath = '\n'.join(syspath)

	syspath2= sorted([p for p in sys.path if 'python2' in p.lower()])
	syspath2 = '\n'.join(syspath2)

	version1 = qshot.__version__
	version2 = qshot.__version__
	if version2 and version2!=version1:
		version2 += '\n'

	uptime = (dt.datetime.now() - _qshot_bootstrap._STARTED).seconds
	if uptime > 3600 * 4:
		uptime_pretty = '{:.1f} hours'.format(uptime // 60.0 // 60.0)
		uptime_str = '{} ({:.1f} minutes)'.format(uptime_pretty, uptime // 60.0)
	else:
		uptime_str = ('{0:.1f} minutes'.format(uptime // 60.0))
	data = dict(#qshot_version_string = version1,
	            qshot_version         = qshot.__version__,
	            qshot_deploy          = 'N/A',
	            started               = _qshot_bootstrap._STARTED,
	            uptime_seconds        = uptime,
	            #uptime                = uptime_str,
	            uptime_pretty         = uptime_str,
	            sqlalchemy_version    = sqlalchemy.__version__,
	            python_version        = sys.version,
	            qshot_path            = os.path.dirname(str(qshot).split("'")[3]),
	            mysqldb_path          = '',
	            sqlalchemy_path       = os.path.dirname(str(sqlalchemy).split("'")[3]),
	            syspath               = '    ' + '\n    '.join(sys.path),
	            syspath2              = syspath2,
	            mysql_host            = qshot.database_config().url(),
	            hostname              = _qshot_bootstrap.HOSTNAME,
	            username              = _qshot_bootstrap.USERNAME,
	            user                  = '',
	            qt_binding            = '',
	            qt_binding_path       = '',
	            )
	if 'qshot_deploy' in __file__:
		import qshot_deploy
		data['qshot_deploy'] = qshot_deploy.__version__
	try:
		from qshot.core.credentials import import_credentials
		database_settings = import_credentials()
		database_settings_str = str(database_settings).split("'")[3]
		data['database_settings'] =  database_settings_str
	except Exception as err:
		data['database_settings'] = repr(err)



	if os.getenv('QSHOT_SQLITE') not in ('1', 'True'):
		import MySQLdb
		data['mysqldb_path'] = os.path.dirname(str(MySQLdb).split("'")[3])
	try:
		import qshot.qt
		data.update({
		    'qt_binding': qshot.qt.__version__,
		    'qt_binding_path': qshot.qt.__versiondata__['binding_path']})
		usr = LoggedInUser.user
		data['user'] = u'%s (%s/%s)' % (usr.login, usr.shortname, usr.id)
	except:
		pass

	message = '\n'.join((
	    u'Qshot {qshot_version})',
	    u'{qshot_path}',
	    u'Qshot Deploy: {qshot_deploy}',
	    u'',
	    u'Host Name: {hostname}',
	    u'User Name: {username}',
	    u'Logged in User: {user}',
	    u'Started: {started}',
	    u'Uptime: {uptime_pretty} ({uptime_seconds} seconds)',
	    u'',
	    u'Database: {mysql_host}',
	    u'Database Settings: {database_settings}',
	    u'',
	    u'Python {python_version}',
	    u'Qt Binding: {qt_binding}',
	    u'SqlAlchemy {sqlalchemy_version}',
	    u'',
	    u'PATHS:',
	    u'  Qshot: {qshot_path}',
	    u'  Qt: {qt_binding_path})',
	    u'  MySQLdb: {mysqldb_path}',
	    u'  SqlAlchemy: {sqlalchemy_path}',
	    )).format(**data)

	def tr(k,v):
		return '\n'.join(['    <tr>',
		                  '        <td><b>%s</b></td>',
		                  '        <td>%s</td>',
		                  '    </tr>']) % (k,v)

	html = ['<b>qshot %s</b><br>' % data['qshot_version'],
	        '%s<br>' % data['qshot_path'],
	        '<table>',
	        tr('Host Name:', data['hostname']),
	        tr('User Name:', data['username']),
	        tr('Started:', data['started']),
	        tr('', ''),
	        tr('Uptime:', '%s (%s seconds)' % (data['uptime_pretty'], data['uptime_seconds'])),
	        tr('', ''),
	        tr('Database Server:', data['mysql_host']),
	        tr('', ''),
	        tr('SqlAlchemy', data['sqlalchemy_version']),
	        tr('Qt Binding:', data['qt_binding']),
	        tr('Python:', sys.executable),
	        tr(':', data['python_version']),
	        tr(' ', ' '),
	        tr('Main Paths:', data['qshot_path']),
	        tr(' ', ' '),
	        tr('', data['qt_binding_path']),
	        tr('', data['mysqldb_path']),
	        tr('', data['sqlalchemy_path'])]

	if sys_path:
		message += '\n\nSYS.PATH:\n{syspath}'.format(**data)
		html.append(tr('sys.path:', sys.path[0]))
		for p in sys.path[1:]:
			html.append(tr('', p))
	else:
		[data.pop(k,'') for k in ('syspath2','syspath','mysqldb_path','pyqt_path',
		                          'pysideqt_version', 'sqlalchemy_path',)]
	html.append('</table>')
	data['text'] = message
	data['html'] = '\n'.join(html)

	#env = {k: env.get(k) for k in env if k not in ('html', 'text', 'syspath')}
	if minimal:
		keys = ['hostname', 'mysql_host', 'python_version', 'qshot_path',
		        'qshot_version',  'sqlalchemy_version', 'username', 'uptime_seconds']
		for k in list(data.keys()):
			if k not in keys:
				data.pop(k)
	return data

def check_drive_mapping(mainWindow, splashscreen=None): # qvisten specific
	import qshot
	if os.name != 'nt' or qshot._LOCATION == 'jo_at_home':
		return
	missing = []
	check_drives = ('S:/','N:/','P:/')

	for drive in check_drives:
		if not os.path.exists(drive):
			missing.append(drive)

	if 1 or missing:
		if splashscreen:
			splashscreen.hide()
		what_fails = []
		if 'P:/' in missing:
			what_fails.append('Rv playback of commercials')
		if 'S:/' in missing:
			what_fails.append('thumbnails in Qshot')
		if 'N:/' in missing:
			what_fails.append('Rv playback of feature films')

		message = (
		    'Could not connect to some drives ({missing}). This will make parts of '
		    'Qshot fail, including {what}.\n\n'
		    "Please go to 'This PC' in Windows Explorer and double click "
		    'all drives that have a red cross on them.\n\n'
		    'If you can\'t connect to the drives, try to restart your computer -  '
		    'then send a mail to support@hovedkvarteret.no if it still doesn\'t work.'
		    .format(
		        missing = ' '.join(missing),
		        what = ', '.join(what_fails))
		)
		from qshot.qt import QtGui
		QtGui.QMessageBox.critical(mainWindow, 'Error', message, QtGui.QMessageBox.Ok)
		return False
	return True


def setup_ipython():
	from IPython.core.display import display, HTML
	def table(obj, **kwargs):
		display(HTML(obj._html(**kwargs)))

	def task_summary(tasks):
		bid_hours = sum([t.bid_days for t in tasks if t.bid_days])
		worked_hours = sum([t.worked for t in tasks if t.worked])
		LOG.notice('%i tasks       ' % len(tasks))
		LOG.notice('Bid Days:    %s' % round(bid_hours // 7.5, 2))
		LOG.notice('Worked Days: %s' % round(worked_hours // 7.5, 2))
	from qshot import wing
	return wing, table, task_summary, display, HTML

def create_empty_project(code, name='', commit=True, **kwargs):
	import string
	import qshot
	import qshot.sql.model as m
	from qshot.lib.helpers import str_safe

	name = name or code
	code = str_safe(code.replace(' ', '_'),  allow='.', replace='')
	#code = code.replace(' ', '_').lower()
	#legal = list(string.ascii_letters + string.digits + '_')
	#code = ''.join(x for x in list(code) if x in list(legal))

	if m.Project.find(m.Project.code==code):
		raise qshot.exc.UniqueNameError('A project named %s already exists' % code)
	else:
		project = m.Project(code=code, name=name,
		                    status=kwargs.pop('status', 'Active'))
		for k, v in kwargs.items():
			project[k] = v
	project.add_to_session(commit)
	return project


def create_demo_project(name='demo_project'):
	if os.getenv('QSHOT_SQLITE'):
		# When creating an SqLite session, the model must be imported BEFORE the
		# session, or tables won't be created correctly
		# 2023-04: Not sure if this is still true, at least it isnt in qshot 4
		import qshot.sql.model_sqlite as m
	else:
		import qshot.sql.model as m

	import qshot
	from random import randint
	#if not m.Project.find(m.Project.code=='bi2g_project'):
	#	project = m.Project('big_project', name='Big Project', status='Active')
	#	[m.Asset('asset-'+str(i), type='Char', project=project)
	#	 for i in range(1000)]
	#	[m.Asset(x, type='Set', project=project)
	#	 for x in ('house', 'garden', 'street', 'factory', 'city')]
	#	seq = m.Sequence('q001.0', project=project)
    #
	#	shots = [m.Shot('q001.0_s%03s.0' % i, sequence=seq, project=project)
	#	         for i in range(1200)]
	#	for s in shots:
	#		num = randint(1,200)
	#		for step in ('previz', 'block', 'anim', 'render', 'comp'):
	#			v = m.Version('%s_%s' % (s.code, step), shot=s,
	#			              project=project, source_in=1, source_out=num, length=num)
    #
	#	project.add_to_session(commit=True)

	code = name.replace(' ', '_').lower()
	existing_project = m.Project.find(m.Project.code==code)
	if existing_project:
		return existing_project[0]

	existing = m.Project.find(m.Project.code==code)
	if existing:
		return existing[0]
	else:
		sys.path.append(os.path.join(qshot.PACKAGE_ROOT, 'tests'))
		import _setup_testdata
		projectdata = {
		    'code': name.replace(' ', '_').lower(),
		    'name': ' '.join([x.capitalize() for x in name.split(' ')]),
		    'path_root': 'c:/qvisten_pipeline/qshot_testprojects/'+code,
		    'technique': '3d'
		}
		data = _setup_testdata.project_seq_shots(commit=False,
			                                     project_args=projectdata)
		_setup_testdata.shots_with_tasks(data, commit=False)
		_setup_testdata.assets_with_tasks(data, commit=False)
		_setup_testdata.takes_with_versions(data, commit=True)
		_setup_testdata.assign_assets_to_shots(data)
		_setup_testdata.assign_assets_to_shots(data)
		return data['project']


def save_hostinfo(parent=None, gui=False):
	from qshot.qt.QtCore import QProcess


	args = [_qshot_bootstrap.PACKAGE_ROOT + '/scripts/save_hostinfo.py']
	if gui:
		args.append('-qshot_gui')

	print(_qshot_bootstrap.PYTHON + ' ' + ' '.join(args))
	process = QProcess(parent)
	process.start(_qshot_bootstrap.PYTHON, args)

def _set_last_used_qshot(force=False):
	from qshot.sql.helpers import execute_query
	puter = execute_query("SELECT * FROM Computer WHERE code='%s'" % _qshot_bootstrap.HOSTNAME)

	def set_value(column, value):
		statement = (
			"UPDATE Computer set %s='%s' WHERE id=%i"
			) % (column, value, puter[0]['id'])
		print('qshot.startup._set_last_used_qshot(): ' + statement)
		execute_query(statement)

	set_value(
		'qshot_last_launchtime_maya',
		dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
		)
	set_value('qshot_last_launch_maya', _qshot_bootstrap.__version__)


if __name__=='__main__':
	get_environment()
	usr = LoggedInUser
	print('usr.name          ', LoggedInUser.shortname)
	print('usr.id            ', LoggedInUser.id)
