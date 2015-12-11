from qshot.qt.QtCore import *
from qshot.qt.QtGui import *
import fnmatch
import sys

END_OF_WORD = list("~!@#$%^&*()_+{}|:\"<>?,./;'[]\\-=")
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
        print(text)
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

        if (not isShortcut
            and (hasModifier or not text
                 or len(completionPrefix) < 2
                 or text[-1] in END_OF_WORD)):
            self.cmp.popup().hide()
            return

        self.cmp.update(completionPrefix)
        self.cmp.popup().setCurrentIndex(self.cmp.completionModel().index(0, 0))

        cr = self.cursorRect()
        cr.setWidth(self.cmp.popup().sizeHintForColumn(0)
                    + self.cmp.popup().verticalScrollBar().sizeHint().width())
        self.cmp.complete(cr)


from fnmatch import fnmatch
class Completer(QCompleter):
    def __init__(self,stringlist,parent=None):
        super(Completer,self).__init__(parent)
        self.stringlist=stringlist
        self.setModel(QStringListModel())

    def update(self, text):
        print 'update', text
        filtered= [x for x in self.stringlist
                   if match_shotname(x, text)]
        self.model().setStringList(filtered)
        self.popup().setCurrentIndex(self.model().index(0, 0))


from fnmatch import fnmatch

def match_shotname(shotname, searchtext, print_=False):
    clean = searchtext

    if ' ' in clean:
        clean = clean.replace(' ', 's')
    if '_'  in clean:
        clean = clean.replace('_', 's')
    clean = clean.replace('ss', 's')

    partitions = [clean]
    for element in ('q','s'):
        if element in partitions[-1]:
            chunk = partitions.pop(-1).partition(element)
            partitions.extend(chunk)

    partitions = [x for x in partitions if x]
    pattern = []
    for x in partitions:
        if '*' in x:
            pattern.append(x)
        elif all([y.isdigit() for y in x]):
            pattern.append('%03d' % int(x))
        elif '.' in x:
            if x.startswith('.'):
                pattern.append(x)
            else:
                splat = x.split('.')
                pattern.append('%03d.%s' % (int(splat[0]),int(splat[1])))
        else:
            pattern.append(x)
##        for i, x in enumerate(pattern):
##            if i>1 and pattern[i-1] == 's' and len(x) in (3,:
##                pattern[i] = 's%s' % pattern.pop(i)

    patternstr = ''
    if pattern[0] not in ('q','s'):
        if '*' not in pattern[0]:
            pattern[0] = 'q%s'%pattern[0]
        else:
            pattern[0] = '*%s'%pattern[0]

    patternstr = '*'.join(pattern).replace('**','*').replace('qq','q').replace('q*','q')
    patternstr = ('%s*' % patternstr).replace('**','*')
    if print_:
        print searchtext.ljust(13), '>',clean.ljust(13),'>', \
              (','.join(partitions)).ljust(13), \
              patternstr.ljust(13), \
              shotname, fnmatch(shotname, patternstr)
    return patternstr

if __name__=='__main__':
    for search, shotname in (
                             ['q1*21',       'q001.0_s021.0'],
                             ['q1 21',       'q001.0_s021.0'],
                             ['q1.2s1',      'q001.2_s001.0'],
                             ['1*21',        'q001.0_s021.0'],

                             ['q001 21',     'q001.0_s021.0'],
                             ['q001s1',      'q001.0_s001.0'],
                             ['q001.0_s001', 'q001.0_s001.0'],
                             ['q001_s001',   'q001.0_s001.0'],
                             ['1 21',        'q001.0_s021.0'],
                             ['1.1 2.2',     'q001.1_s002.2'],
                             ['q1',          'q001.0'],
                             ['q1*',         'q100.0'],
                             ['q01* 2*',     'q012.0_s200.0'],
                             ['q01*2',     'q012.0_s200.0']):
        match_shotname(shotname, search, True)

if __name__=='__main__':
    from random import randint as ri
    app=QApplication(sys.argv)
    shots = ['q001.0_s%03d.0' % i for i in range(10)]\
        + ['q002.0_s%03d.0' % i for i in range(23)]\
        + ['q003.0_s%03d.0' % i for i in range(31)]\
        + ['q004.0_s%03d.0' % i for i in range(16)]
    cmp = Completer(shots)
    window=QMainWindow()
    edit=TextEdit()
    edit.setCompleter(cmp)
    window.setCentralWidget(edit)
    window.show()

    app.exec_()