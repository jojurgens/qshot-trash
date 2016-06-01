# the drive containing the scripts folder
import os
import socket
from qlib.dicts import sdict
import qscripts_config as qsconfig

drive_s = r'//qarchive01/pipeline/'
drive_s = 'S:/'
sysdrive = os.environ.get('SYSTEMDRIVE') + '/'
SERVER = 'qFiLe01'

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
            commercial = r'\\qfile01\commercial',
            series = r'\\qfile01\series',
            scripts = r'\\qarchive01\pipeline'
            ),
        drivemap = sdict(**{
            'n:': r'\\%s\feature' % SERVER,
            'p:':r'\\qfile01\commercial',
            'q:':r'\\qfile01\series',
            's:':r'\\qarchive01\pipeline'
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
	            commercial = r'\\qfile01\commercial',
	            series = r'\\qfile01\series',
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
