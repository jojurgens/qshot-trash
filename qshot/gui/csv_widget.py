#!/usr/bin/env python
#-*- coding:utf-8 -*-
import csv
csv.register_dialect('google', delimiter='\t', quotechar='"')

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
                print rownum, colnum, entry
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


    @QtCore.Slot()
    def on_pushButtonWrite_clicked(self):
        rows = self.getData(self.fileName+'2.csv')
        from qshot import Path
        print Path(self.fileName+'2.csv').read()
        import qshot.api.asset as api_asset
        api_asset.batch_create_assets(1155, rows)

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
    def __init__(self, parent, entity_type, projectname='', lazy=False):
        super(SelectMappingCombo, self).__init__(parent)
        self._entity_type = entity_type
        self._projectname = projectname
        if not lazy:
            self.refresh(projectname)

    def getColumns(self, projectname=''):
        import qshot.entities.shot.page.shot_columns as colconfig
        from qshot.sql.schema import SCHEMA

        self._db_colummns = dict((x['name'],x) for x in SCHEMA['Shot'].values()
                           if not x['type']=='RelationshipProperty')

        self._gui_columns = colconfig.ColumnConfig(projectname=projectname)
        self._ignore = ('_thumbnail sequence_id project_id seqname scenename '
                        ' created_by_str created_at'
                        ' updated_by_str updated_at').split(' ')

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

    CSV = """
Name	Days
q001.0_s001.0	6
q001.0_s002.0	5
q001.0_s002.0	5
q002.0_s001.0	5
q004.0_s056.0	6
q005.0_s074.0	5
q005.0_s076.0	5
q005.0_s077.0	5
q005.0_s078.0	5
q006.0_s105.0	5
q007.0_s137.0	6
q008.0_s155.0	5
q008.0_s159.0	5
q008.0_s162.0	5
q008.0_s164.0	5
q008.0_s165.0	5
q009.0_s194.0	5
q009.0_s196.0	5
q010.0_s205.0	5
q010.0_s268.0	5
q010.0_s269.0	5
q012.0_s312.0	5
q012.0_s313.0	5
q012.0_s315.0	6
q014.0_s331.0	5
q014.0_s332.0	5
q014.0_s333.0	6
q015.0_s354.0	5
q015.0_s355.0	5
q016.0_s380.0	4
q016.0_s383.0	4
q016.0_s394.0	5
q016.0_s395.0	5
q016.0_s396.0	5
q017.0_s413.0	5
q017.0_s413.0	5
q018.0_s420.0	5
q018.0_s421.0	5
q018.0_s422.0	5
q018.0_s423.0	5
q018.0_s426.0	5
q018.0_s428.0	5
q018.0_s430.0	5
q018.0_s431.0	5
q018.0_s432.0	5
q018.0_s434.0	5
q018.0_s436.0	5
q018.0_s437.0	5
q018.0_s438.0	5
q018.0_s440.0	5
q018.0_s443.0	5
q018.0_s444.0	4
q018.0_s445.0	5
q018.0_s446.0	4
q018.0_s448.0	4
q018.0_s449.0	5
q018.0_s451.0	5
q018.0_s453.0	5
q018.0_s455.0	5
q018.0_s457.0	4
q020.0_s511.0	5
q020.0_s513.0	5
q020.0_s517.0	5
q020.0_s523.0	5
q021.0_s544.0	6
q021.0_s546.0	6
q021.0_s548.0	6
q021.0_s549.0	5
q021.0_s550.0	5
q021.0_s552.0	5
q021.0_s554.0	5
q021.0_s555.0	5
q021.0_s556.0	5
q021.0_s557.0	5
q021.0_s559.0	6
q021.0_s563.0	6
q021.0_s565.0	5
q021.0_s568.0	6
q021.0_s570.0	5
q021.0_s572.0	5
q021.0_s573.0	5
q021.0_s574.0	5
q022.0_s577.0	6
q022.0_s582.0	5
q022.0_s584.0	5
q022.0_s586.0	5
q022.0_s611.0	4
q022.0_s612.0	5
q022.0_s614.0	5
q023.0_s615.0	5
q023.0_s617.0	5
q023.0_s619.0	5
q023.0_s621.0	5
q023.0_s622.0	5
q023.0_s624.0	5
q023.0_s625.0	5
q023.0_s626.0	5
q024.0_s638.0	5
q024.0_s640.0	5
q024.0_s642.0	5
q025.0_s653.0	5
q025.0_s655.0	5
q027.0_s691.0	5
q027.0_s693.0	5
q027.0_s694.0	5
q027.0_s695.0	5
q027.0_s702.0	5
q027.0_s704.0	5
q027.0_s706.0	5
q027.0_s709.0	5
q028.0_s711.0	5
q028.0_s713.0	5
q028.0_s716.0	5
q028.0_s734.0	5
q030.0_s756.0	5
q030.0_s758.0	5
q033.0_s872.0	5
q033.0_s892.0	5
q033.0_s895.0	5
q033.0_s911.0	5
q035.0_s959.0	5
q037.0_s986.0	5
q037.0_s987.0	5
q037.0_s988.0	5
q037.0_s989.0	5
q037.0_s990.0	5
q037.0_s991.0	5
q039.0_s1010.0	5
q039.0_s1012.0	5
q039.0_s1028.0	6"""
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
