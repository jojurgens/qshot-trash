from snapshot import *

def init_save_override():
	import pymel.all as p
	import os
	here = os.path.dirname(__file__).replace('\\','/')
	print('source "%s";' % here + '/FileMenu_SaveItem.mel')
	p.mel.source(here + '/FileMenu_SaveItem.mel')
