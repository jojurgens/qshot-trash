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
    if self.completer().popup().isVisible():
        print 'COMPLETE'
        text = next_completion(self)
        #self.completer.complete()
        self.finishEditing(text)
        return False
    print 'FUCKSHIT focusNextPrev'
    return super(XMultiTagEdit, self).focusNextPrevChild(next)