#!/usr/bin/env python
#-*- coding:utf-8 -*-
import csv

from qshot.qt import QtGui, QtCore, Qt

class MyWindow(QtGui.QWidget):
    def __init__(self, fileName, parent=None):
        super(MyWindow, self).__init__(parent)
        self.fileName = fileName

        self.model = QtGui.QStandardItemModel(self)

        self.table = QtGui.QTableWidget(self)
        #self.table.setModel(self.model)
        self.table.horizontalHeader().setStretchLastSection(True)

        self.pushButtonLoad = QtGui.QPushButton(self)
        self.pushButtonLoad.setText("Load Csv File!")
        self.pushButtonLoad.clicked.connect(self.on_pushButtonLoad_clicked)

        self.pushButtonWrite = QtGui.QPushButton(self)
        self.pushButtonWrite.setText("Write Csv File!")
        self.pushButtonWrite.clicked.connect(self.on_pushButtonWrite_clicked)

        self.layoutVertical = QtGui.QVBoxLayout(self)
        self.layoutVertical.addWidget(self.table)
        self.layoutVertical.addWidget(self.pushButtonLoad)
        self.layoutVertical.addWidget(self.pushButtonWrite)
        self.loadCsv(fileName)

    def loadCsv(self, fileName):
        with open(fileName, "rb") as fileInput:
            rows = [x for x in csv.reader(fileInput)]
            headers = rows[0][0].split('\t')
            rows = rows[1:]

            self.table.setColumnCount(len(headers))
            self.table.setRowCount(len(rows))

            for rownum, rowdata in enumerate(rows):
                rowdata = rowdata[0].split('\t')
                for colnum, entry in enumerate(rowdata):
                    newitem = QtGui.QTableWidgetItem(entry)
                    self.table.setItem(rownum, colnum, newitem)
                self.table.setRowHeight(rownum, 25)

            self.table.setHorizontalHeaderLabels(headers)
            self.table.setVerticalHeaderLabels([str(i) for i,x in enumerate(rows)]);
            for i, name in enumerate(headers):
                #self.table.setHeaderData(i, Qt.Horizontal, name)
                self.table.setCellWidget(0, i, assetCombo(self))
            self.headers = headers

    def getData(self, fileName):
        rows = []
        model = self.table.model()
        with open(fileName, "wb") as fileOutput:
            writer = csv.writer(fileOutput)
            writer.writerow(self.headers)
            for rowNumber in range(self.table.rowCount()):
                columns = []
                for colNum in range(self.table.columnCount()):
                    columns.append(model.data(model.index(rowNumber, colNum),
                                              QtCore.Qt.DisplayRole))
                rowdict = dict(zip(self.headers, columns))
                import time
                rowdict['code'] += str(time.time())
                rows.append(rowdict)

                writer.writerow(columns)
        return rows


    @QtCore.pyqtSlot()
    def on_pushButtonWrite_clicked(self):
        rows = self.getData(self.fileName+'2.csv')
        from qshot import Path
        print Path(self.fileName+'2.csv').read()
        import qshot.api.asset as api_asset
        reload(api_asset)
        api_asset.batch_create(1155, rows)

    @QtCore.pyqtSlot()
    def on_pushButtonLoad_clicked(self):
        self.loadCsv(self.fileName)

def assetCombo(parent):
    columns = [('ignore', 'Don\'t Import'),
               ('code', 'Name'),
               ('shortname', 'Short Name'),
               ('status', 'Status'),
               ('type', 'Type'),
               ('subtype', 'SubType'),
               ('description', 'Description'),
               #('animatable', 'Animatable'),
               #('track_shots', 'Track Shots'),
               #('tagstr', 'Tags'),
               ('technique', 'Technique'),
               ('path_root', 'Root Folder'),
               ('path_ref', 'Master File'),
               ('url', 'Web Page')]
    combo = QtGui.QComboBox(parent)
    for code,name in columns:
        #item = QtGui.QStandardItem(name)
        combo.addItem(name, code)
        # combo.itemData(0,Qt.UserRole)
    return combo

if __name__ == "__main__":
    CSV = """
name	type	model	status	comments
bobby	char	ove	in progres	silly little man
larry	char	alexandra	ready	this is our hero
franz	char	alexandra	approved	what a rascal
pombar	char	cecilie	done	the happy bear
house	set	ove	ip	where they all live
garden	set	mia	ip	with flowers'n shit
street	set			outside house

"""
    import sys

    qapp = QtGui.QApplication(sys.argv)
    qapp.setApplicationName('MyWindow')

    main = MyWindow(r"C:\qvisten_pipeline\qshot-dev\qshot\tripletex_odd_shots.csv")
    from qshot.qt.darkscheme import applyScheme
    applyScheme(main)
    main.resize(600,300)
    main.show()

    sys.exit(qapp.exec_())