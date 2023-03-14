import fnmatch
import sys
from qshot.qt.QtCore import *
from qshot.qt.QtGui import *
import qshot.qt.omnibar.entitybar as entitybar
from qshot.qsix import range2

END_OF_WORD = list("~!@#$%^&()_+{}|:\"<>?,/;'[]\\-=") # *.
class TextEdit(QTextEdit):

    def __init__(self,parent=None):
        super(TextEdit,self).__init__(parent)
        self.cmp=None

    def setCompleter(self,completer):
        if self.cmp:
            self.disconnect(self.cmp,0,0)
        self.cmp=completer
        if (not self.cmp):
            return
        self.cmp.setWidget(self)
        self.cmp.setCompletionMode(QCompleter.PopupCompletion)
        self.cmp.setCaseSensitivity(Qt.CaseInsensitive)
        self.connect(self.cmp,SIGNAL('activated(QString)'),self.insertCompletion)

    def completer(self):
        return self.cmp

    def insertCompletion(self,string):
        tc=self.textCursor()
        tc.movePosition(QTextCursor.StartOfWord,QTextCursor.KeepAnchor)
        tc.insertText(string)
        self.setTextCursor(tc)

    def textUnderCursor(self):
        tc=self.textCursor()
        tc.select(QTextCursor.WordUnderCursor)
        return tc.selectedText()

    def keyPressEvent(self,e):
        text = e.text()
        modifiers = e.modifiers()
        # do nothing if key is return, enter, tab etc
        if (self.cmp and self.cmp.popup().isVisible()):
            if e.key() in (Qt.Key_Enter,Qt.Key_Return,Qt.Key_Escape,Qt.Key_Tab,Qt.Key_Backtab):
                e.ignore()
                return

        isShortcut=((modifiers & Qt.ControlModifier) and e.key()==Qt.Key_E)
        if (not self.cmp or not isShortcut):
            super(TextEdit, self).keyPressEvent(e)

        ctrlOrShift = modifiers & (Qt.ControlModifier | Qt.ShiftModifier)
        if (not self.cmp or (ctrlOrShift and not text)):
            return

        hasModifier = (modifiers != Qt.NoModifier) and not ctrlOrShift
        completionPrefix = self.textUnderCursor()

        # or len(completionPrefix) < 2
        if (not isShortcut
            and (hasModifier or not text
                 or text[-1] in END_OF_WORD)):
            self.cmp.popup().hide()
            return

        self.cmp.update(self.toPlainText())
        self.cmp.popup().setCurrentIndex(self.cmp.completionModel().index(0, 0))

        cr = self.cursorRect()
        cr.setWidth(self.cmp.popup().sizeHintForColumn(0)
                    + self.cmp.popup().verticalScrollBar().sizeHint().width())
        self.cmp.complete(cr)


from fnmatch import fnmatch
from qshot.api.shot import shot_searchstring
class Completer(QCompleter):
    def __init__(self,stringlist,parent=None):
        super(Completer,self).__init__(parent)
        self.stringlist=stringlist
        self.setModel(QStringListModel())

    def update(self, text):
        #print 'update', text
        searchstring = shot_searchstring(text)
        if searchstring:
            #print text, searchstring
            filtered= [x for x in self.stringlist
                       if fnmatch(x, searchstring)]
            self.model().setStringList(filtered)
            self.popup().setCurrentIndex(self.model().index(0, 0))


if __name__=='__main__':
    from random import randint as ri
    qapp=QApplication(sys.argv)
    shots = []
    for x in range2(120): # seqs
        for y in range2(25): # shots
            for z in [0,1,5]: # shot decimals
                shots.append('q%03d.0_s%03d.%i' % (x,y,z))
    cmp = Completer(shots)
    window=QMainWindow()
    edit=TextEdit()
    edit.setCompleter(cmp)
    window.setCentralWidget(edit)
    window.show()

    qapp.exec_()