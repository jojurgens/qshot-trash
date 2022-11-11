#!/usr/bin/env python
import os

from qshot.qt.QtCore import QModelIndex, Qt
from qshot.qt.QtGui import QApplication, QItemSelectionModel, \
                           QPushButton, QStandardItem, \
                           QStandardItemModel, QTreeView
from qshot.qt import loadUi


class PrvTreeviewNest(QTreeView):
    def __init__(self):
        super(PrvTreeviewNest, self).__init__()

        loadUi(self, r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgrid2\demos\treeViewChildWidgets.ui')

        # row can be 0 even when it's more than 0.
        self._datamodel = QStandardItemModel(0, 4)
        self.setModel(self._datamodel)

        for i in range(4):
            self._add_widget(i + 1)

        self.show()

    def _add_widget(self, n):
        item_toplevel = QStandardItem('{}th item'.format(n))
        self._datamodel.setItem(n, 0, item_toplevel)
        self._datamodel.setItem(n, 1, QStandardItem('{}x item'.format(n)))

        if n == 2:
            item_child_col0 = QStandardItem('child col0')
            item_child_col1 = QStandardItem('child col1')

            item_toplevel.insertRow(0, [item_child_col0, item_child_col1])

            widget_child = QPushButton('child widget')
            qindex_child = item_child_col1.index()
            self.setIndexWidget(qindex_child, widget_child)
            self.setFirstColumnSpanned(0, item_toplevel.index(), True)

if __name__ == '__main__':
    import sys
    app = QApplication(sys.argv)
    window = PrvTreeviewNest()
    window.resize(320, 240)
    window.setWindowTitle(
         QApplication.translate("toplevel", "Top-level widget"))
    app.exec_()