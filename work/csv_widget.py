#!/usr/bin/env python
#-*- coding:utf-8 -*-
from __future__ import print_function
import csv, os
from qshot.qsix import unicode
from qshot.qsix import range2
csv.register_dialect('google', delimiter='\t', quotechar='"')
HERE = os.path.dirname(__file__)

def unicode_csv_reader(utf8_data, dialect='google', **kwargs):
    """http://stackoverflow.com/questions/904041/reading-a-utf8-csv-file-with-python"""
    csv_reader = csv.reader(utf8_data, dialect=dialect, **kwargs)
    for row in csv_reader:
        yield [unicode(cell, 'utf-8') for cell in row]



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

ignore task columsn


        self._ignore = ['Entity type', 'Asset type', 'Entity id',  'Step', 'Status',
                        'Assignees', 'Assignee ids', 'Bid Days', 'Days Adjust',
                        'Days Worked', 'Days Remaining']

"""


from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw

class ToolBar(QtGui.QToolBar):
    def __init__(self, parent):
        super(ToolBar, self).__init__(parent)

        self.mergeOnName = qtw.RadioButton(self, 'Merge on Name', checked=True)
        self.mergeOnId = qtw.RadioButton(self, 'Merge on Id')
        self.createNew = qtw.RadioButton(self, 'Create New')
        self.addWidget(self.mergeOnName)
        self.addWidget(self.mergeOnId)
        self.addWidget(self.createNew)

        spacer = QtGui.QWidget(self)
        spacer.setSizePolicy(QtGui.QSizePolicy.Expanding,QtGui.QSizePolicy.Minimum)
        self.addWidget(spacer)

        self.fuckYeah = qtw.PushButton(self, text=' Import Shit ',
                                       minimumHeight=30,
                                       blue=True, parentLayout=self)


class MapColumnsWidget(QtGui.QWidget):
    def __init__(self, entity_type, fileName='', text='', parent=None):
        super(MapColumnsWidget, self).__init__(parent)
        self.entity_type = entity_type
        self.fileName = fileName

        self.model = QtGui.QStandardItemModel(self)

        self.table = QtGui.QTableWidget(self)
        #self.table.setModel(self.model)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setStyleSheet(TABLE_STYLESHEET)

        self.pushButtonLoad = QtGui.QPushButton(self)
        self.pushButtonLoad.setText("Load Csv File!")
        self.pushButtonLoad.clicked.connect(self.on_pushButtonLoad_clicked)

        self.pushButtonWrite = QtGui.QPushButton(self)
        self.pushButtonWrite.setText("Write Csv File!")
        self.pushButtonWrite.clicked.connect(self.on_pushButtonWrite_clicked)

        self.toolbar = ToolBar(self)
        self.toolbar.fuckYeah.clicked.connect(self.fuckYeah)
        self.layoutVertical = QtGui.QVBoxLayout(self)
        self.layoutVertical.addWidget(self.toolbar)
        self.layoutVertical.addWidget(self.table)
        self.layoutVertical.addWidget(self.pushButtonLoad)
        self.layoutVertical.addWidget(self.pushButtonWrite)

        #self.loadShotgunCsv(fileName)
        self.loadCsv(fileName)

    def fuckYeah(self):
        import qshot.api.util.import_data as impdata
        impdata.import_rows
        mergeOn = 'id' if self.toolbar.mergeOnId.isChecked() else 'code'
        mapping = ['code','sec_per_day']
        impdata.import_rows('Shot', merge_column=mergeOn, mapping=mapping,
                            data=self._data, create_new=False)

    def loadCsv(self, fileName):
        reader = unicode_csv_reader(open(fileName))

        rows = [x for x in reader if x]
        headers = rows[0]#[0].split('\t')
        rows = rows[1:]
        self._data = rows

        self.table.setColumnCount(len(headers)+1)
        self.table.setRowCount(len(rows))

        for rownum, rowdata in enumerate(rows):
            rowdata = rowdata
            for colnum, entry in enumerate(rowdata):
                newitem = QtGui.QTableWidgetItem(entry)
                self.table.setItem(rownum, colnum, newitem)
            self.table.setRowHeight(rownum, 25)

        self.table.setHorizontalHeaderLabels(headers+[''])
        self.table.setVerticalHeaderLabels([str(i) for i,x in enumerate(rows)]);
        for i, name in enumerate(headers):
            self.table.setCellWidget(0, i, SelectMappingCombo(self, 'Shot'))
        self.headers = headers

    def getData(self, fileName):
        rows = []
        model = self.table.model()
        for rowNumber in range2(self.table.rowCount()):
            columns = []
            for colNum in range2(self.table.columnCount()):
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
            for rowNumber in range2(self.table.rowCount()):
                columns = []
                for colNum in range2(self.table.columnCount()):
                    columns.append(model.data(model.index(rowNumber, colNum),
                                              QtCore.Qt.DisplayRole))
                rowdict = dict(zip(self.headers, columns))
                import time
                rowdict['code'] += str(time.time())
                rows.append(rowdict)

                writer.writerow(columns)
        return rows


    @QtCore.Slot()
    def on_pushButtonWrite_clicked(self):
        rows = self.getData(self.fileName+'2.csv')
        from qshot import Path
        print(Path(self.fileName+'2.csv').read())
        import qshot.api.asset as api_asset
        bulk_create_assets(1155, rows)

    @QtCore.Slot()
    def on_pushButtonLoad_clicked(self):
        self.loadCsv(self.fileName)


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


class SelectMappingCombo(QtGui.QComboBox):
    def __init__(self, parent, entity_type, projectname='sabeltann', lazy=False):
        super(SelectMappingCombo, self).__init__(parent)
        self.DICT = self.__dict__
        self._entity_type = entity_type
        self._projectname = projectname
        if not lazy:
            self.refresh(projectname)

    def getColumns(self, projectname=''):
        import qshot.entities.task.page.task_columns as colconfig
        from qshot.sql.schema import SCHEMA

        self._db_colummns = dict((x['name'],x) for x in SCHEMA['Task'].values()
                           if not x['type']=='RelationshipProperty')

        from qshot import api
        project = api.resolve_one('Project', projectname)
        self._gui_columns = colconfig.ColumnConfig(projectname=project)
        self._ignore = ('_thumbnail sequence_id project_id seqname scenename '
                        ' created_by_str created_at'
                        ' updated_by_str updated_at'
                         ).split(' ')

        self._columns = []
        for guicol in self._gui_columns.columns:
            if guicol['code'] in self._db_colummns\
               and guicol['code']  not in self._ignore:
                self._columns.append([guicol['code'], guicol['nicename']])
        return self._columns


    def refresh(self, projectname=''):
        self.clear()
        columns = self.getColumns(projectname or self._projectname)

        self.addItem('Ignore', 'ignore')
        for code,name in columns:
            item = QtGui.QStandardItem(name)
            self.addItem(name, code)
        self.fitHeight()

    def fitHeight(self):
        v = self.view()
        width = v.sizeHintForColumn(0) + 2 * v.frameWidth()
        if width < 100:
            width = 100
        height = v.sizeHintForRow(0) * len(self._columns) + 2 * v.frameWidth() + 20
        v.setFixedSize(width, height)

import qshot
from qshot import Path
TABLE_STYLESHEET = Path(r'c:\qvisten_pipeline\qshot-dev\qshot\qt\tank\console\style_minimum.css').read()
TABLE_STYLESHEET += """
QTableView{
    border: 1px solid #76797C;
    gridline-color: #31363b;
    background-color: #232629;
}
QTableView::item:selected:active, QTreeView::item:selected:active, QListView::item:selected:active  {
    background: rgb(68,121,186);
    /*color: rgb(22,22,22);*/
}
QTableView::item:hover {
    background: #323C46;
}"""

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
    with open('xxx.csv', 'w') as f:
        f.write(CSV)
    import sys

    qapp = QtGui.QApplication(sys.argv)
    qapp.setApplicationName('MapColumnsWidget')

    main = MapColumnsWidget('Shot', 'xxx.csv')
    from qshot.qt.darkscheme import applyScheme
    applyScheme(main)
    main.resize(1300,900)
    main.show()

    sys.exit(qapp.exec_())
