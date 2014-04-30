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

				seq_files_name = 'seq_files', # decrepate?
				seq_files_flat = False, # decrepate?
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