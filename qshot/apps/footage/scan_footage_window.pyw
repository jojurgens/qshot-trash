import sys
import scan_footage
from qshot import Path

"""

	ARGS = {
	    'project': _project,
	    'seqs': None,
	    'shots': [{'code': u'q016.0_s001.0', 'id': 25704, 'project': _project},
	              {'code': u'q016.0_s002.0', 'id': 25705, 'project': _project}],
	    'what': 'export_versions_dialog'} # export_movie_dialog
"""

if __name__ == "__main__":
	args = Path(sys.argv[1]).read(pickle=True)
	#print 'PISS'
	#print sys.argv
	#ARGS = eval(sys.argv[1])
	#_project = {'code': u'odd', 'id': 977, 'path_root': u'N:/Odd'}
	appx = scan_footage.BatchGuiApp(None, None, **args)
	appx.exec_DEPRECATED()
