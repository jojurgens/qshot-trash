import os, sys
HERE = os.path.dirname(__file__)
if (HERE+'\\projex') not in sys.path:
    sys.path.append(HERE)
    sys.path.append(HERE+'\\projex')
    sys.path.append(HERE+'\\projexui')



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