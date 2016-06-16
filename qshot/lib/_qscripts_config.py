import os, sys, socket

# ------------------------------------------------------------------------------
# MySQL
mysql_db = 'qshot'
mysql_test_database = False

# only needed for backwards compatibility with very old versions of Qshot
mysql_hostname = 'qman.qvisten.no'
mysql_user = 'root'
mysql_password = ''
mysql_port = 3306

##if os.name=='nt' and os.getenv('USERDOMAIN', '') != 'QVISTEN': # joju at home
##	mysql_hostname = 'localhost'
##	mysql_user = 'root'
##	mysql_password = 'a'
##	mysql_port = 3306
##elif os.getenv('USER', os.getenv('USERNAME'))=='jo' \
##     and socket.gethostname().lower()=='stasjon70':
##	mysql_hostname = 'qman.qvisten.no'
##	mysql_user = 'root'
##	mysql_password = ''
##	mysql_port = 3307
##	mysql_test_database = True
##else:
##	mysql_hostname = 'stasjon70'
##	mysql_user = 'root'
##	mysql_password = 'a'
##	mysql_port = 3307
##	mysql_test_database = True

mysql_url = ('mysql://%(mysql_user)s:%(mysql_password)s'
             '@%(mysql_hostname)s:%(mysql_port)s/%(mysql_db)s') % locals()

# ------------------------------------------------------------------------------


#from qscripts_packages import package_versions

version = 1 # use int, not float! # DECREPATE THIS, not in use
scriptdir = 'S:/pipeline/'

try:
	_ROOT = os.path.dirname(os.path.dirname(__file__)).replace('\\','/') + '/'
except:
	_ROOT = 's:/pipeline/qscripts/qscripts_current/qscripts/'
_ROOT = _ROOT.replace('\\','/')

pipelinedir = _ROOT.split('qscripts/')[0]
scriptdir = pipelinedir + 'qscripts/'
scriptdir_release = scriptdir + 'qscripts_current/qscripts/'
scriptdir_beta    = scriptdir + 'qscripts_beta/qscripts/'
scriptdir_alpha   = scriptdir + 'qscripts_jj2/qscripts/'
icondir           = scriptdir + 'packages/gui/resources/'
_opd = os.path.dirname
cachedir          = _opd(_opd(_opd(_opd(scriptdir_alpha)))) + '/db/'

scripts_version = 'release'
scriptdir_current = scriptdir_release
if 'beta' in __file__:
	scriptdir_current = scriptdir_beta
	scripts_version = 'beta'
elif 'jj' in __file__:
	scriptdir_current = scriptdir_alpha
	scripts_version = 'alpha'

# decrepate
mail = {
    'mail_to': ['jo@qvisten.no'],
    'mail_from': 'qpipe@qvisten.no',
    'mail_server': 'mail.qvisten.no'
}

server = os.getenv('QSERVER',  'qfiLe01')
tempdrive = r'\\qtemp\rendertemp'


#-------------------------------------------------------------------------------
# Define Python paths template here
# This is written to c:/Python2x/python_script_paths, with string replacements,
# by install.set_paths
python_paths = ('''\
%(QSCRIPTS)s
%(QSCRIPTS)s/packages
%(QSCRIPTS)s/packages/%(QPATH)s
%(QSCRIPTS)s/packages/%(QBRAIN)s
SCRIPTS/python/plugins
SCRIPTS/external/python/site-packages
SCRIPTS/external/python/site-packages-x%(PY_VERSION)s
SCRIPTS/external/python/site-packages/PIL
SCRIPTS/external/python/site-packages/wx-2.8-msw-unicode
SCRIPTS/external/python/python-testing
SYSTEMDRIVE/python26_x64/lib/site-packages
SYSTEMDRIVE/Python27/lib/site-packages
SYSTEMDRIVE/qvisten_pipeline/arnold/mtoa/SCRIPTS
''')

# Add Python paths for packages that are only used by Maya
maya_paths = ''
if 'maya' in sys.executable:
	maya_paths = '''
SCRIPTS/external/maya/maya-packages
SCRIPTS/external/maya/maya-packages/zoo_release
%(QSCRIPTS)s/apps/maya-packages
'''

nuke_paths = ''

#-------------------------------------------------------------------------------

# Plugin/application paths & versions
# arnold
MTOA_VERSION = 'mtoa_1.2.5.0_q1'
ARNOLD_PATH = r'S:\pipeline\plugins\plugins_2014-win64\arnold\%MTOA_VERSION%'
arnold_license_host = 'qlicense'
arnold_rlm_license = '2764@qlicense' # TODO july 2012 THIS IS SHAVE NOT ARNOLD

# shaveAndHaircut
# DECREPATED???
SHAVE_VERSION = '6.0v53'
if os.environ.get("SHAVE_VERSION"):
	SHAVE_VERSION = os.environ.get("SHAVE_VERSION", SHAVE_VERSION)


mediainfo = r"S:\pipeline\programfiles\video\MediaInfo_0.7.48\MediaInfo.exe"
# imagemagick

# nuke ---------------------------------------------------------------------------
# this is probably decrepated
"""
nuke_exe = 'C:/Program Files/Nuke7.0v1/Nuke7.0.exe'
nuke_version = 701
if '6.3v8' in sys.executable:
	nuke_exe = r'C:/Program Files/Nuke6.3v8/Nuke6.3.exe'
	nuke_version = 638
"""

#-------------------------------------------------------------------------------
##class _config(object):
##
##	@classmethod
##	def vars(cls):
##		return dict((x,getattr(cls, x)) for x in dir(nuke) \
##				    if not x.startswith('__') and not callable(getattr(cls, x)))
##
##	@classmethod
##	def help(cls):
##		print '-'*80,'\n','class nuke(object)\n   ', cls.__doc__
##		for k, v in cls.vars().items():
##			print '    '+k.ljust(15,'.')+v
##		print '-'*80
##
##	def __getitem__(self, k):
##		return getattr(self, k)
##
##
##class nuke(_config):
##	'''Nuke paths config.
##
##	* ``license``
##	  Path to Nuke license file. This is passed as environment variable
##	  'FOUNDRY_LICENSE_FILE' with all render jobs so that we dont have to install
##	  license on each node.
##
##	* ``render_exe``
##	  We use server install of Nuke for rendering, so the render_exe string
##	  points to the server, unlike exe, which tells us the local path to use
##	  when lauching a Nuke file.
##	  The default Nuke version is 7, but we can specify Nuke 6 by using
##	  ``render_exe_6`` instead of just render_exe
##
##	* ``exe``
##	  Path to local Nuke executable, or server version if not installed.
##
##	Note that whereas starting the server version in command line mode is almost
##	as fast as using a locally installed version, launching Nuke gui from the
##	server takes significantly longer than launching a local copy.
##	'''
##	license = r'S:\installers\licenser\Nuke\client.lic'
##
##	render_exe_6 = r'\\qubeserver\Nuke6.3v8\Nuke6.3.exe'
##	render_exe_7 = r'\\qubeserver\Nuke7.0v2\Nuke7.0.exe'
##
##	render_exe = render_exe_7
##	if '6.3v8' in sys.executable:
##		render_exe = render_exe_6
##
##	exe_6 = 'C:/Program Files/Nuke6.3v8/Nuke6.3.exe'
##	exe_7 = 'C:/Program Files/Nuke7.0v2/Nuke7.0.exe'
##
##	if not os.path.exists(exe_6):
##		exe_6 = render_exe_6
##
##	if not os.path.exists(exe_7):
##		exe_7 = render_exe_7
##
##	exe = exe_7
##
##	if '6.3' in sys.executable:
##		exe = exe_6
##
##	@classmethod
##	def get_version(cls, projectname, render=True):
##		if projectname=='pelle2':
##			return (cls.exe_6, cls.render_exe_6)[render]
##		return (cls.exe_7, cls.render_exe_7)[render]


#-------------------------------------------------------------------------------

# misc render config - used by qrender/qsubmit
# there's a lot more qube related stuff in qrender.config
maya_version  = '2014' # default maya version
maya_exe      = 'C:/Program Files/Autodesk/Maya%s/bin/Render.exe'
mayabatch_exe = 'C:/Program Files/Autodesk/Maya%s/bin/mayabatch.exe'
python_64     = r'c:\Python26_x64\python.exe'

# the currently open maya
if 'maya' in sys.executable:
	import pymel.all as p
	current_maya_version = int(p.about(v=1)[:4]),('32', '64')[p.about(is64=1)], 'win' # fix linux
else:
    # Probably debugging outside Maya
    # Let's just stick with the defaults
	current_maya_version = [u'2016', u'x64']
#-------------------------------------------------------------------------------

# Defines what folder is the local pipeline folder.
# This has local copies of Arnold, Rv and a few other apps
local_pipeline_folder =  "C:/qvisten_pipeline"

# The sync folder is used for local playback of footage in Rv
# not in use right now, but back soon
local_sync_folder =  "C:/qvisten_sync"  #decrepated!!!


# ------------------------------------------------------------------------------
# rv path
rv_version = '3.12.20'
rv_dir = r'S:\pipeline\programfiles\rv\rv-win%s-x86-' + rv_version

def _get_rv_path(version, scrap, local=True, force_local=False):
	if not local:
		return rv_dir % version
	local = rv_dir.replace(r'S:\pipeline\programfiles\rv', r'C:\qvisten_pipeline\rv')
	if os.path.exists(local % version) or force_local:
		return (local % version) + scrap
	return (rv_dir % version) + scrap

rvio_exe = _get_rv_path(32, r'\bin\rvio.exe')
rv32     = _get_rv_path(32, r'\bin\rv.exe')
rv64     = _get_rv_path(64, r'\bin\rv.exe')
rvio_exe_server = (rv_dir % 32) + r'\bin\rvio.exe'
rv32_server     = (rv_dir % 32) + r'\bin\rv.exe'
rv64_server     = (rv_dir % 64) + r'\bin\rv.exe'
revolver = _get_rv_path(64, r'_revolver\bin\rv.exe')

try:
	import qconfig.environment as env
	rv64 = env.get_rv(exe=True)
	rv32 = env.get_rv(local_first=False, exe=True)
except:
	pass

if not os.path.exists(rv64):
	# temp hack for using at home
	rvio_exe    = r'S:\pipeline\programfiles\rv\RV-3.10k\bin\rvio.exe'
	rv32 = rv64 = r'S:\pipeline\programfiles\rv\RV-3.10k\bin\rv.exe'


def copy_rv(bat=False):
	# /S : Copy subfolders.
	# /V : Produce verbose output log, showing skipped files
	# /PURGE : Delete dest files/folders that no longer exist in source.
	# /XF Exclude Files matching given names/paths/wildcards.
	flags = '/S /V /PURGE /XF *.pyc'# /XD *doc *html *src *etc'
	command = ('Robocopy %s %s %s' \
		       % (_get_rv_path(64, '', False), _get_rv_path(64, '', force_local=True), flags))
	if bat:
		import tempfile
		tmp = tempfile.NamedTemporaryFile(mode='w+b', bufsize=-1,
				                          suffix='.bat', delete=False)
		tmp = tmp.name
		with open(tmp,'w') as f:
			f.write(command)
		os.startfile(tmp)
	else:
		os.system(command)

# misc applications
imagemagick = 'S:/pipeline/programfiles/graphics/ImageMagick/convert.exe'
montage = 'S:/pipeline/programfiles/graphics/ImageMagick/montage.exe'

if os.getenv('USERDOMAIN')!='QVISTEN': # home cookin'
	imagemagick = 'C:/Users/joju/Documents/_SYNC/gr/ImageMagick-6.7.6-OpenEXR-1.6.1/convert.exe'
	montage = 'C:/Users/joju/Documents/_SYNC/gr/ImageMagick-6.7.6-OpenEXR-1.6.1/montage.exe'




if __name__=='__main__':
	loc = locals().copy()
	import pprint
	print pprint.pformat(loc)
	nuke.help()
	1