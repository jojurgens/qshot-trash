from __future__ import print_function, division
__all__ = ['LoggedInUser',
           'get_environment',
          '_set_session_data']

import os, sys
import datetime as dt
if sys.version_info.major==3:
	basestring = str

opd = os.path.dirname
sys.path.insert(0, opd(opd(__file__))) # sys.path hack allowed
import _qshot_bootstrap
sys.path.pop(0) # sys.path hack allowed
from qshot.core.login import LoggedInUser

def startup():
	if not _qshot_bootstrap.__started__:
		_qshot_bootstrap.set_sys_path()
		_qshot_bootstrap.__started__ = dt.datetime.now()

# ------------------------------------------------------------------------------



def create_default_user(name=''):
	"""
	Create current user (qshot.LoggedInUser) so that tests running with an
	empty SqLite db won't fail.
	"""
	global USERNAME
	os.environ['DONT_SET_USER'] = '1'
	if not name:
		name = os.getenv('USER', os.getenv('USERNAME', '')).lower()
	else:
		if os.name=='nt':
			os.environ['USER'] = name
		else:
			os.environ['USERNAME'] = name

	import qshot
	import qshot.startup as startup
	import qshot.sql.model as m

##	USERNAME = name
##	qshot.USERNAME = name

	user = m.User.find(m.User.login==name, precommit=False)
	if not user:
		user = m.User(code=name, name=name, shortname=name,
			          email= name+'@qvisten.no', login=name)
		user.add_to_session(commit=True)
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
	            syspath               = syspath,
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
	           u'Database: {mysql_host}'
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

	#env = {k: env.get(k) for k in env if k not in ('html', 'text', 'syspath')}
	if minimal:
		keys = ['hostname', 'mysql_host', 'python_version', 'qshot_path',
		        'qshot_version',  'sqlalchemy_version', 'username', 'uptime_seconds']
		for k in list(data.keys()):
			if k not in keys:
				data.pop(k)
	return data

def check_drive_mapping(mainWindow): # qvisten specific
	import qshot
	if os.name != 'nt' or qshot._LOCATION == 'jo_at_home':
		return
	missing = []
	check_drives = ('S:/','N:/','P:/')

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

	code = name.replace(' ', '_').lower()
	existing_project = m.Project.find(m.Project.code==code)
	if existing_project:
		return existing_project[0]

	if not m.Project.find(m.Project.code==code):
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
		return data


if __name__=='__main__':
	get_environment()
	usr = LoggedInUser
	print('usr.name          ', LoggedInUser.shortname)
	print('usr.id            ', LoggedInUser.id)
	print('usr.user.shortname', LoggedInUser.user.shortname)