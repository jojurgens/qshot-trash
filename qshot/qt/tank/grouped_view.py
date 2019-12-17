import sys
from qshot.qt import QtGui, QtCore, Qt
#'c:\qvisten_pipeline\gigapipe\shotgun\tk-multi-workfiles2\python\tk_multi_workfiles\file_list\file_list_item_delegate.py
#sys.path.append(r'c:\qvisten_pipeline\gigapipe\shotgun\tk-multi-workfiles2\python')
#sys.path.append(r'C:\qvisten_pipeline\gigapipe\shotgun\shitgun-mock')

from qshot.qt.tank.tk_framework_qtwidgets.view import (
    GroupedListView, GroupWidgetBase, GroupedListViewItemDelegate)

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

class ShitGunModel(QtGui.QStandardItemModel):
    def __init__(self, parent=None):
        super(ShitGunModel, self).__init__(parent)
        self.get_contents()

    def get_contents(self):
        self.clear()
        contents = [
            '|Bobby|model',
            '|Bobby|shapes',
            '|Bobby|look',
            '|Bobby|groom',
            '|Bobby|drape',
            '|Benny|model',
            '|Benny|shapes',
            '|Benny|look',
            '|Benny|groom',
            '|Benny|drape',
        ]

        for content in contents:
            parent = self.invisibleRootItem()
            for word in content.split("|")[1:]:
                for i in range(parent.rowCount()):
                    item = parent.child(i)
                    if item.text() == word:
                        it = item
                        break
                else:
                    it = QtGui.QStandardItem(word)
                    parent.setChild(parent.rowCount(), it)
                parent = it


class ShitGunView(GroupedListView):
    pass


class ShittyGroupWidget(GroupWidgetBase):
    """
    Default Group widget class
    """

    def __init__(self, parent=None):
        """
        Construction

        :param parent:    Parent for this widget
        """
        GroupWidgetBase.__init__(self, parent)
        self.setStyleSheet('background-color:darkgrey')

        # create the checkbox that indicates the toggled/expanded state for
        # the group:
        self._cb = QtGui.QCheckBox(self)

        # and add it to a basic layout:
        layout = QtGui.QHBoxLayout(self)
        layout.addWidget(self._cb)
        self.setLayout(layout)
        layout.setContentsMargins(0,0,0,0)
        self.setContentsMargins(0,0,0,0)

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
        self._cb.setText(label+' neger')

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

class ShittyDelegate(GroupedListViewItemDelegate):

    def create_group_widget(self, parent):
        return ShittyGroupWidget(parent)


    def paint(self, painter, option, index):
        r = option.rect
        painter.save()
        if index.parent() == self.view.rootIndex():
            pen = QtGui.QPen(QtGui.QColor('red'))
            painter.setPen(pen)
            painter.drawRect(r)
            return

        offset = 5
        thumbWidth = r.width() - (offset*2) - (r.width() / 2)
        thumbRect = QtCore.QRect(r.x()+offset, r.y()+offset, thumbWidth, r.height()-offset*2)

        textAreaWidth = r.width() -  (offset*3) - thumbWidth
        textRect = QtCore.QRect(r.x() + textAreaWidth + offset,
                                r.y()+offset,
                                textAreaWidth, r.height()-offset*2)

        pen = QtGui.QPen(QtGui.QColor('lightblue'))
        painter.setPen(pen)
        painter.drawRect(r)

        painter.drawRect(textRect)

        color = QtGui.QColor('orange')
        painter.setPen(color.toRgb())
        painter.drawRect(thumbRect) # ltrb
        painter.fillRect(thumbRect, color)

        painter.restore()

    def sizeHint(self, style_options, model_index):
        #print model_index.column(), model.data(model_index, Qt.DisplayRole), model.parent(model_index).row()
        if model_index.parent() == self.view.rootIndex():
            return super(ShittyDelegate, self).sizeHint(style_options, model_index)
        else:
            return QtCore.QSize(250, 100)

if __name__ == '__main__':
    import sys

    app = QtGui.QApplication(sys.argv)

    w = ShitGunView(None)
    #w._default_item_delegate = widget_delegate.WidgetDelegate(w)
    w._default_item_delegate = ShittyDelegate(w)

    model = ShitGunModel(w)
    w.setModel(model)
    w.show()
    w.resize(800, 500)
    #w.expandAll()
    sys.exit(app.exec_())