from __future__ import division
import sys
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.tank.tk_framework_qtwidgets.view import (
    GroupedListView, GroupWidgetBase, GroupedListViewItemDelegate)
from qshot.qsix import basestring
from qshot.qsix import range2

# very simple model/view example:
"""
qapp = QtGui.QApplication([])

model = QtGui.QStandardItemModel(0, 2, None)
model.setHeaderData(0, Qt.Horizontal, "From")
model.setHeaderData(1, Qt.Horizontal, "Subject")

model.insertRow(0)
model.setData(model.index(0, 0), 'mailFrom')
model.setData(model.index(0, 1), 'subject')

dataView = QtGui.QTreeView()
dataView.setModel(model)

dataView.show()
qapp.exec_()
"""

class TankModel(QtGui.QStandardItemModel):
    def __init__(self, parent=None):
        super(TankModel, self).__init__(parent)
        self.get_contents()

    def get_contents(self):
        self.clear()
        contents = [
            {'group': 'Bobby', 'step': 'model' , 'tags': 'MegaBanana'},
            {'group': 'Bobby', 'step': 'shapes', 'tags': 'YodelingMan,HelloMrBonanza'},
            {'group': 'Bobby', 'step': 'look'  , 'tags': 'StrictlyCatFood'},
            {'group': 'Bobby', 'step': 'groom' , 'tags': 'TheThirdEar'},
            {'group': 'Bobby', 'step': 'drape' , 'tags': 'FalsifiedBeer'},
            {'group': 'Benny', 'step': 'model' , 'tags': 'fake-6'},
            {'group': 'Benny', 'step': 'shapes', 'tags': 'falsum-7'},
            {'group': 'Benny', 'step': 'look'  , 'tags': 'foobar-8'},
            {'group': 'Benny', 'step': 'groom' , 'tags': 'fillifjonka-9'},
            {'group': 'Benny', 'step': 'drape' , 'tags': 'FlatFish'},
        ]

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
                        it = QtGui.QStandardItem(thing['tags'])
                        it.setData(entry, Qt.UserRole)
                    parent.setChild(parent.rowCount(), it)
                parent = it

##        contents = [
##            '|A|Bobby|model',
##            '|A|Bobby|shapes',
##            '|A|Bobby|look',
##            '|A|Bobby|groom',
##            '|B|Bobby|drape',
##            '|B|Benny|model',
##            '|B|Benny|shapes',
##            '|B|Benny|look',
##            '|C|Benny|groom',
##            '|C|Benny|drape',
##        ]
##
##        for content in contents:
##            parent = self.invisibleRootItem()
##            for word in content.split("|")[1:]:
##                for i in range(parent.rowCount()):
##                    item = parent.child(i)
##                    if item.text() == word:
##                        it = item
##                        break
##                else:
##                    it = QtGui.QStandardItem(word)
##                    parent.setChild(parent.rowCount(), it)
##                parent = it


class TankView(GroupedListView):
    pass


class TankGroupWidget(GroupWidgetBase):
    """
    Default Group widget class
    """
    _height = 30
    def __init__(self, parent=None):
        """
        Construction

        :param parent:    Parent for this widget
        """
        GroupWidgetBase.__init__(self, parent)
        self.setStyleSheet(('background-color:rgb(30,30,30);'
                            'border-bottom: 1px solid rgb(72,100,178);'
                            'height:%ipx;padding-left:5px') % self._height)

        # create the checkbox that indicates the toggled/expanded state for
        # the group:
        self._cb = QtGui.QCheckBox(self)
        self._cb.hide()
        # and add it to a basic layout:
        layout = QtGui.QHBoxLayout(self)
        layout.addWidget(self._cb)
        self.setLayout(layout)
        layout.setContentsMargins(0,0,0,0)
        self.setContentsMargins(0,0,0,0)
        self.setFixedHeight(self._height)

        # connect up to the checkbox state-change:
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
        self._cb.setCheckState(QtCore.Qt.Checked if expand else QtCore.Qt.Unchecked)

    def _on_expand_checkbox_state_changed(self, state):
        """
        Slot signalled when the checkbos state changes - emits the toggle_expanded
        Signal from the base class.

        :param state:    The new state of the checkbox
        """
        self.toggle_expanded.emit(state != QtCore.Qt.Unchecked)


class TankDelegate(GroupedListViewItemDelegate):

    def create_group_widget(self, parent):
        return TankGroupWidget(parent)

    def paint(self, painter, option, index):
        r = option.rect
        painter.save()
        if index.parent() == self.view.rootIndex():
            pen = QtGui.QPen(QtGui.QColor('red'))
            painter.setPen(pen)
            painter.drawRect(r)
            return

        leftOffset = 10
        offset = 5
        thumbWidth = r.width() - (offset*2) - (r.width() // 2)
        thumbWidth = 127
        thumbRect = QtCore.QRect(leftOffset + r.x()+offset, r.y()+offset, thumbWidth, r.height()-offset*2)

        textAreaWidth = r.width() -  (offset*3) - thumbWidth
        textRect = QtCore.QRect(leftOffset + r.x() + thumbWidth + (offset*2),
                                r.y()+offset,
                                textAreaWidth, r.height()-offset*2)

        pen = QtGui.QPen(QtGui.QColor('red'))
        painter.setPen(pen)
        painter.drawRect(QtCore.QRect(leftOffset + r.x(), r.y(),
                                r.width(), r.height()))

        marginLeft = marginRight = 2
        pen = QtGui.QPen(QtGui.QColor('blue'))
        painter.setPen(pen)
        painter.drawRect(textRect)

        text = self.parent().model().data(index, Qt.DisplayRole)
        data = self.parent().model().data(index, Qt.UserRole)
        painter.drawText(leftOffset + textRect.x() + 2 + marginLeft,
				         textRect.y() + 2,
				         textRect.width() - 4 - (marginLeft + marginRight),
				         textRect.height() - 4, # not -10, because the row might not be high enough for this
				         Qt.AlignLeft | Qt.AlignTop,
				         str(textAreaWidth) + ' '+data['step']+'\n'+data['tags'])


        color = QtGui.QColor('green')
        painter.setPen(color.toRgb())
        painter.drawRect(thumbRect) # ltrb
        painter.fillRect(thumbRect, color)

        painter.restore()

    def sizeHint(self, style_options, model_index):
        #print model_index.column(), model.data(model_index, Qt.DisplayRole), model.parent(model_index).row()
        if model_index.parent() == self.view.rootIndex():
            # size of root/group groupWidget
            return super(TankDelegate, self).sizeHint(style_options, model_index)
        else:
            return QtCore.QSize(320, 72)

if __name__ == '__main__':
    import sys

    app = QtGui.QApplication(sys.argv)

    w = TankView(None)
    #w._set_item_spacing(QtCore.QSize(60, 16))
    #w._set_group_spacing(100)
    #w._set_border( QtCore.QSize(60, 16))

    #w._default_item_delegate = widget_delegate.WidgetDelegate(w)
    w._default_item_delegate = TankDelegate(w)

    model = TankModel(w)
    w.setModel(model)
    w.show()
    w.resize(800, 500)
    #import qshot.qt.style
    #qshot.qt.style.applyQshotStyle(w)
    #w.expandAll()
    sys.exit(app.exec_())