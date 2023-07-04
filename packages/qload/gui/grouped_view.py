"""
# # RuntimeWarning:
#
# *** Sort Warning ***
# Signals and slots in QMetaObject 'GroupedListView' are not ordered correctly, this may lead to issues.
# 1  Slot   contextMenu(QPoint)
# 2! Signal signal_command(QString,PyObject)
, at line 173, in "C:\qvisten_pipeline\qshot\qshot-3.5-alpha\qshot35\core\application.py"
# # RuntimeWarning:
#
#
# *** Sort Warning ***
# Signals and slots in QMetaObject 'GroupedListView' are not ordered correctly, this may lead to issues.
# 1  Slot   contextMenu(QPoint)
# 2! Signal signal_command(QString,PyObject)
# 3! Signal itemDoubleClicked(PyObject)
#, at line 100, in "C:\qvisten_pipeline\qshot\qshot-3.5-alpha\packages\qload\gui\filelist.py"
#
#
# # RuntimeWarning:
#
# *** Sort Warning ***
# Signals and slots in QMetaObject 'GroupedListView' are not ordered correctly, this may lead to issues.
# 1  Slot   contextMenu(QPoint)
# 2! Signal signal_command(QString,PyObject)
# 3! Signal itemDoubleClicked(PyObject)
# 4! Signal itemsSelected(PyObject)
#, at line 103, in "C:\qvisten_pipeline\qshot\qshot-3.5-alpha\packages\qload\gui\filelist.py"
#
#
# # RuntimeWarning:
#
# *** Sort Warning ***
# Signals and slots in QMetaObject 'GroupedListView' are not ordered correctly, this may lead to issues.
# 1  Slot   contextMenu(QPoint)
# 2! Signal signal_command(QString,PyObject)
# 3! Signal itemDoubleClicked(PyObject)
# 4! Signal itemsSelected(PyObject)
# 5! Slot   _on_group_expanded_toggled(bool)
# , at line 219, in "C:\qvisten_pipeline\qshot\qshot-3.5-alpha\packages\qload\gui\grouped_view.py"
"""
from __future__ import print_function, division
from qshot.qsix import basestring, range2, reload
import sys
from qshot import qgrid
from qshot.qt import QtGui, QtCore, Qt, PainterSaveRestore

import qshot.thumbnail
import qload.projectfile.projectfile_formatting as formatting
import qload.projectfile.projectfile_menu as projectfile_menu
import qshot.qt.tank.tk_framework_qtwidgets.view as tk_view


class GroupedViewModel(QtGui.QStandardItemModel):
    def __init__(self, parent=None, entities=None, grouping=''):
        super(GroupedViewModel, self).__init__(parent)
        self.get_contents(entities, grouping)

        def flags(self, index):
            return Qt.ItemIsEnabled |  Qt.ItemIsSelectable

    def get_contents(self, entities, grouping=''):
        self.clear()
        if not entities:
            return
        contents = []
        for ent in entities:
            group = ''
            if grouping=='Asset/Step':
                group = (
                    '{name} - {step}'
                    .format(name = ent['entity']['code'], step = ent['step'])
                )
            elif grouping=='Asset':
                group = ent['entity']['code']
            elif grouping=='Step':
                group = ent['step']

            if 'thumbnail' in ent:
                thumbnail = ent['thumbnail']
            else:
                thumbnail = qshot.thumbnail.extract_thumbnail(ent, inject=False)
            contents.append({
                #'group': (
                #    '<b><font color={nameColor}>{name}</font></b>'
                #    '<font color={stepColor}>{step}</font></b>'
                #    ).format(
                #        name = ent['entity']['code'],
                #        step = ent['step'],
                #        nameColor = formatting.CELL_COLORS['nameColor'],
                #        stepColor = formatting.CELL_COLORS['stepColor']),
                'file_loaded_state': ent['file_loaded_state'],
                'group': group,
                'step': ent['step'],
                'thingamaboob': ent['full_path'],
                'thumbnail': thumbnail,
                'id': ent['id']
            })
            #print(contents[-1]['id'], contents[-1]['group'])

        # [e['group'] for e in contents]
        # [e['thingamaboob'] for e in contents]
        for entry in contents:
            parent = self.invisibleRootItem()
            for thing in (entry['group'], entry):
                for i in range2(parent.rowCount()):
                    item = parent.child(i)
                    if item.text() == thing:
                        it = item
                        break
                else:
                    if isinstance(thing, basestring):
                        it = QtGui.QStandardItem(thing)
                    else:
                        it = QtGui.QStandardItem(thing['thingamaboob'])
                        it.setData(entry, Qt.UserRole)
                    parent.setChild(parent.rowCount(), it)
                parent = it



class GroupedListView(tk_view.GroupedListView):

    ## GODDAMN
    #ITEM_DOUBLECLICK = QtCore.Signal(list)
    #ITEMS_SELECTED = QtCore.Signal(list)
    #
    #signal_command = QtCore.Signal(str, object)
    ##itemsSelected = QtCore.Signal(list)
    ##itemDoubleClicked = QtCore.Signal(object)

    def __init__(self, parent):
        super(GroupedListView, self).__init__(parent)
        self._selectedIndexes = []
        self.hoverIndex = None
        self.setMouseTracking(True)
        self._cache = {}

        self.setEditTriggers(QtGui.QAbstractItemView.NoEditTriggers)
        self.setSelectionMode(QtGui.QAbstractItemView.ExtendedSelection)

        # Very annoying bug: Having both doubleClicked and customContextMenuRequested
        # does not work in Maya 2020/PySide 5.12.5
        ##self.doubleClicked.connect(self._onDoubleClicked)

        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.contextMenu)

    def mousePressEvent(self, event):
        QtGui.QAbstractItemView.mouseDoubleClickEvent
        return super(GroupedListView, self).mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        #if event.button() == QtCore.Qt.LeftButton:
        #    ix = self.indexAt(event.pos())
        #    print(ix.data())
        #QtGui.QListView.mouseDoubleClickEvent(self, event)
        slection = self.slected()
        if len(slection)==1:
            ##self.itemDoubleClicked.emit(slection[0])
            self.ITEM_DOUBLECLICK.emit(slection[0])
        return super(GroupedListView, self).mouseDoubleClickEvent(event)

    def pageLoadFiles(self, entities, grouping=''):
        self._cache = {}
        model = self.model()
        import weakref
        self._oldModel = weakref.proxy(model)
        newModel = model.__class__(self, entities, grouping)
        self.setModel(newModel)
        self._entities = dict((ent['full_path'], ent) for ent in entities)
        self._selectedIndexes = []
        self.hoverIndex = None

    def mouseMoveEvent(self, event):
        super(GroupedListView, self).mouseMoveEvent(event)
        index = self.indexAt(event.pos())
        data = index.data(Qt.UserRole)
        hoverIndex = (index.parent().row(), index.row(), index.column())
        if hoverIndex != self.hoverIndex:
            self.hoverIndex = hoverIndex
            self.model().layoutChanged.emit()

    def mousePressEvent(self, event):
        super(GroupedListView, self).mousePressEvent(event)
        #print('mousePressEvent')
        index = self.indexAt(event.pos())
        data = index.data(Qt.UserRole)

        indexes = self.selectionModel().selectedIndexes()
        indexes = [(idx.parent().row(), idx.row(), idx.column()) for idx in indexes]
        if indexes != self._selectedIndexes:
            self._selectedIndexes = indexes
            self.model().layoutChanged.emit()
            slected = self.slected()
            #print('mousePressEvent: %s' % ','.join([x['name'] for x in slected]))
            #self.itemsSelected.emit(slected)
            self.ITEMS_SELECTED.emit(slected)

    def contextMenu(self, position):
        reload(projectfile_menu)
        slected = self.slected()
        #print('contextMenu: %s' % ','.join([x['name'] for x in slected]))
        menu = projectfile_menu.GroupedViewMenu(self, self._entities, slected)
        menu.signal_command.connect(self.SIGNAL_COMMAND)
        globalPosition = self.viewport().mapToGlobal(position)
        menu.exec_(globalPosition)

    def slected(self):
        indexes = self.selectionModel().selectedIndexes()
        slected = []
        for idx in indexes:
            data = self.model().data(idx, Qt.UserRole)
            slected.append(self._entities[data['thingamaboob']])
        return slected

    def _onDoubleClicked(self, index):
        slection = self.slected()
        if len(slection)==1:
            self.ITEM_DOUBLECLICK.emit(slection[0])



_CHECKBOX_GROUPLABEL = False
class GroupWidget(tk_view.GroupWidgetBase):
    """
    Default Group widget class
    """
    _height = 30
    def __init__(self, parent=None):
        """
        Construction

        :param parent:    Parent for this widget
        """
        tk_view.GroupWidgetBase.__init__(self, parent)
        self.setStyleSheet(('background-color:rgb(30,30,30);'
                            'border-bottom: 1px solid rgb(72,100,178);'
                            'height:%ipx;padding-left:5px') % self._height)

        # create the checkbox that indicates the toggled/expanded state for
        # the group:
        if _CHECKBOX_GROUPLABEL:
            self._cb = QtGui.QCheckBox(self)
            self._cb.setStyleSheet('color:rgb(222,222,222);')
        else:
            self._cb = QtGui.QLabel(self)
            self._cb.setMinimumHeight(30)
            self._cb.setStyleSheet('color:rgb(222,222,222); margin-bottom:5px')
        #self._cb.hide()
        # and add it to a basic layout:
        layout = QtGui.QHBoxLayout(self)
        layout.addWidget(self._cb)
        self.setLayout(layout)
        layout.setContentsMargins(0,0,0,0)
        self.setContentsMargins(0,0,0,0)
        self.setFixedHeight(self._height)

        # connect up to the checkbox state-change:
        if _CHECKBOX_GROUPLABEL:
            self._cb.stateChanged.connect(self._on_expand_checkbox_state_changed)

    def set_item(self, model_idx):
        """
        Overriden base method used to set the item this widget should be associated
        with.

        :param model_idx:   The index of the item in the model
        :type model_idx:    :class:`~PySide.QtCore.QModelIndex`
        """
        label = model_idx.data()
        self._cb.setText(label)

    def set_expanded(self, expand=True):
        """
        Overriden base method used to set if this widget is expanded or not.

        :param expand:  True if the widget should be expanded, False if it
                        should be collapsed.
        """
        if _CHECKBOX_GROUPLABEL:
            self._cb.setCheckState(QtCore.Qt.Checked if expand else QtCore.Qt.Unchecked)

    def _on_expand_checkbox_state_changed(self, state):
        """
        Slot signalled when the checkbos state changes - emits the toggle_expanded
        Signal from the base class.

        :param state:    The new state of the checkbox
        """
        self.toggle_expanded.emit(state != QtCore.Qt.Unchecked)

class GroupedListViewItemDelegate(tk_view.GroupedListViewItemDelegate):
    def __init__(self, *args, **kwargs):
        tk_view.GroupedListViewItemDelegate.__init__(self, *args, **kwargs)
        self._leftOffset = 10
        self._rightOffset = 10
        self._offsetBelow = 5
        self._margin = 5 # box margin

    def create_group_widget(self, parent):
        return GroupWidget(parent)

    def paint(self, painter, option, index):
        # Get data
        ##text = self.parent().model().data(index, Qt.DisplayRole)
        data = self.parent().model().data(index, Qt.UserRole)
        loadedState = data['file_loaded_state']
        fileEntry = self.parent()._entities[data['thingamaboob']]

        r = option.rect

        leftOffset = self._leftOffset
        rightOffset = self._rightOffset
        ##leftMinusRight = leftOffset - rightOffset
        margin = self._margin

        thumbWidth = r.width() - (margin*2) - (r.width() // 2)
        thumbWidth = 140
        thumbRect = QtCore.QRect(leftOffset + r.x()+margin,
                                 r.y()+margin,
                                 thumbWidth,
                                 r.height()-margin*2 - self._offsetBelow)

        # Border
        borderRect = QtCore.QRect(leftOffset + r.x(),
                                  r.y(),
                                  r.width() - rightOffset,
                                  r.height()-self._offsetBelow)

        indexKey = (index.parent().row(), index.row(), index.column())
        selected = indexKey in self.parent()._selectedIndexes#slectedIndex == (index.row(), index.column())
        hover = self.parent().hoverIndex == indexKey

        penWidth = 0.3
        if loadedState=='loaded_in_hostapp':
            bg = (50, 60, 50)
        elif loadedState in ('referenced', 'unloaded_reference'):
            bg = (50, 55, 50)
        else:
            bg = (40, 40, 40)

        with PainterSaveRestore(painter):
            if selected:
                borderPen = QtGui.QPen(QtGui.QColor('yellow').toRgb())
                bg = [x+10 for x in bg]
            elif hover:
                borderPen = QtGui.QPen(QtGui.QColor('lightblue').toRgb())
                bg = [x+5 for x in bg]
            else:
                if loadedState=='loaded_in_hostapp':
                    #penWidth = 0.5
                    borderPen = QtGui.QPen(QtGui.QColor('lightgreen').toRgb())
                else:
                    borderPen = QtGui.QPen(QtGui.QColor(88, 88, 88).toRgb())

            borderPen.setWidthF(penWidth)
            painter.setPen(borderPen)
            painter.setRenderHints(QtGui.QPainter.Antialiasing, True)
            painter.drawRoundedRect(borderRect, 5.0, 5.0)
            painter.fillRect(borderRect, QtGui.QColor(*bg))

        # Dirt hack - move this upstairs: Caching display data
        if fileEntry['full_path'] not in self.parent()._cache:
            displayData, filedata = \
                formatting._get_display_data(fileEntry, siblingsHACK=None)
            self.parent()._cache[fileEntry['full_path']] = displayData, filedata
        displayData, filedata = self.parent()._cache[fileEntry['full_path']]

        html = formatting._html(displayData, filedata, False)

        # Draw thumbnail
        if data.get('thumbnail'):
            pth = data['thumbnail']['thumbnail_path']
            pixmap = QtGui.QPixmap(pth)
            with PainterSaveRestore(painter):
                painter.drawPixmap(thumbRect, pixmap)

        # Darw html
        doc = QtGui.QTextDocument(self)
        doc.setDefaultFont(option.font)
        doc.setHtml(html)

        ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()

        textAreaWidth = r.width() -  (margin*3) - thumbWidth - 10
        textRect = QtCore.QRect(leftOffset + r.x() + thumbWidth + (margin*2),
                                r.y()+margin-5,
                                textAreaWidth,
                                r.height()-margin*2)

        leftPoint = QtCore.QPoint(textRect.x(),  textRect.y()+5)

        with PainterSaveRestore(painter):
            painter.translate(leftPoint)#, option.rect.top());
            painter.setClipRect(textRect.translated(-textRect.topLeft()))

            doc.setTextWidth(textAreaWidth)
            doc.documentLayout().draw(painter, ctx)

    def sizeHint(self, style_options, model_index):
        #print model_index.column(), model.data(model_index, Qt.DisplayRole), model.parent(model_index).row()
        if model_index.parent() == self.view.rootIndex():
            # size of root/group groupWidget
            return super(GroupedListViewItemDelegate, self).sizeHint(style_options, model_index)
        else:
            return QtCore.QSize(380, 100)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-3.5-source\packages\qload\gui')
    #import qload.gui._grouped_view_testdata as testdata
    import _grouped_view_testdata as testdata
    for x in testdata.TESTDATA:
        x['group'] = 'ANAL'

    app = QtGui.QApplication(sys.argv)

    w = GroupedListView(None)
    #w._set_item_spacing(QtCore.QSize(60, 16))
    #w._set_group_spacing(100)
    #w._set_border( QtCore.QSize(60, 16))

    #w._default_item_delegate = widget_delegate.WidgetDelegate(w)
    w._default_item_delegate = GroupedListViewItemDelegate(w)

    model = GroupedViewModel(w)
    w.setModel(model)
    w.show()
    w.resize(800, 500)
    w.pageLoadFiles(testdata.TESTDATA)

    def itemsSelected(entities):
        print([e['name'] for e in entities])
    #w.itemsSelected.connect(itemsSelected)
    import qshot.qt.style
    qshot.qt.style.applyQshotStyle(w)
    #w.expandAll()
    sys.exit(app.exec_())