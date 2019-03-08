# the drive containing the scripts folder
import os
import socket
from qlib.dicts import sdict
import qscripts_config as qsconfig

drive_s = r'//qarchive01/pipeline/'
drive_s = 'S:/'
<<<<<<< HEAD
sysdrive = os.environ.get('SYSTEMDRIVE') + '/'
SERVER = 'qFiLe01'
=======
sysdrive = os.environ['SYSTEMDRIVE'] + '/'
SERVER = 'qFiLe02'
>>>>>>> remotes/origin/master

def path_hack():

	paths = sdict(
        root = sdict(# keep this for backwards compatibility
            feature = 'N:/',
            commercial = 'P:/',
            series = 'Q:/'
            ),
        drives = sdict(
            feature = 'n:',
            commercial = 'n:',
            series = 'n:'
            ),
        drives_unc = sdict(
            feature = r'\\%s\feature' % SERVER,
            commercial = r'\\qfile02',
            series = r'\\qfile02\series',
            scripts = r'\\qarchive01\pipeline'
            ),
        drivemap = sdict(**{
            'n:': r'\\%s\feature' % SERVER,
            'p:':r'\\qfile02',
            'q:':r'\\qfile02\series',
            's:':r'\\qarchive01\archive'
        }),
        seq_files_name = 'seq_files',
        seq_files_flat = False,
        asset = sdict(
            dev_name = 'dev')
        )
	if os.environ['USERDOMAIN'] == 'BALLE':
		# Just some debugging at home. This will break on any other machine
		# than mine, haha
		# TODO: Move this to site specific override
		paths.update({
	        'drivemap': sdict(**{
	            'n:': r'\\balle\n',
	            #'n' : r'\\balle\n',
	            'p:': r'\\balle\p',
	            #'p:': r'\\balle\p',
	            'q:': r'\\balle\q',
	            #'q' : r'\\balle\q',
	            's:': r'\\balle\s',
	            #'s' : r'\\balle\s',
	        }),
	        'drives_unc': sdict(
	            feature = r'\\%s\feature' % SERVER,
	            commercial = r'\\qfile02',
	            series = r'\\qfile02\series',
	            scripts = r'\\qarchive01\pipeline',
	        )
	    })

	# ugly unc hack for askim studio - CARLS and RASMUS machines only
	if socket.gethostname().lower() in ('stasjon68','stasjon69'):
		paths['drivemap']['n'] = r'\\solanfile\drop'
		paths['drivemap']['s'] = r'\\solanfile\drop\pipeline'
		paths['drives_unc']['feature'] = r'\\solanfile\drop'
		paths['drives_unc']['scripts'] = r'\\solanfile\drop\pipeline'

	return paths

drivemap = path_hack().drivemap

if os.environ['USERDOMAIN'].lower() == 'balle':
	drive_s = '//balle/s/'
	# Just some debugging at home. This will break on any other machine than mine, haha
	pathMapping = {
	    's:': r'\\balle\s',
	    'p:': r'\\balle\p',
	    'n:': r'\\balle\n',
	    'q:': r'\\balle\q',
	}

# ------------------------------------------------------------------------------
# RENDER TEMP PATHS

#_tempRoot = r'\\rendermanager\Framestore\renderTemp'
#if os.environ['USERDOMAIN'] != 'QVISTEN':
#	_tempRoot = r'\\balle\n\rendertemp'

render_temp_root= {
	's:':                          qsconfig.tempdrive,# + r'\scripts',
	r'\\%s\pipeline' % SERVER:     qsconfig.tempdrive,# + r'\scripts',
	'n:':                          qsconfig.tempdrive,# + r'\feature',
	r'\\%s\feature' % SERVER:      qsconfig.tempdrive,# + r'\feature',
	'p:':                          qsconfig.tempdrive,# + r'\production',
	r'\\%s\production' % SERVER:   qsconfig.tempdrive,# + r'\production',
	'q:':                          qsconfig.tempdrive,# + r'\series',
	r'\\%s\series' % SERVER:       qsconfig.tempdrive,# + r'\series',

	# testing shit at home
    r'\\balle\s':                  qsconfig.tempdrive,# + r'\scripts',
	r'\\balle\n':                  qsconfig.tempdrive,# + r'\feature',
	r'\\balle\p':                  qsconfig.tempdrive,# + r'\production',
}

# more old shit from sites/qvisten folder
"""
from copy import deepcopy
from _dependencies.qpath import Path
from _dependencies.dicts import sdict

class Config_drives(object):
	def __init__(self):
		self._tempRoot = r'\\qfile01\Framestore\renderTemp'
		self._paths = sdict(
				root = sdict(# keep this for backwards compatibility
				    feature = 'N:/',
				    commercial = 'P:/',
				    series = 'Q:/'
				    ),
				drives = sdict(
				    feature = 'n:',
				    commercial = 'n:',
				    series = 'n:'
				    ),
				drives_unc = sdict(
				    feature = r'\\qfile01\feature',
				    commercial = r'\\qfile01\production',
				    series = r'\\qfile01\series',
				    scripts = r'\\qfile01\pipeline',
				    ),
				drivemap = sdict(**{
				    'n:': r'\\qfile01\feature',
				    #'n' : r'\\qfile01\feature',
				    'p:':r'\\qfile01\production',
				    #'p:': r'\\qfile01\production',
				    'q:':r'\\qfile01\series',
				    #'q' : r'\\qfile01\series',
				    's:':r'\\qfile01\pipeline',
				    #'s' : r'\\qfile01\pipeline',
				}),

				seq_files_name = 'seq_files', # deprecate?
				seq_files_flat = False, # deprecate?
				asset = sdict(
				    dev_name = 'dev'),

				render_temp_root= {
				    's:':                          _tempRoot,# + r'\scripts',
				    r'\\qfile01\pipeline':       _tempRoot,# + r'\scripts',
				    'n:':                          _tempRoot,# + r'\feature',
				    r'\\qfile01\feature':    _tempRoot,# + r'\feature',
				    'p:':                          _tempRoot,# + r'\production',
				    r'\\qfile01\production': _tempRoot,# + r'\production',
				    'q:':                          _tempRoot,# + r'\series',
				    r'\\qfile01\series':     _tempRoot,# + r'\series'
				}
			)


		def get_values(self, qpath=True):
			'''Different ways of getting paths (drive letters and unc) to the different
			production drives.

			This can be accesses with ::

			   config.get_values()
			   # or
			   config.drives
			'''
			paths = deepcopy(_paths)
			def map_path(pths):
				for k, v in pths.items():
					if isinstance(v, basestring):
						pths[k] = Path(v)
					elif isinstance(v, (dict, sdict)):
						map_path(v)
			if qpath:
				map_path(paths)

			return paths

def get_all():
	cnf = Config_drives()
	return {
		'cls': cnf,
		'drives': cnf.get_values()
	}
"""
