import nuke
import PySide.QtCore as QtCore
import PySide.QtGui as QtGui
from nukescripts import panels

##if __name__=='__main__':
##    sys.path.insert(0, r'C:\qvisten_pipeline\qshot-dev')
##
##if r'C:\qvisten_pipeline\python\py27-x64' not in sys.path:
##    sys.path.insert(0, r'C:\qvisten_pipeline\python\py27-x64')
##    import MySQLdb
##    import _pyqt

import qshot.gui.main


class NukeQshot(qshot.gui.main.QshotWindow):
    def __init__(self, parent):
		assert parent is not None
        super(NukeQshot, self).__init__()
        self.show()
        self.centralWidget().setContentsMargins(0,0,0,0)
        self.centralWidget().layout().setContentsMargins(0,0,0,0)

##    def on_after_selection_changed_DATA(self, page, view, selected):
##        #import qshot.programs.hiero.wing
##        print 'on_after_selection_changed_DATA', selected

    def on_after_selection_changed_DATA(self, page, view, selected):
        import qshot.programs.hiero.hiero_qshot as hiero_qshot
        reload(hiero_qshot)
        hiero_qshot.selectTrackItems(selected)
        self.statusbar_contents.set_info('', page) #


class NukeQshotWidget(QtGui.QWidget):
    def __init__(self, parent):
		assert parent is not None
        super(NukeQshotWidget, self).__init__()
        self.QSHOT = qshot.gui.main.QshotWindow()

        lay = QtGui.QVBoxLayout(self)
        #
        #for x in (self, lay, self.QSHOT.centralWidget(),
        #          self.QSHOT.centralWidget().layout()):
        try:
            self.setContentsMargins(0,0,0,0)
            lay.setContentsMargins(0,0,0,0)
            self.QSHOT.centralWidget().setContentsMargins(0,0,0,0)
            self.QSHOT.centralWidget().layout().setContentsMargins(0,0,0,0)
        except:
            print x
        self.QSHOT.show()
        self.QSHOT.hide()
        lay.addWidget(self.QSHOT.centralWidget())
##    def on_after_selection_changed_DATA(self, page, view, selected):
##        #import qshot.programs.hiero.wing
##        print 'on_after_selection_changed_DATA', selected

    def on_after_selection_changed_DATA(self, page, view, selected):
        import qshot.programs.hiero.hiero_qshot as hiero_qshot
        reload(hiero_qshot)
        hiero_qshot.selectTrackItems(selected)
        self.statusbar_contents.set_info('', page) #


#def registerQshot():
pane = nuke.getPaneFor('Properties.1')
panels.registerWidgetAsPanel('NukeQshotWidget', 'Qshot', 'uk.co.thefoundry.qshot').addToPane(pane)