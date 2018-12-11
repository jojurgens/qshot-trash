import sys
import scan_footage
from qshot.qt import QtGui
from qshot import Path
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)
LOG = register_logger(_LOGNAME)

"""
    Args are saved to a pickled file. How silly.

	ARGS = {
	    'project': _project,
	    'seqs': None,
	    'shots': [{'code': u'q016.0_s001.0', 'id': 25704, 'project': _project},
	              {'code': u'q016.0_s002.0', 'id': 25705, 'project': _project}],
	    'what': 'export_versions_dialog'} # export_movie_dialog
"""

if __name__ == "__main__":
	LOG.info(sys.argv[1])
	args = Path(sys.argv[1]).read(pickle=True)
	LOG.debug('%s: %i shots' % (args['what'], len(args['shots'])))

	qapp = QtGui.QApplication([])
	appx = scan_footage.BatchGuiApp(None, None, **args)
	appx.build_gui()
	from qshot.qt.style import applyQshotStyle
	applyQshotStyle(appx.window)
	appx.window.show()
	qapp.exec_()