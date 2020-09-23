"""
Goddamn circular import problems
"""
import qshot

LOAD_ALL = False
LOAD_FIRST = True
LOAD_LAST = False


class TABNAMES:
	prefix    = ''
	explore   = prefix+'fileBrowser'
	explore2  = prefix+'fileBrowser2'
	qload     = prefix+'qload'
	version   = prefix+'Version'
	shot      = prefix+'Shot'
	gallery   = prefix+'gallery'
	task      = prefix+'Task'
	shotcards = prefix+'ShotCards'
	smcuts    = prefix+'SmCuts'
	take      = prefix+'Take'
	render    = prefix+'Render'
	publishEvents = 'PublishEvent'
	shotPage_linkedAssets = prefix+'assetsLinkedToShots'
	shotPage_assetPropertyPanel = 'shotPage_shotAssetPropertyPanel'
	seqPage_assetsLinkedToSeqs  = prefix+'seqPage_assetsLinkedToSeqs'
	seqPage_assetsLinkedToShots = prefix+'seqPage_assetsLinkedToShots'
	slatePage_assets = prefix + 'slatePage_assets'
	slatePage_shots = prefix + 'slatePage_shots'
	slatePage_takes = prefix + 'slatePage_takes'
	seqList_on_AssPage = prefix+'seqList_on_AssPage'
	shotList_on_AssPage = prefix+'shotList_on_AssPage'
	shotsLinkedToSeq = prefix+'shotsLinkedToSeq'
	notes = prefix+'NotePanelXYZ'
	movie = prefix+'movie'
	candidate = prefix+'candidate'


# goddamn circular import - fix later
SPACE = 0
_GALLERY = qshot.constants.GALLERY
_SPLITTABWIDGET = qshot.EXECUTABLE != 'maya'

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
	from qshot.qt import QtGui
	class __LazyWidgetBase(QtGui.QWidget):
		pass
	class __EntityTabWidgetBase(QtGui.QTabWidget):
		pass
