import os, sys
__version__ = '2.1'
__status__ = 'beta'
__author__ = 'Jo Jurgens'
__email__ = 'jo@qvisten.no'

try:
	__qscripts_version__ = __file__.replace('\\','/').lower().split('/qscripts_')[1].split('/')[0]
except:
	__qscripts_version__ = '' # buggy inside Maya?

_d = os.path.dirname
sourcefiles = _d(_d(_d(__file__))).replace('\\','/') +\
    '/sourcefiles/big_buck_bunny/'

xml_prmr = sourcefiles + 'singleSequence_prmr.pcl'
#xml_prmr = r"S:\pipeline\qscripts\qScripts_jj\qscripts\packages\qcut\sourcefiles\projects\multiple_tracks.xml"
xml_fcp = sourcefiles + 'singleSequence_fcp_v5.xml'


def qcut(projectname=''):
	# using a bunch of relative imports, so set this folder first in sys.path
	here = os.path.dirname(__file__)
	if sys.path[0] != here:
		sys.path.insert(0, here)
	import cutlist_gui
	cutlist_gui.main(projectname=projectname)