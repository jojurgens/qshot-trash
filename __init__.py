import os
__packagename__ = 'qShot'
__version__ = '2.0.5'
#    main        # beta    # mini release
##v = {'main': 2,
##     'main.dot': 0,
##     'beta': 2,
##     'beta.dot': 0,
##     'version': 1
##}
##
##v = ('2','0',    '2','0',  '1')
##v = '%i%i%02d%02d%02d' % map(int,v)
#_versionx = '
__version_code__ = '2005'
__version_letter__ = '2.0.5'
__version_string__ = '%s' % __version__


# id is used when saving qt settings
__id__ = ('qshot', __version__)

__window_title__ = 'qShot %s' % __version_string__.replace('_', ' ')
__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'

if 'c:' in __file__.lower():
	__qscripts_version__ = 'local'
elif 'jj' in __file__:
	__qscripts_version__ = 'alpha'
elif 'beta' in __file__:
	__qscripts_version__ = 'beta'
elif 'current' in __file__:
	__qscripts_version__ = 'release'
else:
	try:
		__qscripts_version__ = __file__.replace('\\','/').lower().split('/qscripts_')[1].split('/')[0]
	except:
		__qscripts_version__ = '' # buggy inside Maya?

_opd = os.path.dirname
rootdir = _opd(__file__).replace('\\','/')
rootdir_qshot_releases = _opd(_opd(rootdir))
rootdir_qscripts = _opd(_opd(rootdir_qshot_releases))


# ------------------------------------------------------------------------------

from qshot.lib.qpath import Path, PathStr
import qshot.lib.helpers as helpers
from qshot.lib.dicts import sdict, odict

def playlist():
	import qshot.programs.maya.playlist
	qshot.programs.maya.playlist.qPlayList()

def playblast():
	import qshot.programs.maya.playblast_gui
	qshot.programs.maya.playblast_gui.PlayblastGui()

def qshot():
	import sys
	if 'maya' in sys.executable:
		sys.path.append(r's:\pipeline\qscripts\qscripts_jj2\qscripts')
		sys.path.insert(0, r'C:\Python27\Lib\site-packages')
	import qshot.gui.main
	gui.main.main()
gui = qshot

def moviedrop(startfile=True):
	import qshot.apps.export_movie.gui as gui
	if startfile:
		os.startfile(gui.__file__)
	else:
		gui.main()

MODULES = {}

def _get_page_module(page_type, projectname, what):
	import imp
	page_type = page_type.lower()
	if page_type=='mytasks':
		page_type = 'task'
##	project_override_dir = (qshot.rootdir + '/projects/%s/gui/pages/%s'\
##	                        % (page_type, projectname))
##	default_module_name = None

##	if Path(project_override_dir, what + '.py').exists():
##		modules = imp.find_module(what, [project_override_dir])
##		override_module = imp.load_module(what, *modules)
##		return override_module

	module = None
	parentdir = rootdir + '/entities/{page_type}/page'.format(**locals()).lower()
	module_path = '%s/%s_%s.py' % (parentdir, page_type, what)
	module_name = parentdir.split('qshot')[-1]#.replace('/','-').replace('\\','-')
	module_name = 'qshot%s/%s_%s' % (module_name, page_type, what)

	if module_name in MODULES:
		module = MODULES[module_name]
	elif os.path.exists(module_path):
		module = imp.load_module(module_name,
		                         *imp.find_module(page_type+'_'+what, [parentdir]))
		MODULES[module_name] = module
	return module



import os

class LoggedInUser(object):
	_USERNAME = os.getenv('USERNAME', os.getenv('USER'))
	if _USERNAME=='joju':
		_USERNAME = 'jo'
	_USER = None

	def _get_username(cls):
		return cls._USERNAME
	_get_username=classmethod(_get_username)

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

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	name = _ClassProperty(_get_username, None)
	user = _ClassProperty(_get_user, None)

	@classmethod
	def set_user(cls, user):
		if user is None:
			cls._USERNAME = None
			cls._USER = None
		elif isinstance(user, basestring):
			cls._USERNAME = user
			cls._USER = None
		elif isinstance(user, dict)and user.get('shortname'):
				cls._USERNAME = user['shortname']
				cls._USER = None
		else:
			from qshot.sql.model import User
			if isinstance(user, User):
				cls._USERNAME = user.shortname
				cls._USER = User
			else:
				raise TypeError('user must be string, dict or dadatabase record')

if __name__=='__main__':
	import qshot
	print qshot.LoggedInUser.name
	print qshot.LoggedInUser.user
	qshot.LoggedInUser.set_user('hege')
	print qshot.LoggedInUser.name
	print qshot.LoggedInUser.user

