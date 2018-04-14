from __future__ import print_function
import __main__
import os, sys
import datetime as dt
import socket as _socket
__all__ = ['USERNAME',
           'HOSTNAME',
           'EXECUTABLE',
           'LoggedInUser',
           'get_environment',
           'ROOT',
           'ROOT_PACKAGE',
           'ROOT_EXTERNAL',
           'get_environment',
          '_set_session_data',
          ]


USERNAME = os.getenv('USER', os.getenv('USERNAME')).lower()

DEV   = USERNAME in ('jo','joju') # Just enable various debug functionality, not features
BETA  = 'qshot-dev' in __file__   # Enable unstable features
ALPHA = 'qshot-dev' in __file__   # Enable bleeding edge features

STANDALONE = True
EXECUTABLE = 'python26-32'

if '2.7' in sys.version:
	if '64-bit' in sys.version or '64 bit' in sys.version:
		EXECUTABLE = 'python27-64'
	else:
		EXECUTABLE = 'python27-32'

for k in ('maya','hiero','nuke','rv'):
	if k in sys.executable.lower():
		EXECUTABLE = k
		STANDALONE = False

ROOT = os.path.dirname(__file__)
ROOT_PACKAGE = os.path.dirname(ROOT)
ROOT_EXTERNAL = ROOT_PACKAGE + os.sep + 'external'
_QVISTEN_PYTHON = r'C:\qvisten_pipeline\python'

HOSTNAME = _socket.gethostname().lower()
# Qvisten specific - Oslo, Grini or Animando?
# wifi:
# 10.3.1
# 10.4.1
if _socket.gethostbyname(HOSTNAME).split('.')[1] == '2':
	LOCATION = 'grini'
elif HOSTNAME=='desktop-jbst71s' \
     or _socket.gethostbyname(HOSTNAME).split('.')[1] == '10':
	LOCATION = 'animando'
elif HOSTNAME=='knut':
	LOCATION = 'home'
	# jo@home
else:
	LOCATION = 'oslo'

##if USERNAME in ('frode',):#'jo','joju'):
##	# Frode was fired for stealing cookies, and got a new job at animando
##	LOCATION = 'animando'


def startup(): # print '\n'.join(sorted(sys.path))
	"""
	* Cleanup sys.path - sometimes there are too many qshot entries
	* Convert forward slash to backward slash in sys.path (should of course
	  only do this to qshot related paths)
	"""
	if getattr(__main__, '__QSHOT_STARTED__', False):
		return
	if os.name=='nt':
		FAEN = []
		for i, x in enumerate(sys.path):
			if not x:
				continue
			#if '/' in x:
			FAEN.append(x.replace('/','\\'))
		sys.path = FAEN

# Remove any occurence of qshot from sys.path, in order to reset it
# DEPRECATED 2017-12-20
##	syspath = sys.path[:]
##	for i, p in enumerate(sys.path):
##		if 'qshot' in p and ROOT not in p:
##			sys.path.pop(i)
##		for x in (ROOT_PACKAGE, ROOT_EXTERNAL, (ROOT_EXTERNAL + os.sep + 'sqlalchemy')):
##			if p !=x :
##				syspath.append(p)

	sys.path.insert(1, ROOT_PACKAGE)
	sys.path.insert(2, ROOT_EXTERNAL)
	sys.path.insert(3, _QVISTEN_PYTHON)

	if EXECUTABLE == 'python27-64'\
	   and r'C:\qvisten_pipeline\python\py27-x64' not in sys.path:
		# fuck it for now - this has already been done someplace else, but dont remember
		sys.path.insert(4, r'C:\qvisten_pipeline\python\py27-x64')
		#sys.path.insert(5, r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2014')
		sys.path.insert(6, (ROOT_EXTERNAL + os.sep + 'sqlalchemy'))
	else:
		sys.path.insert(3, (ROOT_EXTERNAL + os.sep + 'sqlalchemy'))

	# qgrid 2 compatibility sys.pat hack hahaa
##	sys.path.insert(4, ROOT_PACKAGE + r'\qshot')

##	print '-'*80
##	print '\n'.join(sys.path)
##	print '-'*80
	# We MUST import _qshot_bootstrap here, or PySide2 won't work
	import _qshot_bootstrap

	if EXECUTABLE in ('nuke','hiero'):
		# Add C:\qvisten_pipeline\python\py27-x64, C:\qvisten_pipeline\python\py27-x64\PyQt-maya2014,
		# and remove any qscripts entries, except for qscripts/apps/nuke3
		for i, x in enumerate(sys.path):
			if 's:\\pipeline' in x.lower() and 'nuke' not in x.lower():
				print('sys.path.pop(%i) - %s' % (i,x))
				sys.path.pop(i)
		sys.path.insert(4, r'C:\qvisten_pipeline\python\py27-x64')
		sys.path.insert(5, r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2014')

	sys.path = [x for x in sys.path if x]
	__main__.__QSHOT_STARTED__ = dt.datetime.now()


def _maya_startup(maya_mel):
	"""
	This is called from Maya's usersetup. We must pass the maya.mel module here,
	to avoid confusion with qshot.maya. Can probably be fixed in a smarter way."""
	for i, x in enumerate(sys.path):
		if x in (r'C:\Python27\Lib\site-packages',
		         r'C:\qvisten_pipeline\python\py27-x64',
		         r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2014'):
			sys.path.pop(i)
	sys.path.insert(0, r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2016')
	sys.path.insert(0, r'C:\qvisten_pipeline\python\py27-x64')

	if 'scripts/others' in maya_mel.eval('whatIs performFileDropAction'):
		import qshot.programs.maya.maya_overrides as ovr
		ovr.performFileDropAction()
		print('performFileDropAction:',maya_mel.eval('whatIs performFileDropAction'),'# 39831')
		#print qshotDrop


def setup_ipython():
	from IPython.core.display import display, HTML
	import qshot
	qshot.debug.WARNINGS['api'] = False
	qshot.debug.PRINTING['disabled'] = True
	import qshot.api as api
	from qshot.lib.debug import wing

	def table(obj, **kwargs):
		display(HTML(obj._html(**kwargs)))

	def task_summary(tasks):
		bid_hours = sum([t.bid_days for t in tasks if t.bid_days])
		worked_hours = sum([t.worked for t in tasks if t.worked])
		print('%i tasks       ' % len(tasks))
		print('Bid Days:    %s' % round(bid_hours / 7.5, 2))
		print('Worked Days: %s' % round(worked_hours / 7.5, 2))
	#import qshot.lib.refresh
	#qshot.lib.refresh.refresh()
	return wing, table, task_summary, display, HTML


# ------------------------------------------------------------------------------

class LoggedInUser(object):
	# Buggy hack changes from 2.6.10
	# This is insanely stupid, we've split the username so that
	# firstname.lastname is shown as firstname only, but that goes straight
	# down the drain the moment we have more than one user with the same
	# firstname. Cannot fix that right here, as it will mess up wherever
	# `username` is set in db, so only fix for those people we know about where
	# this is an issue
	"""
users = User.find(User.shortname.like('%.%'), User.login!=None, User.login!='')

for usr in users:
	print usr.shortname, usr.login

Christian m. Christian.Enger
David.b David.Beer
Henrik.Dyrkorn Henrik.Dyrkorn
Jonas.r jonas.ny
Kristian.w Kristian.Wangen
Kristian.k Kristian.Karijord
Marius.j Marius.Jacobsen
M@rius.s marius
Morten.l morten.lund.hansen
Morten.S morten.s
Ola.Haldor Ola.Haldor
Stig.s Stig.Saxegaard
Svein.Otto Svein.Otto.Vesteng

##		if cls._USERNAME in ('kristian','david','espen'):
##			#return cls.user.shortname
##		else:
##			return cls._USERNAME
		# Damnit, completely broke Qshot here for a few people
		loginname = USERNAME
		if USERNAME == 'kristian':#,'david','espen'):
			return "Kristian.k"
		if cls._USERNAME == 'david':#,'david','espen'):
			return "David.b"

			from qshot.sql.model import User
			_os_user = _os.getenv('USERNAME', _os.getenv('USER'))
			users = User.find(User.login==_os_user)
			if not users:
			users = User.find(User.shortname==cls._USERNAME)
			if not users:
				# @340948
				# Eh.... something happened that made Qshot fail on startup if
				# NO user can be found. Just fixing this for now with an
				# <Unknown User> record
				users = User.find(User.shortname=='Unknown User')
				cls._USER = sdict(users[0].extract())
"""
	_USER = None
	if HOSTNAME == 'production6':
		_USERNAME = 'olve'
	else:
		_USERNAME = USERNAME

	# qvisten hack
	if _USERNAME=='joju':
		_USERNAME = 'jo'
	elif _USERNAME.lower()=='qvisteninstall':
		_USERNAME = 'kristin'
	elif _USERNAME=='williamashurst':
		_USERNAME = 'will'
	elif _USERNAME=='alisonhell':
		_USERNAME = 'eva'

	if '.' in _USERNAME:
		_USERNAME = _USERNAME.split('.')[0]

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
		return cls._USERNAME
	_get_username=classmethod(_get_username)

	def _get_user_id(cls):
		return cls._get_user().id
	_get_user_id=classmethod(_get_user_id)

	def _get_user_shortname(cls):
		return cls._get_user().shortname
	_get_user_shortname=classmethod(_get_user_shortname)

	def _get_user(cls):
		if not cls._USER or cls._USER.shortname!=cls._USERNAME:
			from qshot.sql.model import User
			users = User.find(User.shortname==cls._USERNAME)
			if len(users)==1:
				cls._USER = users[0]
			else:
				cls._USER = None
				raise Exception("No user named '%s' exists" % cls._USERNAME)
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
				raise TypeError('user must be string, dict or dadatabase record')

# ------------------------------------------------------------------------------

_SESSION = {'error_log':''}

def _set_session_data():
	import datetime as dt
	_SESSION['started'] = dt.datetime.now()

	import uuid as _uuid
	UUID = str(_uuid.uuid1())
	_SESSION['id'] = None

	_SESSION['hostname'] = HOSTNAME

	# Qvisten specific - are we in Oslo or at the stop motion studio
	if _socket.gethostbyname(_SESSION['hostname']).split('.')[1] == '2'\
	   and _SESSION['hostname'].lower() not in ('sm01','sm05','sm06','sm04','smunit11',
	                                            'stasjon76','stasjon68'):
		_SESSION['location'] = 'grini'
	else:
		_SESSION['location'] = 'oslo'

		# wifi
		# 10.3.1
		# 10.4.1
_set_session_data()


def get_environment(sys_path=True):
	# C:\Python27\Lib\site-packages\pandas\util\_print_versions.py
	import sys
	import qshot
	import _qshot_bootstrap
	from qshot.sql.session import SESSION, EVENTLOG_SESSION
	import MySQLdb
	import sqlalchemy
	import datetime as dt

	syspath= sorted([p for p in sys.path if 'python2' not in p.lower()
	                 and p.lower() not in ('c:/','c:\\')])
	syspath = '\n'.join(syspath)

	syspath2= sorted([p for p in sys.path if 'python2' in p.lower()])
	syspath2 = '\n'.join(syspath2)

	version1 = qshot.__version__
	version2 = qshot.__detailed_version__
	if version2 and version2!=version1:
		version2 += '\n'

	#started = _SESSION['started']
	#tdelta = dt.datetime.now() - _SESSION['started']
	from qshot.lib.helpers import time_ago

	data = dict(#qshot_version_string = version1,
	            qshot_version         = qshot.__detailed_version__,
	            started               = _SESSION['started'],
	            uptime                = (dt.datetime.now() - _SESSION['started']).seconds,
	            uptime_pretty         = time_ago(_SESSION['started'], suffix=''),
	            sqlalchemy_version    = sqlalchemy.__version__,

	            python_version        = sys.version,
	            qshot_path            = os.path.dirname(str(qshot).split("'")[3]),
	            mysqldb_path          = os.path.dirname(str(MySQLdb).split("'")[3]),
	            sqlalchemy_path       = os.path.dirname(str(sqlalchemy).split("'")[3]),
	            #env = env,
	            syspath               = syspath,
	            syspath2              = syspath2,
	            mysql_host            = qshot.database_config.hostname,
	            hostname              = _SESSION['hostname'],
	            username              = qshot.USERNAME)
	try:
		import qshot.qt
		data.update({
	            'qt_binding': qshot.qt.__version__,
	            'qt_binding_path': qshot.qt.__versiondata__['binding_path']})
	except:
		data.update({
	            'qt_binding': None,
	            'qt_binding_path': None})

	message = ('qshot {qshot_version})\n'
	           '{qshot_path}\n'
	           '\n'
	           'Host Name: {hostname}\n'
	           'User Name: {username}\n'
	           'Started: {started}\n'
	           'Uptime: {uptime_pretty} ({uptime} seconds)\n'
	           '\n'
	           'DB Server: {mysql_host}'
	           '\n'
	           'SqlAlchemy {sqlalchemy_version}\n'
	           '\nQt Binding: {qt_binding}\n'
	           'Python {python_version}\n'
	           '\nPATHS:\n'
	           '{qshot_path}\n'
	           '{qt_binding_path})\n'
	           '{mysqldb_path}\n'
	           '{sqlalchemy_path}\n\n'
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
	        tr('Uptime:', '%s (%s seconds)' % (data['uptime_pretty'], data['uptime'])),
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
		message += '<br><b>SYS.PATH:</b><br>{syspath}'.format(**data)
		html.append(tr('sys.path:', sys.path[0]))
		for p in sys.path[1:]:
			html.append(tr('', p))
	else:
		[data.pop(k,'') for k in ('syspath2','syspath','mysqldb_path','pyqt_path',
		                          'pysideqt_version', 'sqlalchemy_path',)]
	html.append('</table>')
	data['text'] = message
	data['html'] = '\n'.join(html)
	return data


def _save_session_info():
	"""deprecated"""

def _update_session_info(column, value):
	"""deprecated"""


def check_drive_mapping(mainWindow): # qvisten specific
	missing = []
	import qshot
	check_drives = ('S:/','G:/','N:/','P:/')
	if qshot.LOCATION=='grini':
		check_drives = ('S:/','G:/','N:/')

	if qshot.HOSTNAME=='joju': #jo@home
		check_drives = ('S:/','N:/')

	for drive in check_drives:
		if not os.path.exists(drive):
			missing.append(drive)
	if missing:
		message = (('Could not connect to some drives (%s). This will make parts of '
		           'Qshot fail, including Rv playback.\n\n'
		           'Please go to My Computer in Windows Explorer and double click '
		           'all drives that have a red cross on them.\n\n'
		           'If you can\'t connect to the drives, try to restart your computer -  '
		           'then send a mail to it@qvisten.no if it still doesn\'t work.')\
		           % (' '.join(missing)))
		from qshot.qt import QtGui
		QtGui.QMessageBox.critical(mainWindow, 'Error', message, QtGui.QMessageBox.Ok)


if __name__=='__main__':
	#startup()
	usr = LoggedInUser
	usr.id
	print('usr.name          ', usr.name)
	print('usr.id            ', usr.id)
	print('usr.signature     ', usr.signature)
	print('usr.user.shortname', usr.user.shortname)