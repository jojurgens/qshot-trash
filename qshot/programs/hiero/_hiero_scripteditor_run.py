# RUN THIS IN HIERO SCRIPT EDITOR
"""
import sys
sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
import qshot.programs.hiero._hiero_scripteditor_run
"""

import sys
import __main__
sys.path.insert(0, r'C:\qvisten_pipeline\python\py26-x64')
import MySQLdb
##import _
##
##
##sys.path.append(r'C:\qvisten_pipeline\programfiles\rv\qvisten')
##sys.path.insert(0, r'C:\qvisten_pipeline\programfiles\rv\qvisten\pyqt_py26_maya')
##print 'Added that shit'
##
##import MySQLdb
PYSIDE = False
if PYSIDE:
    from PySide import QtGui, QtCore
    __main__.QT_VERSION = 'PySide'
else:
    import _pyqt
    __main__.QT_VERSION = 'PyQt4'


import qshot.qt
print qshot.qt.__version__

def grouping_test():
    import qshot.qgrid.model
    reload(qshot.qgrid.model)
    #qshot.qgrid.model._demo(True)

QSHOT = {'gui': None, 'page': None}

def qshot(show=False):
    if QSHOT['gui']:
        QSHOT['gui'].show()
    else:
        import qshot.gui.main
        QSHOT['gui'] = qshot.gui.main.QshotWindow()
        if show:
            QSHOT['gui'].show()

        QSHOT['page'] = QSHOT['gui'].current_page()

        import hiero.ui as hiero_ui
        wm = hiero_ui.windowManager()

        page = QSHOT['page'].view().parent()
        page.setWindowTitle("q Shots")
        page.setObjectName('qshot_grid')
        wm.addWindow(page)
        QSHOT['gui'].show()
        QSHOT['gui'].hide()
    return QSHOT['gui'], QSHOT['page']

##import os, sys
##import __main__
##
##if not hasattr(__main__, 'QSCRIPTS_LOADED'):
##    if not os.getenv('USERDOMAIN', os.getenv('DOMAIN', ''))=='QVISTEN':
##        sys.path.append(r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts')
##    else:
##        sys.path.append(r'S:\pipeline\qscripts\qscripts_jj2\qscripts')
##    import install.set_paths
##    install.set_paths.main()
##
##    if 'hiero' in sys.executable.lower():
##        if not os.getenv('USERDOMAIN', os.getenv('DOMAIN', ''))=='QVISTEN':
##            sys.path.insert(0, r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\external\MySQLdb_64_py26')
##        else:
##            sys.path.insert(0, r'S:\pipeline\external\python\site-packages-64')
##
##    import qshot.programs.hiero.build_reel as reel
##    import qshot.tools.conform as conform
##
##    setattr(__main__, 'QSCRIPTS_LOADED', True)
##
##reel.build(r"N:\solan\editorial\reels\edl\solan_r03.edl", fullres=False)
##
##
##'''
##import qshot.programs.hiero.wing as wing
##reload(wing)
##
##reload(conform)
##reload(reel)
##
##edlfiles = conform.get_edlfiles()
##print '\n'.join(edlfiles)
##'''
##reload(conform)
##reload(reel)
##
##FULLRES = False
##
###reel1 = reel.build(r"N:\solan\editorial\reels\edl\solan_r01.edl", fullres=FULLRES)
###reel2 = reel.build(r"N:\solan\editorial\reels\edl\solan_r02.edl", fullres=FULLRES)
##reel3 = reel.build(r"N:\solan\editorial\reels\edl\solan_r03.edl", fullres=FULLRES)
###reel4 = reel.build(r"N:\solan\editorial\reels\edl\solan_r04.edl", fullres=FULLRES)
###reel5 = reel.build(r"N:\solan\editorial\reels\edl\solan_r05.edl", fullres=FULLRES)
