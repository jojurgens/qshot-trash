"""
Goddamn circular import problems
"""
import qshot
import qshot.config2.gui as guiconfig

LOAD_ALL = False
LOAD_FIRST = True
LOAD_LAST = False


# goddamn circular import - fix later
SPACE = 0
_GALLERY = qshot.constants.GALLERY
_SPLITTABWIDGET = True
TABNAMES = {
    'explore': 'fileBrowser',
    'version': 'Version',
    'shot': 'Shot',
    'gallery': _GALLERY,
    'task': 'Task',
    'shotcards': 'ShotCards',
    'smcuts': 'SmCuts',
    'take': 'Take',
    'filestructure': 'FileStructure',
    'ASSLIST_ON_SHOTPAGE': 'LinkedAssets',
    'ASSLIST_ON_SEQPAGE': 'LinkedAssets-seq',
    'ASSSHOTLIST_ON_SEQPAGE': 'LinkedAssets-shot',
    'SEQLIST_ON_ASSPAGE': 'SeqList_on_AssPage',
    'SHOTLIST_ON_ASSPAGE': 'ShotList_on_AssPage',
}

_SPLITTABWIDGET = guiconfig.splitTabWidget

if _SPLITTABWIDGET:
	from qshot.qt.widgets.splitTabWidget import SplitTabWidget, _TabWidget
	class __LazyWidgetBase(_TabWidget):
		pass
	class __EntityTabWidgetBase(SplitTabWidget):
		pass
else:
	# Use standard QTabWidget instead of funky SplitTabWidget with PyQt5/PySide2
	# Todo: Implement auto expand on tab click when using standard QTabWidget
	# Todo: Should probably use standard widget inside Maya
	class __LazyWidgetBase(QtGui.QWidget):
		pass
	class __EntityTabWidgetBase(QtGui.QTabWidget):
		pass
