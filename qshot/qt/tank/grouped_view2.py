# c:\qvisten_pipeline\gigapipe\shotgun\tk-multi-workfiles2\python\tk_multi_workfiles\file_list\file_list_form.py
import grouped_view
from grouped_view import *

import qshot.thumbnail
class ShitGunModel(QtGui.QStandardItemModel):
    def __init__(self, parent=None, entities=None):
        super(ShitGunModel, self).__init__(parent)
        self.get_contents(entities)

    def get_contents(self, entities):
        self.clear()
        if not entities:
            return
        contents = []
        for ent in entities:
            if 'thumbnail' in ent:
                thumbnail = ent['thumbnail']
            else:
                thumbnail = qshot.thumbnail.extract_thumbnail(ent, inject=False)
            contents.append({
                'group': ent['assetname'],
                'step': ent['step'],
                'neger': ent['full_path'],
                'thumbnail': thumbnail,
                'id': ent['id']
            })

        for entry in contents:
            parent = self.invisibleRootItem()
            #for word in content.split("|")[1:]:
            #for entry in contents:
            for shit in (entry['group'], entry):
                for i in range(parent.rowCount()):
                    item = parent.child(i)
                    if item.text() == shit:
                        it = item
                        break
                else:
                    if isinstance(shit, basestring):
                        it = QtGui.QStandardItem(shit)
                    else:
                        it = QtGui.QStandardItem(shit['neger'])
                        it.setData(entry, Qt.UserRole)
                    parent.setChild(parent.rowCount(), it)
                parent = it


class ShitGunView(grouped_view.ShitGunView):
    def __init__(self, parent):
        super(ShitGunView, self).__init__(parent)
        self.selectedIndex = None
        self.hoverIndex = None
        self.setMouseTracking(True)
##        self.setStyleSheet("""* {
##    show-decoration-selected: 1;
##    selection-color: white;
##    selection-background-color: #0068d9;
##}
##
##*::item:selected:active:hover{
##    background-color:red; color: white;
##}
##*::item:selected:active:!hover{
##    background-color: #0068d9; color: white;
##}
##*::item:selected:!active{
##    background-color:yellow; color: white;
##}
##*::item:!selected:hover{
##    background-color:green; color: white;
##    }""")

    def mouseMoveEvent(self, event):
        index = self.indexAt(event.pos())
        data = index.data(Qt.UserRole)
        hoverIndex = (index.row(), index.column())
        if hoverIndex != self.hoverIndex:
            self.hoverIndex = hoverIndex
            self.model().layoutChanged.emit()

    def mousePressEvent(self, event):
        index = self.indexAt(event.pos())
        data = index.data(Qt.UserRole)
        selectedIndex = (index.row(), index.column())
        if selectedIndex != self.selectedIndex:
            self.selectedIndex = selectedIndex
            self.model().layoutChanged.emit()
        print('mousePress: %i %i' % (index.row(), index.column()))
        #data['isSelec']

    def pageLoadFiles(self, entities):
        model = self.model()
        import weakref
        self._oldModel = weakref.proxy(model)
        newModel = model.__class__(self, entities)
        # newModel.get_contents(entities)
        self.setModel(newModel)
        self._entities = dict((ent['full_path'], ent) for ent in entities)

import qload.projectfile.projectfile_scratch as projectfile_scratch
import qshot.qgrid2.delegates.delegates_base as qgrid_delegates

class ShittyDelegate(GroupedListViewItemDelegate): # , qgrid_delegates.BaseDelegate
    def __init__(self, *args, **kwargs):
        GroupedListViewItemDelegate.__init__(self, *args, **kwargs)
        self._leftOffset = 10
        self._offset = 5

    def create_group_widget(self, parent):
        return grouped_view.ShittyGroupWidget(parent)

    def paint(self, painter, option, index):
        r = option.rect
        painter.save()

        leftOffset = self._leftOffset
        offset = self._offset

        thumbWidth = r.width() - (offset*2) - (r.width() / 2)
        thumbWidth = 127
        thumbRect = QtCore.QRect(leftOffset + r.x()+offset, r.y()+offset, thumbWidth, r.height()-offset*2)

        # Border
        borderRect = QtCore.QRect(leftOffset + r.x(), r.y(),
                                  r.width(), r.height())

        selected = self.parent().selectedIndex == (index.row(), index.column())
        hover = self.parent().hoverIndex == (index.row(), index.column())
        if selected:
            borderPen = QtGui.QPen(QtGui.QColor('yellow').toRgb())
            c = 50
            painter.fillRect(borderRect, QtGui.QColor(c,c,c))
        elif hover:
            borderPen = QtGui.QPen(QtGui.QColor('lightblue').toRgb())
            c = 45
            painter.fillRect(borderRect, QtGui.QColor(c,c,c))
        else:
            borderPen = QtGui.QPen(QtGui.QColor(88, 88, 88).toRgb())
            c = 40
            painter.fillRect(borderRect, QtGui.QColor(c,c,c))

        borderPen.setWidthF(0.3)
        painter.setPen(borderPen)
        painter.setRenderHints(QtGui.QPainter.Antialiasing, True)
        painter.drawRoundedRect(borderRect, 5.0, 5.0)

        # Get data
        text = self.parent().model().data(index, Qt.DisplayRole)
        data = self.parent().model().data(index, Qt.UserRole)
        fileEntry = self.parent()._entities[data['neger']]
        displayData, filedata = projectfile_scratch._get_display_data(fileEntry, siblingsHACK=None)
        html = projectfile_scratch._html(displayData, filedata, False)

        # Draw thumbnail
        if data.get('thumbnail'):
            pth = data['thumbnail']['thumbnail_path']
            pixmap = QtGui.QPixmap(pth)
            painter.drawPixmap(thumbRect, pixmap)

        # Darw html
        doc = QtGui.QTextDocument(self)
        doc.setDefaultFont(option.font)
        doc.setHtml(html)

        ctx = QtGui.QAbstractTextDocumentLayout.PaintContext()
        painter.save()

        textAreaWidth = r.width() -  (offset*3) - thumbWidth - 10
        textRect = QtCore.QRect(leftOffset + r.x() + thumbWidth + (offset*2),
                                r.y()+offset-5,
                                textAreaWidth,
                                r.height()-offset*2)

        leftPoint = QtCore.QPoint(textRect.x(),  textRect.y()+5)
        painter.translate(leftPoint)#, option.rect.top());

        painter.setClipRect(textRect.translated(-textRect.topLeft()))

        doc.setTextWidth(textAreaWidth)
        doc.documentLayout().draw(painter, ctx)



        painter.restore()

    def sizeHint(self, style_options, model_index):
        #print model_index.column(), model.data(model_index, Qt.DisplayRole), model.parent(model_index).row()
        if model_index.parent() == self.view.rootIndex():
            # size of root/group groupWidget
            return super(ShittyDelegate, self).sizeHint(style_options, model_index)
        else:
            return QtCore.QSize(380, 100)

##class MyMainWindow(QWidget):
##    def __init__(self):
##        global view
##        QWidget.__init__(self, None)
##
##        self._model = SimpleListModel(["test", "tes1t", "t3est", "t5est", "t3est"])
##
##        vbox = QVBoxLayout()
##        view = QListView()
##        view.setModel(self._model)
##        view.setMouseTracking(True)         # to catch mouseEvents
##        view.installEventFilter(self)           # for events in ListView
##        vbox.addWidget(view)
##        self.setLayout(vbox)
##
##        view.setStyleSheet(style)
##
##        first = self._model.index(0, 0)
##        view.setCurrentIndex(first)
##        view.clicked.connect(self.setIndexStyle)    # or any other signal
##
##    def setIndexStyle(self, index):
##        for i in range(0,view.model().rowCount()):
##            style = 'color: black;'
##            view.indexWidget(view.model().index(i,0)).setStyleSheet(style)
##        for i in view.selectedIndexes():    # works for multiseletion too
##            style = 'color: white;'
##            view.indexWidget(i).setStyleSheet(style)
##
##    def eventFilter(self,obj,event):
##        if event.type() == QEvent.HoverMove and isinstance(obj,QListView):
##            i =  view.indexAt(event.pos())      # index at mouse.pos()
##            self.setIndexStyle(i)       # selected indexWidgets still have white text
##            style = 'color: white;'
##            try:                # if no item on mouse.pos()
##                view.indexWidget(i).setStyleSheet(style)
##            except AttributeError:
##                pass
##            return False
##        return QWidget.eventFilter(self,obj,event)


if __name__ == '__main__':
    import sys

    app = QtGui.QApplication(sys.argv)

    w = ShitGunView(None)
    #w._set_item_spacing(QtCore.QSize(60, 16))
    #w._set_group_spacing(100)
    #w._set_border( QtCore.QSize(60, 16))

    #w._default_item_delegate = widget_delegate.WidgetDelegate(w)
    w._default_item_delegate = ShittyDelegate(w)

    model = ShitGunModel(w)
    w.setModel(model)
    w.show()
    w.resize(800, 500)
    #import qshot.qt.style
    #qshot.qt.style.applyQshotStyle(w)
    #w.expandAll()
    sys.exit(app.exec_())