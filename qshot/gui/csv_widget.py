#!/usr/bin/env python
#-*- coding:utf-8 -*-
import csv
csv.register_dialect('google', delimiter='\t', quotechar='"')

def unicode_csv_reader(utf8_data, dialect='google', **kwargs):
    """http://stackoverflow.com/questions/904041/reading-a-utf8-csv-file-with-python"""
    csv_reader = csv.reader(utf8_data, dialect=dialect, **kwargs)
    for row in csv_reader:
        yield [unicode(cell, 'utf-8') for cell in row]

##filename = 'da.csv'
##reader = unicode_csv_reader(open(filename))
##for field1, field2, field3 in reader:
##  print field1, field2, field3

"""
PROJECT
    bobby_bang_goes_swimming   3d   ip
ASSETS
        bobby   char   design/artist  design/status  design/bid  model/...
        billy   char   design/artist  design/status  design/bid  model/...
        benny   char   design/artist  design/status  design/bid  model/...

SEQUENCES
   q001.0  name shotcount:3
   q002.0  name shotcount:16

SHOTS
   q001.0 q001.0_s001.0  length
"""


from qshot.qt import QtGui, QtCore, Qt

class MyWindow(QtGui.QWidget):
    def __init__(self, entity_type, fileName, parent=None):
        super(MyWindow, self).__init__(parent)
        self.entity_type = entity_type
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

        #self.loadShotgunCsv(fileName)
        self.loadCsv(fileName)

    def loadCsv(self, fileName):
        reader = unicode_csv_reader(open(fileName))

        rows = [x for x in reader]
        headers = rows[0]#[0].split('\t')
        rows = rows[1:]

        self.table.setColumnCount(len(headers))
        self.table.setRowCount(len(rows))

        for rownum, rowdata in enumerate(rows):
            rowdata = rowdata
            for colnum, entry in enumerate(rowdata):
                newitem = QtGui.QTableWidgetItem(entry)
                self.table.setItem(rownum, colnum, newitem)
            self.table.setRowHeight(rownum, 25)

        self.table.setHorizontalHeaderLabels(headers)
        self.table.setVerticalHeaderLabels([str(i) for i,x in enumerate(rows)]);
        for i, name in enumerate(headers):
            #self.table.setHeaderData(i, Qt.Horizontal, name)
            if self.entity_type == 'Asset':
                self.table.setCellWidget(0, i, assetCombo(self))
            elif self.entity_type == 'Sequence':
                self.table.setCellWidget(0, i, seqCombo(self))
            elif self.entity_type == 'Task':
                self.table.setCellWidget(0, i, taskCombo(self))
            else:
                self.table.setCellWidget(0, i, takeCombo(self))
        self.headers = headers


    def __loadShotgunCsv(self, fileName):
        with open(fileName, "rb") as fileInput:
            rows = [x for x in csv.reader(fileInput)]
            #headers = rows[0][0].split('\t')
            headers = rows[0]# shotgun
            rows = rows[1:]

            self.table.setColumnCount(len(headers))
            self.table.setRowCount(len(rows))

            for rownum, rowdata in enumerate(rows):
                for colnum, entry in enumerate(rowdata):
                    newitem = QtGui.QTableWidgetItem(entry)
                    self.table.setItem(rownum, colnum, newitem)
                self.table.setRowHeight(rownum, 25)

            self.table.setHorizontalHeaderLabels(headers)
            self.table.setVerticalHeaderLabels([str(i) for i,x in enumerate(rows)]);
            for i, name in enumerate(headers):
                #self.table.setHeaderData(i, Qt.Horizontal, name)
                if self.entity_type == 'Asset':
                    self.table.setCellWidget(0, i, assetCombo(self))
                else:
                    self.table.setCellWidget(0, i, takeCombo(self))
            self.headers = headers

    def getData(self, fileName):
        rows = []
        model = self.table.model()
        for rowNumber in range(self.table.rowCount()):
            columns = []
            for colNum in range(self.table.columnCount()):
                columns.append(model.data(model.index(rowNumber, colNum),
                                          QtCore.Qt.DisplayRole))
            rowdict = dict(zip(self.headers, columns))
            import time
            rowdict['code'] += str(time.time())
            rows.append(rowdict)
        return rows


    def __saveCsv(self, fileName):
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

def seqCombo(parent):
    columns = [('ignore', 'Don\'t Import'),
               ('code', 'Name'),
               ('title', 'Title'),
               ('location', 'Location'),
               ('time_of_day', 'Time of day'),
               ('description', 'Description'),
               #('animatable', 'Animatable'),
               #('track_shots', 'Track Shots'),
               ('mood', 'Mood'),
               ('water', 'Water'),]
    combo = QtGui.QComboBox(parent)
    for code,name in columns:
        #item = QtGui.QStandardItem(name)
        combo.addItem(name, code)
        # combo.itemData(0,Qt.UserRole)
    return combo

def takeCombo(parent):
    import qshot.entities.take.page.take_columns as take_columns
    columns = take_columns.ColumnConfig()

    combocolumns = [('ignore', 'Don\'t Import')]
    for c in columns.columns:
        if not isinstance(c, dict):
            continue
        if c['code'].startswith('Shot>'):
            continue
        combocolumns.append((c['code'], c['name'].capitalize()))
    combocolumns.append(('tagstr','Tags'))

    combo = QtGui.QComboBox(parent)
    for code,name in combocolumns:
        #item = QtGui.QStandardItem(name)
        combo.addItem(name, code)
        # combo.itemData(0,Qt.UserRole)
    combo.view().setMinimumWidth(111)
    combo.view().setMinimumHeight(550)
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
    # https://docs.google.com/spreadsheets/d/1IxzJJNg34iaUMGXP5nDTUTKbu-imD37yRNOgdJY4nOY/edit#gid=1354664569
    main = MyWindow('Sequence',
                    r"c:\qvisten_pipeline\qshot-dev\qshot\apps\csv_import\elias_seq.csv")
    from qshot.qt.darkscheme import applyScheme
    applyScheme(main)
    main.resize(1300,900)
    main.show()

    sys.exit(qapp.exec_())
