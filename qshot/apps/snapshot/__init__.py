import sys as _sys
import os as _os
from snapshot import *

def init_save_ovveride():
	if 'maya' in _sys.executable.lower():
		import pymel.all as p
		if p.optionVar['qloadSnapshot_v2']:
			here = _os.path.dirname(__file__).replace('\\','/')
			print('source "%s";' % here + '/FileMenu_SaveItem.mel')
			p.mel.source(here + '/FileMenu_SaveItem.mel')