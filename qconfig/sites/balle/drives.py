# unc path overrides for debugging at home
# Roll your own to match your environment at home
import __main__
import qconfig.core as core
# ahhrgg:
import qconfig.sites.qvisten.drives as drives
#core.sites.import_module2('drives', __file__)


class Config_drives(drives.Config_drives):
	def __init__(self, *args, **kwargs):
		super(ConfigDrives, self).__init__(*args, **kwargs)

		self._tempRoot = r'\\balle\n\RENDERTEMP'
		self._paths.update({
		        'drivemap': sdict(**{
		            'n:': r'\\balle\n',
		            'p:': r'\\balle\p',
		            'q:': r'\\balle\q',
		            's:': r'\\balle\s'
		        }),
		        'drives_unc': sdict(
		            feature    = r'\\qfile01\feature',
		            commercial = r'\\qfile01\production',
		            series     = r'\\qfile01\series',
		            scripts    = r'\\qfile01\pipeline',
		        )
		    },

		    render_temp_root= {
		        's:':                          _tempRoot,# + r'\scripts',
		        r'\\qfile01\pipeline':   _tempRoot,# + r'\scripts',
		        'n:':                          _tempRoot,# + r'\feature',
		        r'\\qfile01\feature':    _tempRoot,# + r'\feature',
		        'p:':                          _tempRoot,# + r'\production',
		        r'\\qfile01\production': _tempRoot,# + r'\production',
		        'q:':                          _tempRoot,# + r'\series',
		        r'\\qfile01\series':     _tempRoot,# + r'\series',

		        # testing shit at home
		        r'\\balle\s':                  _tempRoot,# + r'\scripts',
		        r'\\balle\n':                  _tempRoot,# + r'\feature',
		        r'\\balle\p':                  _tempRoot,# + r'\production',
		    }
		)