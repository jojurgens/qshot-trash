"""
The original XTreeWidget class contains an insane amount of methods that
makes navigating it quite difficult. So we've dumped a lot methods off
into this separate module. This includes some 30 setter and getter methods that
simply change private properties on the class and nothing else - as well
as methods for exporting data to XML and saving/restoring state using
XML (not terribly useful, but we might refactor some of that
functionality in the future)
"""

from __future__ import print_function
##from qshot.qsix import basestring

# define authorship information
__authors__         = ['Eric Hulser']
__author__          = ','.join(__authors__)
__credits__         = []
__copyright__       = 'Copyright (c) 2011, Projex Software'
__license__         = 'LGPL'

# maintanence information
__maintainer__      = 'Projex Software'
__email__           = 'team@projexsoftware.com'

#------------------------------------------------------------------------------

##import datetime
import os
import re
import weakref

from qshot.qt.projexui._qt_hack import (QtGui, QtCore, Qt,
                                        Signal, Slot, Property,
                                        wrapVariant, unwrapVariant)
##from xml.etree import ElementTree


##from qshot.qt.projexui.projex.enum import enum
##import qshot.qt.projexui.projex.text as projex_text
from qshot.qt.projexui.projex.text import nativestring

##from qshot.qt.projexui import resources

from qshot.qt.projexui.xexporter import XExporter
##from qshot.qt.projexui.widgets.xpopupwidget import XPopupWidget
from qshot.qt.projexui.xpainter import XPainter

##from xtreewidgetdelegate import XTreeWidgetDelegate
##from xtreewidgetitem import XTreeWidgetItem
##from xloaderitem import XLoaderItem

##COLUMN_FILTER_EXPR = re.compile('((\w+):([\w,\*]+|"[^"]+"?))')
##
##ARROW_STYLESHEET = """
##QTreeView::branch,
##QTreeView::branch:has-siblings:!adjoins-item,
##QTreeView::branch:has-siblings:adjoins-item {
##    image: none;
##}
##QTreeView::branch:closed:has-children {
##    image: url("%s");
##}
##QTreeView::branch:open:has-children {
##    image: url("%s");
##}
##"""



class SettersAndGettersMixin(object):
    def defaultItemHeight(self):
        """
        Returns the default item height for this instance.

        :return     <int>
        """
        return self._defaultItemHeight
    def dragMultiPixmap( self ):
        """
        Returns the pixmap used to show multiple items dragged.

        :return     <QtGui.QPixmap>
        """
        return self._dragMultiPixmap
    def dragSinglePixmap( self ):
        """
        Returns the pixmap used to show single items dragged.

        :return     <QtGui.QPixmap>
        """
        return self._dragSinglePixmap

    def isColumnEditingEnabled(self, column):
        """
        Sets whether or not the given column for this item should be editable.

        :param      column | <int>

        :return     <bool>
        """
        return self._columnEditing.get(column, True)

    def isResizeToContentsInteractive(self):
        return self._resizeToContentsInteractive

    def filteredColumns( self ):
        """
        Returns the columns that are used for filtering for this tree.

        :return     [<int>, ..]
        """
        return self._filteredColumns

    def headerMenu(self):
        """
        Returns the menu to be displayed for this tree's header menu request.

        :return     <QtGui.QMenu> || None
        """
        return self._headerMenu

    def headerMenuColumn(self):
        """
        Returns the index of the column that is being edited for the header
        menu.

        :return     <int>
        """
        return self._headerIndex

    def hint( self ):
        """
        Returns the hint that will be rendered for this tree if there are no
        items defined.

        :return     <str>
        """
        return self._hint

    def hintColor( self ):
        """
        Returns the color used for the hint rendering.

        :return     <QtGui.QColor>
        """
        return self._hintColor

    def hoverBackground( self ):
        """
        Returns the default hover background for this tree widget.

        :return     <QtGui.QBrush> || None
        """
        return self._hoverBackground

    def hoverForeground( self ):
        """
        Returns the default hover foreground for this tree widget.

        :return     <QtGui.QBrush> || None
        """
        return self._hoverForeground

    def hoverMode( self ):
        """
        Returns the hover mode for this tree widget.

        :return     <XTreeWidget.HoverMode>
        """
        return self._hoverMode

    def hoveredColumn( self ):
        """
        Returns the currently hovered column.  -1 will be returned if no
        column is hovered.

        :return     <int>
        """
        return self._hoveredColumn

    def hoveredItem(self):
        """
        Returns the currently hovered item.
        """
    def isArrowStyle( self ):
        """
        Returns whether or not the stylesheet is using arrows to group.

        :return     <bool>
        """
        return self._arrowStyle

    def isEditable( self ):
        """
        Returns whether or not this tree widget is editable or not.

        :return     <bool>
        """
        return self._editable
    def maximumFilterLevel( self ):
        """
        Returns the maximum level from which the filtering of this tree's \
        items should finish.

        :return     <int> || None
        """
        return self._maximumFilterLevel
    def setColumnEditingEnabled(self, column, state=True):
        """
        Sets whether or not the given column for this item should be editable.

        :param      column | <int>
                    state  | <bool>
        """
        self._columnEditing[column] = state

    def setDefaultItemHeight(self, height):
        """
        Sets the default item height for this instance.

        :param      height | <int>
        """
        self._defaultItemHeight = height

    def setDragMultiPixmap( self, pixmap ):
        """
        Returns the pixmap used to show multiple items dragged.

        :param      pixmap | <QtGui.QPixmap>
        """
        self._dragMultiPixmap = pixmap

    def setDragSinglePixmap( self, pixmap ):
        """
        Returns the pixmap used to show single items dragged.

        :param     pixmap | <QtGui.QPixmap>
        """
        self._dragSinglePixmap = pixmap

    def setFilteredColumns( self, columns ):
        """
        Sets the columns that will be used for filtering of this tree's items.

        :param      columns | [<int>, ..]
        """
        self._filteredColumns = columns

    def setHeaderMenu(self, menu):
        """
        Sets the menu to be displayed for this tree's header menu request.

        :return     menu | <QtGui.QMenu> || None
        """
        self._headerMenu = menu

    def setHoverBackground( self, brush ):
        """
        Sets the default hover background for this tree widget.

        :param      brush | <QtGui.QBrush> || None
        """
        self._hoverBackground = QtGui.QBrush(brush)

    def setHoverForeground( self, brush ):
        """
        Sets the default hover foreground for this tree widget.

        :param      brush | <QtGui.QBrush> || None
        """
        self._hoverForeground = QtGui.QBrush(brush)

    def setHoverMode( self, mode ):
        """
        Sets the hover mode for this tree widget.

        :param      mode | <XTreeWidget.HoverMode>
        """
        self._hoverMode = mode

    def setHint( self, hint ):
        """
        Sets the hint text that will be rendered when no items are present.

        :param      hint | <str>
        """
        self._hint = hint

    def setHintColor( self, color ):
        """
        Sets the color used for the hint rendering.

        :param      color | <QtGui.QColor>
        """
        self._hintColor = color

    def setUseDragPixmaps( self, state ):
        """
        Returns whether or not to use the drag pixmaps when dragging.

        :param     state | <bool>
        """
        self._useDragPixmaps = state

    def setUsePopupToolTip( self, state ):
        """
        Sets whether or not the XPopupWidget should be used when displaying
        a tool tip vs. the standard tooltip.

        :param      state | <bool>
        """
        self._usePopupToolTip = state

    def usePopupToolTip( self ):
        """
        Returns whether or not the tooltips should be the standard one or
        the XPopupWidget.

        :return     <bool>
        """
        return self._usePopupToolTip


class ExporterMixin(object):


    def export(self, filename, exporter=None):
        """
        Exports the data from this tree to the given filename.

        :param      filename | <str>
        """
        filename = nativestring(filename)
        if exporter is None:
            ext = os.path.splitext(filename)[1]
            exporter = self.exporter(ext)

        if exporter:
            return exporter.exportTree(self, filename)
        else:
            return False

    def exporter(self, ext):
        """
        Returns the exporter for this tree for the given extension.

        :param      ext | <str>
        """
        return self._exporters.get(nativestring(ext))

    def exporters(self):
        """
        Returns a list of exporters associated with this tree widget.

        :return     [<projexui.xexporter.XExporter>, ..]
        """
        return self._exporters.values()

    def exportAs(self, action):
        """
        Prompts the user to export the information for this tree based on the
        available exporters.
        """
        plugin = self.exporter(unwrapVariant(action.data()))
        if not plugin:
            return False

        ftypes = '{0} (*{1});;All Files (*.*)'.format(plugin.name(),
                                                      plugin.filetype())
        filename = QtGui.QFileDialog.getSaveFileName(self.window(),
                                                     'Export Data',
                                                     '',
                                                     ftypes)

        if type(filename) == tuple:
            filename = filename[0]

        if filename:
            return self.export(nativestring(filename), exporter=plugin)
        return False

class SaveRestoreMixin(object):

    def restoreXml(self, xml):
        """
        Restores properties for this tree widget from the inputed XML.

        :param      xml | <xml.etree.ElementTree.Element>

        :return     <bool> success
        """
        if xml is None:
            return False

        self.setUpdatesEnabled(False)
        self.blockSignals(True)

        # restore column data
        header = self.header()
        xcolumns = xml.find('columns')
        if xcolumns is not None:
            for xcolumn in xcolumns:
                name   = xcolumn.get('name')
                index  = self.column(name)
                vindex = int(xcolumn.get('visualIndex', index))
                currvi = header.visualIndex(index)

                # restore from name
                if index == -1:
                    continue

                if currvi != vindex:
                    header.moveSection(currvi, vindex)

                self.setColumnHidden(index, xcolumn.get('hidden') == 'True')

                if not self.isColumnHidden(index):
                    width  = int(xcolumn.get('width', self.columnWidth(index)))
                    self.setColumnWidth(index, width)

        # restore order data
        headerState = xml.get('headerState')
        if headerState is not None:
            state = QtCore.QByteArray.fromBase64(str(headerState))
            self.header().restoreState(state)

        sortColumn = int(xml.get('sortColumn', 0))
        sortingEnabled = xml.get('sortingEnabled') == 'True'
        sortOrder = QtCore.Qt.SortOrder(int(xml.get('sortOrder', 0)))

        if sortingEnabled:
            self.setSortingEnabled(sortingEnabled)
            self.sortByColumn(sortColumn, sortOrder)

        self.setUpdatesEnabled(True)
        self.blockSignals(False)

        return True

    def restoreSettings(self, settings):
        """
        Restores properties for this tree widget from the inputed XML.

        :param      xml | <xml.etree.ElementTree.Element>

        :return     <bool> success
        """
        self.setUpdatesEnabled(False)
        self.blockSignals(True)

        # restore order data
        headerState = unwrapVariant(settings.value('headerState'))
        if headerState is not None:
            state = QtCore.QByteArray.fromBase64(str(headerState))
            self.header().restoreState(state)

        sortingEnabled = unwrapVariant(settings.value('sortingEnabled'))
        if sortingEnabled:
            sortColumn = unwrapVariant(settings.value('sortColumn', 0))
            sortOrder = QtCore.Qt.SortOrder(unwrapVariant(settings.value('sortOrder')))
            self.setSortingEnabled(sortingEnabled)
            self.sortByColumn(sortColumn, sortOrder)

        self.setUpdatesEnabled(True)
        self.blockSignals(False)

    def saveSettings(self, settings):
        """
        Saves the data for this tree to the inputed xml entry.

        :param      xml | <xml.etree.ElementTree.Element>

        :return     <bool> success
        """
        # save order data
        settings.setValue('headerState', wrapVariant(str(self.header().saveState().toBase64())))
        settings.setValue('sortColumn', wrapVariant(str(self.sortColumn())))
        settings.setValue('sortOrder', wrapVariant(str(int(self.sortOrder()))))
        settings.setValue('sortingEnabled', wrapVariant(str(self.isSortingEnabled())))

    def saveXml(self, xml):
        """
        Saves the data for this tree to the inputed xml entry.

        :param      xml | <xml.etree.ElementTree.Element>

        :return     <bool> success
        """
        if xml is None:
            return False

        # save order data
        xml.set('headerState', str(self.header().saveState().toBase64()))
        xml.set('sortColumn', str(self.sortColumn()))
        xml.set('sortOrder', str(int(self.sortOrder())))
        xml.set('sortingEnabled', str(self.isSortingEnabled()))

        return True

class DragDropMixin(object):

    def setDataCollector( self, collector ):
        """
        Sets the method that will be used to collect mime data for dragging \
        items from this tree.

        :warning    The data collector is stored as a weak-reference, so using \
                    mutable methods will not be stored well.  Things like \
                    instancemethods will not hold their pointer after they \
                    leave the scope that is being used.  Instead, use a \
                    classmethod or staticmethod to define the collector.

        :param      collector | <function> || <method> || None
        """
        if ( collector ):
            self._dataCollectorRef = weakref.ref(collector)
        else:
            self._dataCollectorRef = None

    def setDragDropFilter( self, ddFilter ):
        """
        Sets the drag drop filter for this widget.

        :warning    The dragdropfilter is stored as a weak-reference, so using \
                    mutable methods will not be stored well.  Things like \
                    instancemethods will not hold their pointer after they \
                    leave the scope that is being used.  Instead, use a \
                    classmethod or staticmethod to define the dragdropfilter.

        :param      ddFilter | <function> || <method> || None
        """
        if ddFilter:
            self._dragDropFilterRef = weakref.ref(ddFilter)
        else:
            self._dragDropFilterRef = None


    def dataCollector( self ):
        """
        Returns a method or function that will be used to collect mime data \
        for a list of treewidgetitems.  If set, the method should accept a \
        single argument for a list of items and then return a QMimeData \
        instance.

        :usage      |from qshot.qt.projexui.qt.QtCore import QMimeData, QWidget
                    |from qshot.qt.projexui.widgets.xtreewidget import XTreeWidget
                    |
                    |def collectData(tree, items):
                    |   data = QMimeData()
                    |   data.setText(','.join(map(lambda x: x.text(0), items)))
                    |   return data
                    |
                    |class MyWidget(QWidget):
                    |   def __init__( self, parent ):
                    |       super(MyWidget, self).__init__(parent)
                    |
                    |       self._tree = XTreeWidget(self)
                    |       self._tree.setDataCollector(collectData)


        :return     <function> || <method> || None
        """
        func = None
        if self._dataCollectorRef:
            func = self._dataCollectorRef()
        if not func:
            self._dataCollectorRef = None
        return func

    def dragEnterEvent( self, event ):
        """
        Processes the drag drop event using the filter set by the \
        setDragDropFilter

        :param      event | <QDragEvent>
        """
        filt = self.dragDropFilter()
        if not filt:
            super(XTreeWidget, self).dragEnterEvent(event)
            return

        filt(self, event)

    def dragMoveEvent( self, event ):
        """
        Processes the drag drop event using the filter set by the \
        setDragDropFilter

        :param      event | <QDragEvent>
        """
        filt = self.dragDropFilter()
        if not filt:
            super(XTreeWidget, self).dragMoveEvent(event)
            return

        filt(self, event)

    def dragDropFilter( self ):
        """
        Returns a drag and drop filter method.  If set, the method should \
        accept 2 arguments: a QWidget and a drag/drop event and process it.

        :usage      |from qshot.qt.projexui.qt.QtCore import QEvent
                    |
                    |class MyWidget(QWidget):
                    |   def __init__( self, parent ):
                    |       super(MyWidget, self).__init__(parent)
                    |
                    |       self._tree = XTreeWidget(self)
                    |       self._tree.setDragDropFilter(MyWidget.handleDragDrop)
                    |
                    |   @staticmethod
                    |   def handleDragDrop(object, event):
                    |       if ( event.type() == QEvent.DragEnter ):
                    |           event.acceptProposedActions()
                    |       elif ( event.type() == QEvent.Drop ):
                    |           print 'dropping'

        :return     <function> || <method> || None
        """
        filt = None
        if self._dragDropFilterRef:
            filt = self._dragDropFilterRef()

        if not filt:
            self._dragDropFilterRef = None

        return filt

    def dropEvent( self, event ):
        """
        Processes the drag drop event using the filter set by the \
        setDragDropFilter

        :param      event | <QDropEvent>
        """
        filt = self.dragDropFilter()
        if not filt:
            super(XTreeWidget, self).dropEvent(event)
            return

        filt(self, event)

    def mimeData(self, items):
        """
        Returns the mime data for dragging for this instance.

        :param      items | [<QtGui.QTreeWidgetItem>, ..]
        """
        func = self.dataCollector()
        if func:
            return func(self, items)

        data = super(XTreeWidget, self).mimeData(items)

        # return defined custom data
        if len(items) == 1:
            try:
                dragdata = items[0].dragData()
            except AttributeError:
                return data

            if not data:
                data = QtCore.QMimeData()

            urls = []
            for format, value in dragdata.items():
                if format == 'url':
                    urls.append(QtCore.QUrl(value))
                else:
                    data.setData(format, QtCore.QByteArray(value))

            data.setUrls(urls)
            return data

        return data
