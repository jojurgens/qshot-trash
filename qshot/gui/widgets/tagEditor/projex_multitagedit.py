""" Defines a multi-taggable widget object, like a magnet board. """
from __future__ import print_function
from qshot.qsix import unicode
from qshot.qsix import range2
from qshot.qsix import map2

# define authorship information
__authors__         = ['Eric Hulser']
__author__          = ','.join(__authors__)
__credits__         = []
__copyright__       = 'Copyright (c) 2011, Projex Software, LLC'
__license__         = 'LGPL'

__maintainer__      = 'Projex Software, LLC'
__email__           = 'team@projexsoftware.com'



# qshot changes
ROUNDED_RECT = 5
PAINT_UGLY_BORDER = False

# set tag width to font metrics + SIZEHINT
SIZEHINT = 14

TEXT_OFFSET_LEFT = 5
TEXT_BORDER_RIGHT = (3, 11)
X_OFFSET_RIGHT = 11 # originally 14
X_COLOR = (181, 209, 244)
COPY_PASTE_TAGS = True

LOGGING = True
from qshot import loggers

nativestring = unicode
import qshot
from qshot.qt.QtCore import Signal, Slot, Property
from qshot.qt.QtCore import QSize,\
     Qt,\
     QMimeData

from qshot.qt import QtGui, QtCore
from qshot.qt.QtGui import QListWidgetItem,\
     QItemDelegate,\
     QFontMetrics,\
     QPixmap,\
     QLineEdit,\
     QCompleter,\
     QColor,\
     QApplication

from qshot.qt.projexui.xlistwidget import XListWidget

_DEBUG_PRINTING = True
def _dbgprnt(level, msg):
    #if _DEBUG_PRINTING:#and level < 2:
    #    print(msg)
    pass


#------------------------------------------------------------------------------

class XMultiTagItem(QListWidgetItem):
    def __eq__(self, other):
        return id(self) == id(other)

    def __init__( self, text, parent ):
        if parent is None:
            qshot.RAISE_HELL('parent is None')
        ## _dbgprnt(1, 'XMultiTagDelegate.__init__ parent: %s/%s' % (parent.objectName(), parent.objectName()))
        super(XMultiTagItem, self).__init__(text)
        #self.setText(text)
        self._parent = parent
        try:
            self._globalConfig = parent.topLevelWidget().config_global
        except:
            self._globalConfig = None
        ## _dbgprnt(2, 'XMultiTagItem.__init__ 2')

        # set default properties
        self.setText(text) # redundant
        self.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.setFlags(self.flags() | Qt.ItemIsEditable)

        palette = parent.palette()
        self.setForeground(palette.color(palette.ButtonText))
##        self.setBackgroundColor(QtGui.QColor('yellow'))
        ## _dbgprnt(2, 'XMultiTagItem.__init__ 3')

    def setText( self, text ):
        """
        Sets the text for this item and resizes it to fit the text and the
        remove button.

        :param      text | <str>
        """
        super(XMultiTagItem, self).setText(text)
        ## _dbgprnt(2, "XMultiTagItem.setText('%s')" % text)
        font = self.font()
        # cheap hack to compensate for global fontSize. Doesnt work too well
        if self._globalConfig and getattr(self._globalConfig, 'fontSize', None):
            fontSize = self._globalConfig.fontSize
            font.setPointSize(int(fontSize))

        metrics = QFontMetrics(font)

        hint = QSize(metrics.width(text) + SIZEHINT, 18)
        ## _dbgprnt(3, 'XMultiTagItem.setText 2 - setSizeHint')
        self.setSizeHint(hint)
        ## _dbgprnt(3, 'XMultiTagItem.setText 3 - done')

#------------------------------------------------------------------------------

class XMultiTagCreateItem(QListWidgetItem):
    """An empty QListWidgetItem for typing into. instanced by XMultiTagEdit.createItem()"""
    _log = loggers.getLogger('XMultiTagCreateItem')
    def __eq__(self, other):
        return id(self) == id(other)

    def __init__( self, parent ):
        if parent is None:
            qshot.RAISE_HELL('parent is None')
        super(XMultiTagCreateItem, self).__init__(parent)
        self._log.info('')
        ## _dbgprnt(1, 'XMultiTagCreateItem.__init__ 1 (empty QListWidgetItem for typing into)')
        ## _dbgprnt(1, 'XMultiTagCreateItem parent: %s/%s' % (parent, parent.objectName()))

        self.setFlags( Qt.ItemIsEnabled | Qt.ItemIsEditable )
        ## _dbgprnt(1, 'XMultiTagCreateItem.__init__ 2')

        self.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.setSizeHint(QSize(50, 18)) # size of lineEdit when writing new tag
        ## _dbgprnt(1, 'XMultiTagCreateItem.__init__ 3')
##        self.setBackgroundColor(QtGui.QColor('blue'))

#------------------------------------------------------------------------------

class XMultiTagDelegate(QItemDelegate):

    def createEditor( self, parent, option, index ):
        """
        Overloads the create editor method to assign the parent's completer to
        any line edit created.

        :param      parent | <QWidget>
                    option | <QStyleOption>
                    index  | <QModelIndex>

        :return     <QWidget> || None
        """
        multi_tag = self.parent()
        #projexui.ancestor(self, XMultiTagEdit)
        ## _dbgprnt(1, 'XMultiTagDelegate.createEditor 1 - QLineEdit, parent: %s/%s' % (parent.objectName(), parent.objectName()))
        # parent passed here is qt_scrollarea_viewport
        # multi_tag/self.parent() is TagEditor4 listWIdget
        # changing parenting didnt solve crashing
        ##edit = QLineEdit(multi_tag)
        edit = QLineEdit(parent)
        ## _dbgprnt(3, 'XMultiTagDelegate.createEditor 2')
        edit.setFrame(False)
        ## _dbgprnt(3, 'XMultiTagDelegate.createEditor 3')
        edit.setCompleter(multi_tag.completer())
        ## _dbgprnt(3, 'XMultiTagDelegate.createEditor 4')
        edit.installEventFilter(multi_tag)
        ## _dbgprnt(2, 'XMultiTagDelegate.createEditor 5')
        return edit
# FixMe: I dont think changing the text in the actual QLineEdit itself has any effect.
##        edit.textChanged.connect(self.lineEdit_textChanged)
##        edit.textEdited.connect(self.line_textEdited)
##
##        return edit
##
##    def lineEdit_textChanged(self, *args):
##        ## _dbgprnt 'textChanged', args[0]
##
##    def line_textEdited(self, *args):
##        ## _dbgprnt 'textEdited', args[0]

    def drawDisplay( self, painter, option, rect, text ):
        """
        Handles the display drawing for this delegate.

        :param      painter | <QPainter>
                    option  | <QStyleOption>
                    rect    | <QRect>
                    text    | <str>
        """
        painter.setBrush(Qt.NoBrush)

        if (option.state & QtGui.QStyle.State_MouseOver):
            borderRight = TEXT_BORDER_RIGHT[1]
        else:
            borderRight = TEXT_BORDER_RIGHT[0]

        painter.drawText(rect.left() + TEXT_OFFSET_LEFT,
                         rect.top(),
                         rect.width() - borderRight,
                         rect.height(),
                         option.displayAlignment,
                         text)

    def paint( self, painter, option, index ):
        """
        Overloads the paint method from Qt to perform some additional painting
        on items.

        :param      painter | <QPainter>
                    option  | <QStyleOption>
                    index   | <QModelIndex>
        """
        if not self.parent()._showSelectionBorder:
            option.state &= ~QtGui.QStyle.State_HasFocus # fuck you, qt
        # draw the background
        edit = self.parent()
        item = edit.item(index.row())
        if ( not isinstance(item, XMultiTagCreateItem) ):
            if ( item.isSelected() ):
                painter.setBrush(edit.highlightColor())
            else:
                painter.setBrush(edit.tagColor())

            if ROUNDED_RECT:
                painter.drawRoundedRect(option.rect, 5,5) # jj
            else:
                painter.drawRect(option.rect)

        painter.setBrush(Qt.NoBrush)
        painter.setPen(item.foreground().color())

        super(XMultiTagDelegate, self).paint(painter, option, index)

        # draw the border
        item = self.parent().item(index.row())
        if ( not isinstance(item, XMultiTagCreateItem) ):

            painter.setPen(edit.borderColor())
            painter.setBrush(Qt.NoBrush)
            if ROUNDED_RECT:
                painter.drawRoundedRect(option.rect, ROUNDED_RECT, ROUNDED_RECT) # jj
            else:
                painter.drawRect(option.rect) # jj

            if (option.state & QtGui.QStyle.State_MouseOver):
                xRect = QtCore.QRect(option.rect.right() - X_OFFSET_RIGHT,
                                     option.rect.top() + 1, 16, 16)

                if option.rect.right() > self.parent().width()-8:
                    xRect = QtCore.QRect(self.parent().width()-6 - X_OFFSET_RIGHT,
                                         option.rect.top() + 1, 16, 16)

                paintRect = QtCore.QRect(xRect.x()+4, xRect.y(),
                                         option.rect.width()-3, option.rect.height()-1)

                color = [edit.tagColor(), edit.highlightColor()][item.isSelected()]
                painter.fillRect(paintRect, color)#QtGui.QColor('blue'))

                painter.setPen(QColor(*X_COLOR))
                painter.drawText(xRect, Qt.AlignCenter, 'x')

    def setModelData(self, editor, model, index):
        ## _dbgprnt(2, 'XMultiTagCreateItem.setModelData 1')
        super(XMultiTagDelegate, self).setModelData(editor, model, index)

        multi_tag = self.parent()#projexui.ancestor(editor, XMultiTagEdit)
        multi_tag.setFocus()
        ## _dbgprnt(3, 'XMultiTagCreateItem.setModelData 2')

#------------------------------------------------------------------------------

class XMultiTagEdit(XListWidget):
    tagCreated = Signal(str)
    tagRemoved = Signal(str)
    _log = loggers.getLogger('XMultiTagEdit')

    def __init__( self, parent = None ):
        ## _dbgprnt(1, 'XMultiTagEdit.init 1')
        super(XMultiTagEdit, self).__init__(parent)
        self._log.debug('')

        # define custom properties
        self._createItem     = None
        self._completer      = None
        self._itemsRemovable = True
        self._unique         = True
        """
        self._highlightColor = QColor(181, 209, 244)
        self._tagColor       = QColor(181, 209, 244, 50)
        self._borderColor    = QColor(150, 178, 213)

        self._highlightColor = QColor(255, 0, 0)
        self._tagColor       = QColor(0, 255, 0, 50)
        self._borderColor    = QColor(0, 0, 255)
        """

        self._highlightColor = QColor(150, 150, 150)
        self._tagColor       = QColor(75, 75, 75)
        self._borderColor    = QColor(80, 80, 80)
        self._showSelectionBorder = False
        self._uglyTabHack = True

        self._options        = None
        self._insertAllowed  = False
        self._editable       = True

##        # make sure the highlighting works # huh?
##        palette = self.palette()
##        palette.setColor(palette.Highlight, self._highlightColor)
##        self.setPalette(palette)

        # setup default options
        self.setItemDelegate(XMultiTagDelegate(self))
        self.setMinimumHeight(28)
        self.setMouseTracking(True)
        self.setMovement(XListWidget.Static)
        self.setResizeMode(XListWidget.Adjust)
        self.setDragDropMode(XListWidget.DragOnly) # handling drops internally
        self.setViewMode(XListWidget.IconMode)
        self.setEditTriggers(XListWidget.DoubleClicked | \
                             XListWidget.SelectedClicked | \
                             XListWidget.AnyKeyPressed )
        self.setSpacing(3)
        self.setAcceptDrops(True)
        self.clear('init')

##      self.setTabKeyNavigation(False)
##        self.setFocusPolicy(Qt.NoFocus)
        self.setSelectionMode(QtGui.QTreeWidget.ExtendedSelection)

        # track changes to items
        self.itemChanged.connect(self.handleTagChange)

    _DESPERATE_BUGFIX_ATTEMPT = False
    @Slot(str)
    def addTag( self, tag ):
        """
        Adds a new tag to the edit.

        :param      tag | <str>

        :return     <bool>
        """
        # Takes the text from create_item and makes a new tag item, that
        # is inserted BEFORE the create_item. (trying to fix a lot of strange
        # bugs with this - the new tag was inserted AFTER the create_item
        # instead)
        """
        ## _dbgprnt('XMultiTagEdit.addTag 1')
        self._log.debug(tag)
        if ( not (tag and self.isTagValid(tag)) ):
            return False

        self.blockSignals(True)
        ## _dbgprnt('XMultiTagEdit.addTag 2')
        create_item = self.createItem()
        ## _dbgprnt('XMultiTagEdit.addTag 3')
        if create_item:
            self.insertItem(self.row(create_item), XMultiTagItem(tag, self))
            ## _dbgprnt('XMultiTagEdit.addTag 4')
            create_item.setText('')
        else:
            ## _dbgprnt('XMultiTagEdit.addTag 5')
            self.addItem(XMultiTagItem(tag, self))
        self.blockSignals(False)

        ## _dbgprnt('XMultiTagEdit.addTag 6')
        if ( not self.signalsBlocked() ):
            self.tagCreated.emit(tag)
        ## _dbgprnt('XMultiTagEdit.addTag 7')

        return False
        """
        import qshot.scratch
        #reload(qshot.scratch)
        return qshot.scratch.fuckingTagWidgetPoop(self, tag)

    def borderColor( self ):
        """
        Returns the color used for the tag border.

        :return     <QColor>
        """
        return self._borderColor

    def clear( self, called_by='' , blockSignals=False):
        """
        Clears the items for this edit.
        """
        ## _dbgprnt(1, 'XMultiTagEdit.clear (%s)' % called_by)
        self._log.debug('clear - called by %s' % called_by)
        blocked = self.signalsBlocked()
        if blockSignals:
            self.blockSignals(True)
        ## _dbgprnt(3, 'XMultiTagEdit.clear 2')
        super(XMultiTagEdit, self).clear()
        ## _dbgprnt(2, 'XMultiTagEdit.clear 3')
        self._createItem = None
        self.blockSignals(blocked)

    def completer( self ):
        """
        Returns the completer instance linked with this edit.

        :return     <QCompleter> || None
        """
        ## _dbgprnt(1, 'XMultiTagEdit.completer')
        return self._completer

    def copy( self ):
        """
        Copies the selected items to the clipboard.
        """
        self._log.debug('')
        text = []
        if self.selectedItems():
            for item in self.selectedItems():
                text.append(nativestring(item.text()))
        else:
            text = self.tags()
        QApplication.clipboard().setText(','.join(text))

    def createItem( self ):
        """
        Returns a reference to the create item that is used for this edit.

        :return     <XMultiTagCreateItem>
        """
        self._log.debug('')
        if not self.isEditable():
            return None

        ### _dbgprnt(1, 'XMultiTagEdit.createItem 2 %s' % str(self._createItem).split(' ')[-1])
        if self._createItem is None:
            self.blockSignals(True)
            ## _dbgprnt(1, 'XMultiTagEdit.createItem CREATING ITEM')
            self._createItem = XMultiTagCreateItem(self)
            ## _dbgprnt(1, 'XMultiTagEdit.createItem 3: CREATED %s' % str(self._createItem).split(' ')[-1])

            self.addItem(self._createItem)
            ### _dbgprnt(1, 'XMultiTagEdit.createItem 4')
            self.blockSignals(False)
        else:
            ## _dbgprnt(1, 'XMultiTagEdit.createItem REUSE EXISTING')
            pass
        ## _dbgprnt(1, 'XMultiTagEdit.createItem 5')
        return self._createItem

    def dragEnterEvent( self, event ):
        """
        Handles the drag enter event.

        :param      event | <QDragEvent>
        """
        self._log.debug('')
        ## _dbgprnt(1, 'XMultiTagEdit.dragEnterEvent')

        tags = nativestring(event.mimeData().text())

        if ( event.source() == self ):
            event.acceptProposedAction()
        elif ( tags ):
            event.acceptProposedAction()
        else:
            super(XMultiTagEdit, self).dragEnterEvent(event)

    def dragMoveEvent( self, event ):
        """
        Handles the drag move event.

        :param      event | <QDragEvent>
        """
        self._log.debug('')
        ## _dbgprnt(1, 'XMultiTagEdit.dragMoveEvent')
        tags = nativestring(event.mimeData().text())

        if ( event.source() == self ):
            event.acceptProposedAction()
        elif ( tags ):
            event.acceptProposedAction()
        else:
            super(XMultiTagEdit, self).dragMoveEvent(event)

    def dropEvent( self, event ):
        """
        Handles the drop event.

        :param      event | <QDropEvent>
        """
        self._log.debug('')
        ## _dbgprnt(1, 'XMultiTagEdit.dropEvent')
        tags = nativestring(event.mimeData().text())

        # handle an internal move
        if event.source() == self:
            curr_item = self.selectedItems()[0]
            create_item = self.createItem()

            # don't allow moving of the creation item
            if curr_item == create_item:
                return

            targ_item = self.itemAt(event.pos())
            if not targ_item:
                targ_item = create_item

            curr_idx  = self.row(curr_item)
            targ_idx  = self.row(targ_item)
            if ( targ_idx == self.count() - 1 ):
                targ_idx -= 1

            # don't bother moving the same item
            if ( curr_idx == targ_idx ):
                return

            self.takeItem(self.row(curr_item))
            self.insertItem(targ_idx, curr_item)
            self.setCurrentItem(curr_item)

        elif ( tags ):
            for tag in tags.split(','):
                tag = tag.strip()
                if ( self.isTagValid(tag) ):
                    self.addTag(tag)

        else:
            event.accept()

    def eventFilter(self, object, event):
        """
        Filters the key press event on the editor object to look for backspace
        key strokes on blank editors to remove previous tags.

        :param      object | <QObject>
                    event | <QEvent>

        :return     <bool> | consumed
        """
        import qshot.scratch
        return qshot.scratch.TagEventFFFFFFILTERr(self, object, event)
    """
        if event.type() == event.KeyPress:
            ## _dbgprnt(
                2, 'XMultiTagEdit.eventFilter.keyPress 1 %s %s'
                % (event.key(), event.key() in (Qt.Key_Tab, Qt.Key_Backtab))
            )
            if event.key() == Qt.Key_Backspace:
                self._log.debug('Qt.Key_Backspace')
                is_line_edit = isinstance(object, QLineEdit)
                removed_tags = False
                if not (is_line_edit and object.text()):
                    if self.count() > 1:
                        self.takeItem(self.count() - 2)
                        #object.setFocus()
                        removed_tags = True
                if removed_tags:
                    self.tagRemoved.emit('poop')
                    self.activateEditor()

            elif event.key() in (Qt.Key_Return, Qt.Key_Enter):
                self._log.debug('Qt.Key_Return, Qt.Key_Enter')
                ## _dbgprnt(1, 'XMultiTagEdit.eventFilter.keyPress 2 Qt.Key_Return/Key_Enter')
                self.finishEditing(object.text())
                ## _dbgprnt(3, 'XMultiTagEdit.eventFilter.keyPress 3, True')
                return True
##
            elif COPY_PASTE_TAGS:
                if ( event.key() == Qt.Key_A and \
                     event.modifiers() == Qt.ControlModifier ):
                    self._log.debug('keyPressEvent Control+A')
                    self.selectAll()
                    #event.accept()
                    return True

                elif ( event.key() == Qt.Key_C and \
                     event.modifiers() == Qt.ControlModifier ):
                    #self._log.debug('keyPressEvent Control+A')
                    self.copy()
                    #event.accept()
                    return True

##            elif event.key() in (Qt.Key_Tab, Qt.Key_Backtab):
##                self._log.debug('Qt.Key_Tab')
##                self.completer.complete()
##                self.finishEditing(object.text())
##                return True


        ## _dbgprnt(3, 'XMultiTagEdit.eventFilter.keyPress 4, False')
        return False
"""
    def finishEditing(self, tag):
        """
        Finishes editing the current item.
        """
        self._log.debug(tag)
        curr_item = self.currentItem()
        ## _dbgprnt(1, 'XMultiTagEdit.finishEditing - curr_item: %s' % curr_item)
        create_item = self.createItem()
        ## _dbgprnt(1, 'XMultiTagEdit.finishEditing - create_item: %s' % curr_item)
        self.closePersistentEditor(curr_item)
        ## _dbgprnt(1, 'XMultiTagEdit.finishEditing - closed create_item')

        if curr_item == create_item:
            for t in tag.split(','):
                if t:
                    self.addTag(t.strip())

        elif self.isTagValid(tag):
            if curr_item:
                ## _dbgprnt(1, 'XMultiTagEdit.finishEditing7 - set text on current item')
                curr_item.setText(tag)
            else:
                ## _dbgprnt(1, 'XMultiTagEdit.finishEditing7b - NO CURRENT ITEM')
                pass
        else:
            ## _dbgprnt(1, 'XMultiTagEdit.finishEditing8 - INVALID TAG')
            self.activateEditor()


    def activateEditor(self):
        # Activate editing of the create_item
        cr = self.createItem()
        #cr.setText('activateEditor')
        for row in range(self.count()):
            item = self.item(row)
##            print(item)

            if isinstance(item, XMultiTagCreateItem):
                #current_tags.append(item.text())
                index = self.model().index(row)
                self.edit(index)
                break


    def handleTagChange( self, item ):
        """
        Handles the tag change information for this widget.

        :param      item | <QListWidgetItem>
        """
        # :note PySide == operator not defined for QListWidgetItem.  In this
        #       in this case, we're just checking if the object is the exact
        #       same, so 'is' works just fine.
        self._log.debug('')
        create_item = self.createItem()
        if item is create_item:
            self.addTag(create_item.text())

        elif self.isTagValid(item.text()):
            item.setText(item.text())

    def hasTag( self, tag ):
        """
        Returns whether or not the inputed tag exists in this collection.

        :return     <bool>
        """
        self._log.debug('')
        return nativestring(tag) in self.tags()

    def highlightColor( self ):
        """
        Returns the highlight color for this edit.

        :return     <QColor>
        """
        return self._highlightColor

    def isEditable(self):
        """
        Returns whether or not the user can edit the items in the list by
        typing.

        :return     <bool>
        """
        return self._editable

    def isInsertAllowed( self ):
        """
        Returns the whether or not a user is able to insert new tags besides
        the ones in the options.

        :return     <bool>
        """
        self._log.debug('isInsertAllowed: %s' % self._insertAllowed)
        return self._insertAllowed

    def isTagValid( self, tag ):
        """
        Checks to see if the inputed tag is valid or not.

        :param      tag | <str>

        :return     <bool>
        """
        ## _dbgprnt(3, 'XMultiTagEdit.isTagValid: %s' % tag)
        if ( self._options is not None and \
             not nativestring(tag) in self._options \
             and not self.isInsertAllowed() ):
            self._log.debug('isTagValid(%s)=False' % tag)
            return False

        elif ( self.isUnique() and self.hasTag(tag) ):
            self._log.debug('isTagValid(%s)=False' % tag)
            return False

        ## _dbgprnt(4, 'XMultiTagEdit.isTagValid(%s)=True' % tag)
        return True

    def isUnique( self ):
        """
        Returns whether or not the tags for this edit should be unique.

        :return     <bool>
        """
        return self._unique

    def itemFromTag( self, tag ):
        """
        Returns the item assigned to the given tag.

        :param      tag | <str>

        :return     <XMultiTagItem> || None
        """
        ## _dbgprnt(1, 'XMultiTagEdit.itemFromTag(%s)' % tag)
        for row in range2(self.count() - 1):
            item = self.item(row)
            if ( item and item.text() == tag ):
                return item
        return None

    def itemsRemovable( self ):
        """
        Returns whether or not the items are able to be removed by the user.

        :return     <bool>
        """
        return self._itemsRemovable
    def __keyp():
        pass
    def keyPressEvent( self, event ):
        """
        Handles the Ctrl+C/Ctrl+V events for copy & paste.

        :param      event | <QKeyEvent>
        """

        ## _dbgprnt(1, 'XMultiTagEdit.keyPressEvent %s %s'
        ##         % (event.key(), event.key() in (Qt.Key_Tab, Qt.Key_Backtab)))
        if ( event.key() == Qt.Key_C and \
             event.modifiers() == Qt.ControlModifier ):
            self._log.debug('keyPressEvent Control+C')
            self.copy()
            event.accept()
            return

##        elif ( event.key() == Qt.Key_A and \
##             event.modifiers() == Qt.ControlModifier ):
##            self._log.debug('keyPressEvent Control+A')
##            self.selectAll()
##            event.accept()
##            return

        elif ( event.key() == Qt.Key_V and \
               event.modifiers() == Qt.ControlModifier ):
            self._log.debug('keyPressEvent Control+V')
            self.paste()
            event.accept()
            return

        elif ( event.key() == Qt.Key_Delete ):
            self._log.debug('keyPressEvent Qt.Key_Delete')
            indexes = map2(self.row, self.selectedItems())
            for index in reversed(sorted(indexes)):
                self.takeItem(index)

            event.accept()
            return

        elif event.key() == Qt.Key_Backspace:
            self._log.debug('keyPressEvent Qt.Key_Backspace')
            if self.count() > 1:
                self.takeItem(self.count() - 2)
                self.setFocus()

##        elif event.key() == Qt.Key_Tab:
##            self._log.debug('Qt.Key_Tab')
##            self.completer.complete()
##            self.finishEditing(object.text())
##            return True

        super(XMultiTagEdit, self).keyPressEvent(event)

    def mimeData( self, items ):
        """
        Creates the mime data for the different items.

        :param      items | [<QListWidgetItem>, ..]

        :return     <QMimeData>
        """
        ## _dbgprnt(1, 'XMultiTagEdit.mimeData')
        text = []
        for item in items:
            text.append(nativestring(item.text()))

        data = QMimeData()
        data.setText(','.join(text))
        return data

    def mousePressEvent( self, event ):
        """
        Make sure on a mouse release event that we have a current item.  If
        no item is current, then our edit item will become current.

        :param      event | <QMouseReleaseEvent>
        """
        ## _dbgprnt(1, 'XMultiTagEdit.mousePressEvent 0')
        item = self.itemAt(event.pos())

        # set the tag creation item as active
        if item is None:
            ## _dbgprnt(1, 'XMultiTagEdit.mousePressEvent 1')
            create_item = self.createItem()
            if create_item:
                ## _dbgprnt(1, 'XMultiTagEdit.mousePressEvent 2')
                self.setCurrentItem(create_item)
                # Bug in original code - sometimes create_item is
                # inValid, in which case `editItem()` will just ## _dbgprnt, but not raise any errors
                ## _dbgprnt(1, 'XMultiTagEdit.mousePressEvent 3')
                self.editItem(create_item)
                ## _dbgprnt(1, 'XMultiTagEdit.mousePressEvent 4')

        # check to see if we're removing a tag
        else:
            rect = self.visualItemRect(item)
            if ( rect.right() - 14 < event.pos().x()  )\
               or (rect.right() > self.width()-8\
                   and (self.width()-8 - X_OFFSET_RIGHT) < event.pos().x()):
                # make sure the item is allowed to be removed via the widget
                if ( self.itemsRemovable() ):
                    self.takeItem(self.row(item))

                # emit the removed signal
                if ( not self.signalsBlocked() ):
                    self.tagRemoved.emit(item.text())

                event.ignore()
                return

        ## _dbgprnt(1, 'XMultiTagEdit.mousePressEvent 5')
        super(XMultiTagEdit, self).mousePressEvent(event)
        ## _dbgprnt(1, 'XMultiTagEdit.mousePressEvent 6')

    def options( self ):
        """
        Returns the list of options that are valid for this tag edit.

        :return     [<str>, ..]
        """
        if self._options is None:
            return []
        return self._options

    def paste( self ):
        """
        Pastes text from the clipboard.
        """
        self._log.debug('')
        text = nativestring(QApplication.clipboard().text())
        for tag in text.split(','):
            tag = tag.strip()
            if ( self.isTagValid(tag) ):
                self.addTag(tag)

    def resizeEvent(self, event):
        """
        Overloads the resize event to control if we are still editing.

        If we are resizing, then we are no longer editing.
        """
        ## _dbgprnt(3, 'XMultiTagEdit.resizeEvent 1')
        curr_item = self.currentItem()
        self.closePersistentEditor(curr_item)
        ## _dbgprnt(3, 'XMultiTagEdit.resizeEvent 2')

        super(XMultiTagEdit, self).resizeEvent(event)

    def setCompleter( self, completer ):
        """
        Sets the text completer for this tag widget to the inputed completer.

        :param      completer | <QCompleter>
        """
        self._log.debug('')
        ## _dbgprnt(1, 'XMultiTagEdit.setCompleter 1')
        if ( self._completer == completer ):
            return
        elif ( self._completer ):
            self._completer.activated.disconnect(self.finishEditing)
            ## _dbgprnt(1, 'XMultiTagEdit.setCompleter 1b')

        self._completer = completer

        if ( completer ):
            ## _dbgprnt(1, 'XMultiTagEdit.setCompleter 2')
            completer.activated.connect(self.finishEditing)
            ## _dbgprnt(1, 'XMultiTagEdit.setCompleter 3')

    def setEditable(self, state):
        """
        Sets whether or not the user can edit the items in the list by
        typing.

        :param     state | <bool>
        """
        self._log.debug('')
        self._editable = state
        if state:
            self.setEditTriggers(self.AllEditTriggers)
        else:
            self.setEditTriggers(self.NoEditTriggers)

    def setInsertAllowed( self, state ):
        """
        Sets whether or not the insertion is allowed for tags not defined in
        the options.

        :param      state | <bool>
        """
        ## _dbgprnt(1, 'XMultiTagEdit.setInsertAllowed(%s)'%state)
        self._insertAllowed = state

    def setItemsRemovable( self, state ):
        """
        Sets whether or not the items should be allowed to be removed by the
        user.

        :param      state | <bool>
        """
        ## _dbgprnt(1, 'XMultiTagEdit.setItemsRemovable(%s)'%state)
        self._itemsRemovable = state

    def setOptions( self, options ):
        """
        Sets the tag option list for this widget.  If used, tags need to be
        found within the list of options when added.

        :param      options | [<str>, ..]
        """
        self._options = map2(str, options)

        if ( options ):
            completer = QCompleter(options, self)
            completer.setCompletionMode(QCompleter.InlineCompletion)
            self.setCompleter(completer)
        else:
            self.setCompleter(None)

    def setTags( self, tags ):
        """
        Sets the tags assigned to this item to the inputed list of tags.

        :param      tags | [<str>, ..]
        """
        ## _dbgprnt(1, 'XMultiTagEdit.setTags(%s)'%tags)
        self.setUpdatesEnabled(False)
        self.blockSignals(True)

        self.clear()
        for tag in tags:
            self.addItem(XMultiTagItem(tag, self))

        self.blockSignals(False)
        self.setUpdatesEnabled(True)

    def setUnique( self, state ):
        """
        Sets whether or not the tags on this edit should be unique.

        :param      state | <bool>
        """
        self._unique = state

    def setViewMode( self, viewMode ):
        """
        Sets the view mode for this widget to the inputed mode.

        :param      viewMode | <QListWidget.ViewMode>
        """
        ddrop_mode = self.dragDropMode()
        super(XMultiTagEdit, self).setViewMode(viewMode)
        self.setDragDropMode(ddrop_mode)

    def tagColor( self ):
        """
        Returns the color used for the tags of this edit.

        :return     <QColor>
        """
        return self._tagColor

    def tagItems( self ):
        """
        Returns a list of all the tag items assigned to this widget.

        :return     [<XMultiTagItem>, ..]
        """
        return [self.item(row) for row in range2(self.count() - 1)]

    def tags( self ):
        """
        Returns a list of all the tags assigned to this widget.

        :return     [<str>, ..]
        """
        item  = self.item(self.count() - 1)
        count = self.count()
        if ( item is self._createItem ):
            count -= 1

        return [
            self.item(row).text() for row in range(count) if self.item(row).text()
        ]

    def takeTag( self, tag ):
        """
        Removes the inputed tag from the system.

        :param      tag | <str>

        :return     <XMultiTagItem> || None
        """
        for row in range2(self.count() - 1):
            item = self.item(row)
            if ( item and item.text() == tag ):
                self.takeItem(row)
                if ( not self.signalsBlocked() ):
                    self.tagRemoved.emit(tag)
                return item
        return None

    x_editable       = Property(bool, isEditable, setEditable)
    x_unique         = Property(bool, isUnique, setUnique)
    x_insertAllowed  = Property(bool, isInsertAllowed, setInsertAllowed)
    x_itemsRemovable = Property(bool, itemsRemovable, setItemsRemovable)

__designer_plugins__ = [XMultiTagEdit]


if __name__=='__main__':
    from qshot.qt import QtGui
    from qshot.lib.debug import ANIMALS
    from qshot.qt.style import applyStyle
    qapp = QtGui.QApplication([])
    widget = XMultiTagEdit(None)
    widget.setTags(['kangaroo','kid','kitten','koala'])
    widget.setCompleter(QtGui.QCompleter(ANIMALS, widget))
    applyStyle()
    widget.show()
    qapp.exec_()

    # aardvark,alligator,anteater,antelope