""" Defines a multi-taggable widget object, like a magnet board. """
from __future__ import print_function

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
COPY_PASTE_TAGS = False

LOGGING = True
from qshot import loggers

nativestring = unicode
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
def _dbgprnt(msg):
    if _DEBUG_PRINTING:
        print(msg)


#------------------------------------------------------------------------------

class XMultiTagItem(QListWidgetItem):
    def __eq__(self, other):
        return id(self) == id(other)

    def __init__( self, text, parent ):
        print('XMultiTagDelegate.__init__ parent: %s/%s'
              % (parent.objectName(), parent.objectName()))
        super(XMultiTagItem, self).__init__(text)
        self._parent = parent
        try:
            self._globalConfig = parent.topLevelWidget().config_global
        except:
            self._globalConfig = None
        print('XMultiTagItem.__init__ 2')

        # set default properties
        self.setText(text)
        self.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.setFlags(self.flags() | Qt.ItemIsEditable)

        palette = parent.palette()
        self.setForeground(palette.color(palette.ButtonText))
        print('XMultiTagItem.__init__ 3')

    def setText( self, text ):
        """
        Sets the text for this item and resizes it to fit the text and the
        remove button.

        :param      text | <str>
        """
        super(XMultiTagItem, self).setText(text)
        print("XMultiTagItem.setText('%s')" % text)
        font = self.font()
        # cheap hack to compensate for global fontSize. Doesnt work too well
        if self._globalConfig and getattr(self._globalConfig, 'fontSize', None):
            fontSize = self._globalConfig.fontSize
            font.setPointSize(int(fontSize))

        metrics = QFontMetrics(font)

        hint = QSize(metrics.width(text) + SIZEHINT, 18)
        print('XMultiTagItem.setText 2')
        self.setSizeHint(hint)
        print('XMultiTagItem.setText 2')

#------------------------------------------------------------------------------

class XMultiTagCreateItem(QListWidgetItem):
    """An empty QListWidgetItem for typing into. instanced by XMultiTagEdit.createItem()"""
    _log = loggers.getLogger('XMultiTagCreateItem')
    def __eq__(self, other):
        return id(self) == id(other)

    def __init__( self, parent ):
        super(XMultiTagCreateItem, self).__init__(parent)
        self._log.info('')
        print('XMultiTagCreateItem.__init__ 1 (empty QListWidgetItem for typing into)')
        print('XMultiTagCreateItem parent: %s/%s' % (parent, parent.objectName()))

        self.setFlags( Qt.ItemIsEnabled | Qt.ItemIsEditable )
        print('XMultiTagCreateItem.__init__ 2')

        self.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.setSizeHint(QSize(50, 18)) # size of lineEdit when writing new tag
        print('XMultiTagCreateItem.__init__ 3')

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
        print('XMultiTagDelegate.createEditor 1 - QLineEdit, parent: %s/%s'
              % (parent.objectName(), parent.objectName()))
        # parent passed here is qt_scrollarea_viewport
        # multi_tag/self.parent() is TagEditor4 listWIdget
        # changing parenting didnt solve crashing
        ##edit = QLineEdit(multi_tag)
        edit = QLineEdit(parent)
        print('XMultiTagDelegate.createEditor 2')
        edit.setFrame(False)
        print('XMultiTagDelegate.createEditor 3')
        edit.setCompleter(multi_tag.completer())
        print('XMultiTagDelegate.createEditor 4')
        edit.installEventFilter(multi_tag)
        print('XMultiTagDelegate.createEditor 5')
        return edit
# FixMe: I dont think changing the text in the actual QLineEdit itself has any effect.
##        edit.textChanged.connect(self.lineEdit_textChanged)
##        edit.textEdited.connect(self.line_textEdited)
##
##        return edit
##
##    def lineEdit_textChanged(self, *args):
##        print 'textChanged', args[0]
##
##    def line_textEdited(self, *args):
##        print 'textEdited', args[0]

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
        print('XMultiTagCreateItem.setModelData 2')
        super(XMultiTagDelegate, self).setModelData(editor, model, index)

        print('XMultiTagCreateItem.setModelData 2')
        multi_tag = self.parent()#projexui.ancestor(editor, XMultiTagEdit)
        print('XMultiTagCreateItem.setModelData 3')
        multi_tag.setFocus()
        print('XMultiTagCreateItem.setModelData 4')

#------------------------------------------------------------------------------

class XMultiTagEdit(XListWidget):
    tagCreated = Signal(str)
    tagRemoved = Signal(str)
    _log = loggers.getLogger('XMultiTagEdit')

    def __init__( self, parent = None ):
        print('XMultiTagEdit.init 1')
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
        print('XMultiTagEdit.init 2')
        self.setItemDelegate(XMultiTagDelegate(self))
        print('XMultiTagEdit.init 3')
        self.setMinimumHeight(28)
        print('XMultiTagEdit.init 4')
        self.setMouseTracking(True)
        print('XMultiTagEdit.init 5')
        self.setMovement(XListWidget.Static)
        print('XMultiTagEdit.init 6')
        self.setResizeMode(XListWidget.Adjust)
        print('XMultiTagEdit.init 7')
        self.setDragDropMode(XListWidget.DragOnly) # handling drops internally
        print('XMultiTagEdit.init 8')
        self.setViewMode(XListWidget.IconMode)
        print('XMultiTagEdit.init 9')
        self.setEditTriggers(XListWidget.DoubleClicked | \
                             XListWidget.SelectedClicked | \
                             XListWidget.AnyKeyPressed )
        print('XMultiTagEdit.init 10')
        self.setSpacing(3)
        print('XMultiTagEdit.init 11')
        self.setAcceptDrops(True)
        print('XMultiTagEdit.init 2')
        self.clear('init')
        print('XMultiTagEdit.init 13')

##      self.setTabKeyNavigation(False)
##        self.setFocusPolicy(Qt.NoFocus)
        self.setSelectionMode(QtGui.QTreeWidget.ExtendedSelection)
        print('XMultiTagEdit.init 14')



        # track changes to items
        self.itemChanged.connect(self.handleTagChange)
        print('XMultiTagEdit.init 15')

    @Slot(str)
    def addTag( self, tag ):
        """
        Adds a new tag to the edit.

        :param      tag | <str>

        :return     <bool>
        """
        print('XMultiTagEdit.addTag 1')
        self._log.debug(tag)
        if ( not (tag and self.isTagValid(tag)) ):
            return False

        self.blockSignals(True)
        print('XMultiTagEdit.addTag 2')
        create_item = self.createItem()
        print('XMultiTagEdit.addTag 3')
        if create_item:
            self.insertItem(self.row(create_item), XMultiTagItem(tag, self))
            print('XMultiTagEdit.addTag 4')
            create_item.setText('')
        else:
            print('XMultiTagEdit.addTag 5')
            self.addItem(XMultiTagItem(tag, self))
        self.blockSignals(False)

        print('XMultiTagEdit.addTag 6')
        if ( not self.signalsBlocked() ):
            self.tagCreated.emit(tag)
        print('XMultiTagEdit.addTag 7')

        return False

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
        print('XMultiTagEdit.clear 1 (%s)' % called_by)
        self._log.debug('clear - called by %s' % called_by)
        blocked = self.signalsBlocked()
        if blockSignals:
            self.blockSignals(True)
        print('XMultiTagEdit.clear 2')
        super(XMultiTagEdit, self).clear()
        print('XMultiTagEdit.clear 3')
        self._createItem = None
        self.blockSignals(blocked)

    def completer( self ):
        """
        Returns the completer instance linked with this edit.

        :return     <QCompleter> || None
        """
        print('XMultiTagEdit.completer')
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

        print('XMultiTagEdit.createItem 2', str(self._createItem).split(' ')[-1])
        if self._createItem is None:
            self.blockSignals(True)

            self._createItem = XMultiTagCreateItem(self)
            print('XMultiTagEdit.createItem 3:',str(self._createItem).split(' ')[-1])

            self.addItem(self._createItem)
            print('XMultiTagEdit.createItem 4')

            self.blockSignals(False)

        print('XMultiTagEdit.createItem 5')
        return self._createItem

    def dragEnterEvent( self, event ):
        """
        Handles the drag enter event.

        :param      event | <QDragEvent>
        """
        self._log.debug('')
        print('XMultiTagEdit.dragEnterEvent')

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
        print('XMultiTagEdit.dragMoveEvent')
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
        print('XMultiTagEdit.dropEvent')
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
        if event.type() == event.KeyPress:
            print('XMultiTagEdit.eventFilter.keyPress 1',
                  event.key(), event.key() in (Qt.Key_Tab, Qt.Key_Backtab))
            if event.key() == Qt.Key_Backspace:
                self._log.debug('Qt.Key_Backspace')
                is_line_edit = isinstance(object, QLineEdit)
                if not (is_line_edit and object.text()):
                    if self.count() > 1:
                        self.takeItem(self.count() - 2)
                        object.setFocus()

            elif event.key() in (Qt.Key_Return, Qt.Key_Enter):
                self._log.debug('Qt.Key_Return, Qt.Key_Enter')
                print('XMultiTagEdit.eventFilter.keyPress 2 Qt.Key_Return/Key_Enter')
                self.finishEditing(object.text())
                print('XMultiTagEdit.eventFilter.keyPress 3, True')
                return True

##            elif event.key() in (Qt.Key_Tab, Qt.Key_Backtab):
##                self._log.debug('Qt.Key_Tab')
##                self.completer.complete()
##                self.finishEditing(object.text())
##                return True
##
##            elif COPY_PASTE_TAGS:
##                if ( event.key() == Qt.Key_A and \
##                     event.modifiers() == Qt.ControlModifier ):
##                    self._log.debug('keyPressEvent Control+A')
##                    self.selectAll()
##                    #event.accept()
##                    return True
##
##                elif ( event.key() == Qt.Key_C and \
##                     event.modifiers() == Qt.ControlModifier ):
##                    #self._log.debug('keyPressEvent Control+A')
##                    self.copy()
##                    #event.accept()
##                    return True


        print('XMultiTagEdit.eventFilter.keyPress 4, False')
        return False

    def finishEditing(self, tag):
        """
        Finishes editing the current item.
        """
        self._log.debug(tag)
        print("XMultiTagEdit.finishEditing '%s'" % tag)
        curr_item = self.currentItem()
        print('XMultiTagEdit.finishEditing 2')
        create_item = self.createItem()
        print('XMultiTagEdit.finishEditing 3')
        self.closePersistentEditor(curr_item)
        print('XMultiTagEdit.finishEditing 4')

        if curr_item == create_item:
            print('XMultiTagEdit.finishEditing 5')
            self.addTag(tag)
            print('XMultiTagEdit.finishEditing 6')

        elif self.isTagValid(tag):
            print('XMultiTagEdit.finishEditing7')
            curr_item.setText(tag)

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
        print('XMultiTagEdit.isTagValid: %s' % tag)
        if ( self._options is not None and \
             not nativestring(tag) in self._options \
             and not self.isInsertAllowed() ):
            self._log.debug('isTagValid(%s)=False' % tag)
            return False

        elif ( self.isUnique() and self.hasTag(tag) ):
            self._log.debug('isTagValid(%s)=False' % tag)
            return False

        print('XMultiTagEdit.isTagValid(%s)=True' % tag)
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
        print('XMultiTagEdit.itemFromTag(%s)' % tag)
        for row in range(self.count() - 1):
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

        print('XMultiTagEdit.keyPressEvent', event.key(),
              event.key() in (Qt.Key_Tab, Qt.Key_Backtab))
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
            indexes = map(self.row, self.selectedItems())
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
        print('XMultiTagEdit.mimeData')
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
        print('XMultiTagEdit.mousePressEvent 0')
        item = self.itemAt(event.pos())

        # set the tag creation item as active
        if item is None:
            print('XMultiTagEdit.mousePressEvent 1')
            create_item = self.createItem()
            if create_item:
                print('XMultiTagEdit.mousePressEvent 2')
                self.setCurrentItem(create_item)
                # Bug in original code - sometimes create_item is
                # inValid, in which case `editItem()` will just print, but not raise any errors
                print('XMultiTagEdit.mousePressEvent 3')
                self.editItem(create_item)
                print('XMultiTagEdit.mousePressEvent 4')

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

        print('XMultiTagEdit.mousePressEvent 5')
        super(XMultiTagEdit, self).mousePressEvent(event)
        print('XMultiTagEdit.mousePressEvent 6')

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
        print('XMultiTagEdit.resizeEvent 1')
        curr_item = self.currentItem()
        self.closePersistentEditor(curr_item)
        print('XMultiTagEdit.resizeEvent 2')

        super(XMultiTagEdit, self).resizeEvent(event)

    def setCompleter( self, completer ):
        """
        Sets the text completer for this tag widget to the inputed completer.

        :param      completer | <QCompleter>
        """
        self._log.debug('')
        print('XMultiTagEdit.setCompleter 1')
        if ( self._completer == completer ):
            return
        elif ( self._completer ):
            self._completer.activated.disconnect(self.finishEditing)
            print('XMultiTagEdit.setCompleter 1b')

        self._completer = completer

        if ( completer ):
            print('XMultiTagEdit.setCompleter 2')
            completer.activated.connect(self.finishEditing)
            print('XMultiTagEdit.setCompleter 3')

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
        print('XMultiTagEdit.setInsertAllowed(%s)'%state)
        self._insertAllowed = state

    def setItemsRemovable( self, state ):
        """
        Sets whether or not the items should be allowed to be removed by the
        user.

        :param      state | <bool>
        """
        print('XMultiTagEdit.setItemsRemovable(%s)'%state)
        self._itemsRemovable = state

    def setOptions( self, options ):
        """
        Sets the tag option list for this widget.  If used, tags need to be
        found within the list of options when added.

        :param      options | [<str>, ..]
        """
        self._options = map(str, options)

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
        print('XMultiTagEdit.setTags(%s)'%tags)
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
        return [self.item(row) for row in range(self.count() - 1)]

    def tags( self ):
        """
        Returns a list of all the tags assigned to this widget.

        :return     [<str>, ..]
        """
        item  = self.item(self.count() - 1)
        count = self.count()
        if ( item is self._createItem ):
            count -= 1

        return [nativestring(self.item(row).text()) for row in range(count)]

    def takeTag( self, tag ):
        """
        Removes the inputed tag from the system.

        :param      tag | <str>

        :return     <XMultiTagItem> || None
        """
        for row in range(self.count() - 1):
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

TAGS = '''aardvark alligator anteater antelope ape armadillo ass
badger bat bear bear beaver bighorn bison boar buffalo bull bunny burro camel
canary cat chameleon chamois cheetah chimpanzee chinchilla chipmunk cow
coyote crocodile crow deer dingo doe dog donkey dromedary duckbill
elephant elk fawn ferret finch fish fox frog gazelle giraffe gnu goat
gopher gorilla grizzly@bear ground@hog guanaco guinea@pig hamster hare
hedgehog hippopotamus hog horse hyena ibex iguana impala jackal jaguar
jerboa kangaroo kid kitten koala koodoo lamb lemur leopard lion lizard
llama lovebird lynx mandrill mare mink mole mongoose monkey moose
mountain@goat mouse mule musk@deer musk@ox muskrat mustang mynah@bird
newt ocelot opossum orangutan otter ox panda panther parakeet parrot
peccary pig platypus polar pony porcupine porpoise prairie@dog puma
puppy rabbit raccoon ram rat reindeer reptile rhinoceros salamander seal
sheep silver@fox skunk sloth snake springbok squirrel stallion steer
tapir tiger toad turtle walrus warthog waterbuck weasel whale wildcat
wolf wolverine wombat woodchuck'''
TAGS = TAGS.replace('\n', ' ').split(' ')
TAGS = sorted([w.strip().replace('@',' ') for w in TAGS if w], key=str.lower)

ASSETS = ('accordion,apple,apple_2,apple_3,apple_cake,apple_cake_box,apple_cake_box_closed,apple_eaten,apple_tree,'
'apple_tree_B,apple_tree_C,apple_tree_cut,apple_tree_stump,apples_for_wheelbarrow,barn_int,basket_w_eggs,'
'beach_ball,bedroom,bernt,bib,binoculars,birch,birch_tree_A,birch_tree_B,birch_tree_C,birch_tree_D,'
'birch_tree_E,bucket_B,bucket_C,bucket_D,bucket_of_shit,buckets,bus,bush,butter_churn,cake_funny_w_snot,'
'cake_tin,canvas_on_easel,car1,cardboard_box,carousel,chickolina,city_street,crates_apples,crates_apples_2,'
'crates_apples_3,crates_apples_4,dancing_stars,dough_for_bowl,dough_for_rolling,egg_cup,eggs,eggs_broken,'
'eyes,farm_trailer,fence_parts,flower_baernt,flowers,fobetron,gaute,grain_silo_int,grass_01,grass_02,'
'grindstone,guitar,hammer,handbag_klara,handbag_pauline,hardanger_fiddle,hayrake,hedge_clippers,'
'hessian_sack_w_straw,judges_silhouette,kari,kitchen,klara,kutoppen,kutoppen_background,kutoppen_bushes,'
'ladder,lamp_shade,letter_w_envelope,lipstick,livingroom,magazine,magic_wand,makeup_bag_kari,makeup_mirror,'
'mat_yoga,milk_churn,milk_ramp,milkeshake_star,milkshake_cup_w_lid,mixing_bowl,mosk,mousetrap,nails,pamphlets,'
'pauline,photo_klara,photo_moskband,pickaxe,picnic_table,pine_tree,pine_tree_01,pine_tree_02,pine_tree_03,'
'pine_tree_12,pitchfork,pliers,pots_and_pans,radio_livingroom,raspberries_for_buckets,raspberries_for_top_hat,'
'raspberry_bush,raspberry_cake,raspberry_cake_box_broken,raspberry_cake_smashed_w_pieces,raspberry_eaten_rosa,'
'raspberryA,raspberryB,rock_extra_large_01,rock_extra_large_02,rock_extra_large_03,rock_extra_large_04,'
'rock_extra_large_05,rock_large_rocks_01,rock_large_rocks_02,rock_large_rocks_03,rock_large_rocks_04,'
'rock_large_rocks_05,rock_small_rocks_01,rock_small_rocks_02,rock_small_rocks_03,rock_small_rocks_04,'
'rock_small_rocks_05,rocks,rolling_pin,rope_around_klara,rope_coil,rope_knot_shitbucket,rope_lassoo,'
'rope_special,rosa,rosa_stone,ruler,saw,scissors,scrapbook,screwdriver,scythe,segway,seter,shakebar,'
'shakebar_barn_int,sheep_droppings,shovel,shrubbery_genericA,shrubbery_genericB,shrubbery_genericC,sickle,'
'Skies,skies_in_formation,spanner,stage_int,start_cable,straw_paper,straw_wheat,straws_from_fobetron,'
'suitcases,sunglasses,teacup_w_saucer,telephone,tin_can_w_nails,tin_cans,toolbox,top_hat,torch,traktor,'
'travel_bg,tweezers,wheat_A,wheat_B,wheat_C,wheat_D,wheat_E,wheat_F,wheat_G,wheat_H,wheat_I,wheat_J,'
'wheat_wet_grain_silo,wheelbarrow,wooden_crate,wooden_spoon_baking,zebragutten,zebrajenta')

if __name__=='__main__':
    from qshot.qt import QtGui
    qapp = QtGui.QApplication([])
    widget = XMultiTagEdit(None)
    widget.setTags(['kangaroo','kid','kitten','koala'])
    widget.setCompleter(QtGui.QCompleter(TAGS, widget))
    widget.show()
    qapp.exec_()

    # aardvark,alligator,anteater,antelope