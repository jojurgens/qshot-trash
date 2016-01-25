import time
import sys, os
import qshot
from qshot.qt import QtGui,QtCore,Qt

import inspect
import __init__
##IMPORTS = []
##
##def _track_imports():
##  import __builtin__
##  original_import_builtin = __builtin__.__import__
##  def newimp(name, *x):
##    tm = time.time()
##    caller = inspect.currentframe().f_back
##    imported = original_import_builtin(name, *x)
##    IMPORTS.append([time.time()-tm, name, caller.f_globals.get('__name__')])
##    #print round(time.time()-tm, 3), name, caller.f_globals.get('__name__')
##    return imported
##  
##  __builtin__.__import__ = newimp
##
##if __name__=='__main__':
##  _track_imports()
##
##  import projex.sorting
##  import projex.enum 
##  import projex.text
##
##  import projexui.resources
##  import projexui.xexporter  
##  ##from projexui.widgets.xpopupwidget import XPopupWidget
##  import projexui.xpainter 
##  from projexui.widgets.xtreewidget import *
##  
##  for import_time, name, caller in sorted(IMPORTS):
##    print round(import_time, 3), name, caller



tm = time.time()
from projexui.widgets.xtreewidget import *

def assetList(projectname, standalone=True):
    import qshot.sql.helpers as sqh
    assets = sqh.execute(("SELECT id, code, type FROM Asset WHERE retired=0"
                          " AND projectname='%s'")  % projectname)
    assetlist = {}
    for x in assets:
        typ = x['type'].capitalize()
        assetlist.setdefault(typ, [])
        assetlist[typ].append(x)
    
    from projexui.qt import QtGui
    if not standalone:
        app = QtGui.QApplication([])
    widget = XTreeWidget(None)
    
    header=QtGui.QTreeWidgetItem(['',"Name"])
    widget.setHeaderItem(header) 
    #widget.header().hide()

    widget.setColumnWidth(0, 40)
    widget.setMouseTracking(True)
    widget._hoverHack = True
    widget.setHoverMode(XTreeWidget.HoverMode.HoverItems)
    widget.setHoverBackground(QtGui.QBrush(QtGui.QColor('darkgreen')))

    #root = QtGui.QTreeWidgetItem(widget, ["root"])
    for typ in sorted(assetlist):
        assets = assetlist[typ]
        typItem = QtGui.QTreeWidgetItem(widget, [typ])
        widget.setFirstItemColumnSpanned(typItem, True)
        for ass in assets:
            QtGui.QTreeWidgetItem(typItem, ['', ass['code']])
    widget.expandToDepth(1)
	
    if not standalone:
        from qshot.qt.darkscheme import applyScheme
        applyScheme(widget)
        widget.show()
        app.exec_()
    else:
        return widget

if __name__=='__main__':
    from projexui.widgets.xtreewidget.xtreewidget import _demo
    print round(time.time()-tm, 3)
    assetList('knutsen')

    