from __future__ import print_function
import __main__
import os, sys
import datetime as dt

opd = os.path.dirname
sys.path.insert(0, opd(opd(__file__))) # sys.path hack allowed
import _qshot_bootstrap
sys.path.pop(0) # sys.path hack allowed

__all__ = ['LoggedInUser',
           'get_environment',
          '_set_session_data']


def startup():
	if not _qshot_bootstrap.__started__:
		_qshot_bootstrap.set_sys_path()
		_qshot_bootstrap.__started__ = dt.datetime.now()

def _maya_startup(maya_mel):
	"""
	This is called from Maya's usersetup. We must pass the maya.mel module here,
	to avoid confusion with qshot.maya. Can probably be fixed in a smarter way."""
	# I think most of this is outdated - fixes to get PyQt to work in Maya2016 and older
	import _qshot_bootstrap
	for i, x in enumerate(sys.path):
		if x in (r'C:\Python27\Lib\site-packages',
		         r'C:\qvisten_pipeline\python\py27-x64',
		         r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2014',
		         r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2016',
		         _qshot_bootstrap.EXTERNAL_C):
			sys.path.pop(i)
	sys.path.insert(1, _qshot_bootstrap.EXTERNAL_C)

	if 'scripts/others' in maya_mel.eval('whatIs performFileDropAction'):
		import qshot.programs.maya.maya_overrides as ovr
		ovr.performFileDropAction()
		print('performFileDropAction:',maya_mel.eval('whatIs performFileDropAction'),'# 39831')


# ------------------------------------------------------------------------------

class LoggedInUser(object):
	FAEN_I_HELVETE = True
	if _qshot_bootstrap.HOSTNAME=='adnoctum':
		_USERNAME = 'eva'
	elif _qshot_bootstrap.HOSTNAME=='joju':
		_USERNAME = 'jo.jurgens'
	else:
		_USERNAME = _qshot_bootstrap.USERNAME
 	_USER = None

	USER_SIGNATURES = {
        'even':   'eho',
        'alvaro': 'alv',
        'kevin':  'ks',
        'steven': 'sel',
        'heidi':  'hei',
        'marius.j': 'mj',
        'martin':  'mask'
    } # dbconfig

	def _get_username(cls):
		return cls._get_user().shortname
	_get_username=classmethod(_get_username)

	def _get_user_id(cls):
		return cls._get_user().id
	_get_user_id=classmethod(_get_user_id)

	def _get_user_shortname(cls):
		return cls._get_user().shortname
	_get_user_shortname=classmethod(_get_user_shortname)

	def _get_user(cls):
		from qshot.sql.model import User

		if not cls._USER:
			if os.getenv('QSHOT_SQLITE'):
				import qshot.startup
				cls._USER = qshot.startup.create_default_user('Demo User', 'demo_user')
			elif cls._USERNAME in ('qshot', 'qube', 'deadline', 'admin'):
				if cls._USER is None or cls._USER.code not in ('qshot', 'qube', 'deadline', 'admin'):
					cls._USER = User.find_one(User.code=='qshot', precommit=False)
			else:

				# Do not precommit this query - User may be fetched by an SqlAlchemy
				# event in the middle of another commit!
				users = User.find(User.login==cls._USERNAME, precommit=False)
				if len(users)==1:
					cls._USER = users[0]
				else:
					cls._USER = User.find_one(User.login=='Unknown User', precommit=False)
		return cls._USER
	_get_user=classmethod(_get_user)

	def _get_signature(cls):
		shortname = cls.user.shortname.lower()
		return cls.USER_SIGNATURES.get(shortname, shortname)
	_get_signature=classmethod(_get_signature)

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	name = _ClassProperty(_get_username, None)
	user = _ClassProperty(_get_user, None)
	id   = _ClassProperty(_get_user_id, None)
	shortname = _ClassProperty(_get_user_shortname, None)
	signature = _ClassProperty(_get_signature, None)

	@classmethod
	def set_user(cls, user):
		if cls.FAEN_I_HELVETE:
			cls._USER = None
			if isinstance(user, basestring):
				cls._USERNAME = user
			else:
				cls._USERNAME = user['login']
			return cls._get_user()
		else:
			if user is None:
				cls._USERNAME = None
				cls._USER = None
			elif isinstance(user, basestring):
				cls._USERNAME = user
				cls._USER = None
			elif isinstance(user, dict) and user.get('shortname'):
				cls._USERNAME = user['shortname']
				cls._USER = None
			else:
				from qshot.sql.model import User
				if isinstance(user, User):
					cls._USERNAME = user.shortname
					cls._USER = User
				else:
					raise TypeError('user must be string, dict or database record')

	@classmethod
	def clear(cls):
		# Used by replace_sessions, since user instance on this will belong to
		# an expired session. Though seriously, why would we need cls._USER to
		# be an SqlAlchemy instance?
		cls._USER = None


def create_default_user(name='unittest-user', code=''):
	"""
	Create current user (qshot.LoggedInUser) so that tests running with an
	empty SqLite db won't fail.
	"""

	import qshot
	import qshot.sql.model as m
	import qshot.sql.events

	qshot.USERNAME = name
	users = m.User.find(m.User.login==name, precommit=False)
	if users:
		return users[0]

	qshot.sql.events.NO_EVENTS2 = True
	global USERNAME
	os.environ['DONT_SET_USER'] = '1'
	if os.name=='nt':
		os.environ['USER'] = name
	else:
		os.environ['USERNAME'] = name

	#USERNAME = name
	qshot.USERNAME = name
	code = code or name
	user = m.User(code=code,
                  shortname=code,
                  name = name,
                  email= name+'@qvisten.no',
                  login=name)
	user.add_to_session(commit=True)

	LoggedInUser._USER = user
	del os.environ['DONT_SET_USER']
	qshot.sql.events.NO_EVENTS2 = False
	return user

# -----------------------------------------------------------------------------

def get_environment(sys_path=True, minimal=False):
	# C:\Python27\Lib\site-packages\pandas\util\_print_versions.py
	import sys
	import qshot
	from qshot.sql.session import SESSION, EVENTLOG_SESSION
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
		uptime_pretty = '{:.1f} hours'.format(uptime / 60.0 / 60.0)
		uptime_str = '{} ({:.1f} minutes)'.format(uptime_pretty, uptime / 60.0)
	else:
		uptime_str = ('{0:.1f} minutes'.format(uptime / 60.0))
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
	            syspath               = syspath,
	            syspath2              = syspath2,
	            mysql_host            = qshot.database_config.hostname,
	            hostname              = _qshot_bootstrap.HOSTNAME,
	            username              = _qshot_bootstrap.USERNAME,
	            user                  = '',
	            qt_binding            = '',
	            qt_binding_path       = '',
	            )
	if 'qshot_deploy' in __file__:
		import qshot_deploy
		data['qshot_deploy'] = qshot_deploy.__version__

	if os.getenv('QSHOT_SQLITE') not in ('1', 'True'):
		import MySQLdb
		data['mysqldb_path'] = os.path.dirname(str(MySQLdb).split("'")[3])
	try:
		import qshot.qt
		data.update({
	            'qt_binding': qshot.qt.__version__,
	            'qt_binding_path': qshot.qt.__versiondata__['binding_path']})
		usr = LoggedInUser.user
		data['user'] = u'%s (%s/%s)' % (usr.name_os, usr.shortname, usr.id)
	except:
		pass

	message = (u'Qshot {qshot_version})\n'
	           u'{qshot_path}\n'
	           u'Qshot Deploy: {qshot_deploy}\n'
	           u'\n'
	           u'Host Name: {hostname}\n'
	           u'User Name: {username}\n'
	           u'Logged in User: {user}\n'
	           u'Started: {started}\n'
	           u'Uptime: {uptime_pretty} ({uptime_seconds} seconds)\n'
	           u'\n'
	           u'DB Server: {mysql_host}'
	           u'\n'
	           u'SqlAlchemy {sqlalchemy_version}\n'
	           u'\nQt Binding: {qt_binding}\n'
	           u'Python {python_version}\n'
	           u'\nPATHS:\n'
	           u'{qshot_path}\n'
	           u'{qt_binding_path})\n'
	           u'{mysqldb_path}\n'
	           u'{sqlalchemy_path}\n\n'
	           ).format(**data)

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
		message += 'SYS.PATH:\n{syspath}'.format(**data)
		html.append(tr('sys.path:', sys.path[0]))
		for p in sys.path[1:]:
			html.append(tr('', p))
	else:
		[data.pop(k,'') for k in ('syspath2','syspath','mysqldb_path','pyqt_path',
		                          'pysideqt_version', 'sqlalchemy_path',)]
	html.append('</table>')
	data['text'] = message
	data['html'] = '\n'.join(html)

	if minimal:
		keys = ['hostname', 'mysql_host', 'python_version', 'qshot_path',
		        'qshot_version',  'sqlalchemy_version', 'username', 'uptime_seconds']
		for k in data.keys():
			if k not in keys:
				data.pop(k)
	return data

def check_drive_mapping(mainWindow): # qvisten specific
	if os.name != 'nt':
		return
	missing = []
	import qshot
	check_drives = ('S:/','N:/','P:/')

	if qshot.HOSTNAME=='joju':
		return # jo@home

	for drive in check_drives:
		if not os.path.exists(drive):
			missing.append(drive)

	if missing:
		what_fails = []
		if 'P:/' in missing:
			what_fails.append('Rv playback of commercials')
		if 'S:/' in missing:
			what_fails.append('thumbnails in Qshot')
		if 'N:/' in missing:
			what_fails.append('Rv playback of feature films')

		message = (('Could not connect to some drives (%s). This will make parts of '
		           'Qshot fail, including %s.\n\n'
		           'Please go to My Computer in Windows Explorer and double click '
		           'all drives that have a red cross on them.\n\n'
		           'If you can\'t connect to the drives, try to restart your computer -  '
		           'then send a mail to support@hovedkvarteret.no if it still doesn\'t work.')\
		           % (' '.join(missing), ', '.join(what_fails)))
		from qshot.qt import QtGui
		QtGui.QMessageBox.critical(mainWindow, 'Error', message, QtGui.QMessageBox.Ok)


def setup_ipython():
	from IPython.core.display import display, HTML
	def table(obj, **kwargs):
		display(HTML(obj._html(**kwargs)))

	def task_summary(tasks):
		bid_hours = sum([t.bid_days for t in tasks if t.bid_days])
		worked_hours = sum([t.worked for t in tasks if t.worked])
		LOG.notice('%i tasks       ' % len(tasks))
		LOG.notice('Bid Days:    %s' % round(bid_hours / 7.5, 2))
		LOG.notice('Worked Days: %s' % round(worked_hours / 7.5, 2))
	from qshot.lib.debug import wing
	return wing, table, task_summary, display, HTML


def create_demo_project():
	import qshot
	import qshot.sql.model as m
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
	prj = m.Project.find(m.Project.code=='demo_project')
	if prj:
		return prj[0]
	else:
		sys.path.append(qshot.PACKAGE_ROOT + '\\tests')
		import _setup_testdata

		data = _setup_testdata.project_seq_shots(commit=False,
			                                     project_args={'code': 'demo_project',
			                                                   'name': 'Demo Project',
			                                                   'technique': '3d'})
		_setup_testdata.shots_with_tasks(data, commit=False)
		_setup_testdata.assets_with_tasks(data, commit=False)
		_setup_testdata.takes_with_versions(data, commit=True)
		_setup_testdata.assign_assets_to_shots(data)
		_setup_testdata.assign_assets_to_shots(data)


if __name__=='__main__':
	get_environment()
	#startup()
	usr = LoggedInUser
	usr.id
	print('usr.name          ', usr.name)
	print('usr.id            ', usr.id)
	print('usr.signature     ', usr.signature)
	print('usr.user.shortname', usr.user.shortname)