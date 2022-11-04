
class XMultiTagItem(QListWidgetItem):


    def keyPressEvent( self, event ):
        print 'A.keyPressEvent', event.key()
        if event.key() == Qt.Key_Tab:
            self._log.debug('Qt.Key_Tab')
            self.completer.complete()
            self.finishEditing(object.text())
            return True
        return super(XMultiTagItem, self).keyPressEvent(event)

    def eventFilter(self, object, event):
        if event.type() == event.KeyPress:
            print 'A.eventFilter', event.key()
            if event.key() == Qt.Key_Tab:
                self._log.debug('Qt.Key_Tab')
                self.completer.complete()
                self.finishEditing(object.text())
                return True
        return False

    def event(self, event):
        if event.type() == QtCore.QEvent.KeyPress:
            print 'A.event', event.key()
            if event.key() == Qt.Key_Tab:
                print 'TABBE 1'#self.tabPressed.emit()
                return True
        return super(XMultiTagCreateItem, self).event(event)

class XMultiTagCreateItem(QListWidgetItem):

    def keyPressEvent( self, event ):
        print 'B.keyPressEvent', event.key()
        if event.key() == Qt.Key_Tab:
            self._log.debug('Qt.Key_Tab')
            self.completer.complete()
            self.finishEditing(object.text())
            return True
        return super(XMultiTagCreateItem, self).keyPressEvent(event)

    def eventFilter(self, object, event):
        if event.type() == event.KeyPress:
            print 'B.eventFilter', event.key()
            if event.key() == Qt.Key_Tab:
                self._log.debug('Qt.Key_Tab')
                self.completer.complete()
                self.finishEditing(object.text())
                return True
        return False

    def event(self, event):
        if event.type() == QtCore.QEvent.KeyPress:
            print 'keyPress 2', event.key()
            if event.key() == Qt.Key_Tab:
                print 'TABBE 2'#self.tabPressed.emit()
                return True
        return super(XMultiTagCreateItem, self).event(event)



def COMMMMMPLETER_TAB_FUCKSHIT(self, next, force, XMultiTagEdit):
    print 'focusNextPrevChild'
    def next_completion(self):
        cmpl = self.completer()
        index = cmpl.currentIndex()
        cmpl.popup().setCurrentIndex(index)
        start = cmpl.currentRow()
        if not cmpl.setCurrentRow(start + 1):
            print 'next_completion', index.data()
            cmpl.setCurrentRow(0)
            #return cmpl.currentIndex()
        return index.data()
##    if force:
##        return super(XMultiTagEdit, self).focusNextPrevChild(next)
##    else:
    completer = self.completer()
    if completer and completer.popup().isVisible():
        text = next_completion(self)
        #self.completer.complete()
        self.finishEditing(text)
        return False
    return super(XMultiTagEdit, self).focusNextPrevChild(next)

class XMultiTagEdit(XListWidget):

    def focusNextPrevChild(self, next, force=False):
        if self._uglyTabHack:
            self._log.info('focusNextPrevChild(next=%s, force=%s) # UGLY TAB HACK' % (next, force))
            import qshot.qt.projexui as projexui
            return projexui.COMMMMMPLETER_TAB_FUCKSHIT(self, next, force, XMultiTagEdit)
        else:
            self._log.info('focusNextPrevChild(next=%s, force=%s' % (next, force))
            return super(XMultiTagEdit, self).focusNextPrevChild(next)
##    def focusNextChild(self, next):
##        print 'focusNextChild'
##        return False
##
##    def focusPreviousChild(self, next):
##        print 'focusPreviousChild'
##        return False

    def event(self, event):
        if self._uglyTabHack \
           and event.type() == QtCore.QEvent.KeyPress:
            self._log.info('keyPress %s' % event.key())
            print 'keyPress 3', event.key()
            if event.key() == Qt.Key_Tab:
                self._log.info('keyPress TAB')
                self.focusNextPrevChild(True, True)
                return True
        return super(XMultiTagEdit, self).event(event)
#/jj
##    __designer_icon__ = resources.find('img/ui/tags.png')

##    def enterEvent(self, event):
##        super(XMultiTagEdit, self).enterEvent(event)
##        self._underMouse = True
##        self.repaint()
##
##    def leaveEvent(self, event):
##        super(XMultiTagEdit, self).leaveEvent(event)
##        self._underMouse = False
##        self.repaint()