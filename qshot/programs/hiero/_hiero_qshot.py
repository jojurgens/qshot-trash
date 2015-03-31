import os, sys # sys.version
import __main__
sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
sys.path.append(r'S:\pipeline\external\python\site-packages-py26-64')
sys.path.append(r'C:\qvisten_pipeline\programfiles\rv\qvisten')
sys.path.insert(0, r'C:\qvisten_pipeline\programfiles\rv\qvisten\pyqt_py26_maya')
print 'Added that shit'

import MySQLdb

if 0:
    import sip
    sip.setapi(u'QDate', 2)
    sip.setapi(u'QDateTime', 2)
    sip.setapi(u'QString', 2)
    sip.setapi(u'QTextStream', 2)
    sip.setapi(u'QTime', 2)
    sip.setapi(u'QUrl', 2)
    sip.setapi(u'QVariant', 2)
    from PyQt4 import QtGui, QtCore
    __main__.QT_VERSION = 'PyQt4'
else:
    from PySide import QtGui, QtCore
    __main__.QT_VERSION = 'PySide'

import qshot.qt
print qshot.qt.__version__

import qshot.gui.main
QSHOT = qshot.gui.main.QshotWindow()
#QSHOT.show()

QPAGE = QSHOT.current_page()

import hiero.ui as hiero_ui
wm = hiero_ui.windowManager()

page = QPAGE.view().parent()
page.setWindowTitle("Qshot CutList")
page.setObjectName('qshot_cutlist')
wm.addWindow(page)

sideBar = QPAGE.sidebar
sideBar.setWindowTitle("q Search")
sideBar.setObjectName( 'qshot_search')
wm.addWindow(sideBar)

grid = QPAGE.view().parent()
grid.setWindowTitle("q Shots")
grid.setObjectName('qshot_grid')
wm.addWindow(grid)

notes = QPAGE.note_widget
notes.setWindowTitle('q Notes')
notes.setObjectName('qshot_notes')
wm.addWindow(notes)

explore = QPAGE.sub_tabs.tabs['Explore']
explore.setWindowTitle('q File Browser')
explore.setObjectName('qshot_explore')
wm.addWindow(explore)

versions = QPAGE.sub_tabs.tabs['Version']
versions.setWindowTitle('q Versions')
versions.setObjectName('qshot_shot_versions')
wm.addWindow(versions)

tasks = QPAGE.sub_tabs.tabs['Task']
tasks.setWindowTitle('q Tasks')
tasks.setObjectName('qshot_shot_tasks')
wm.addWindow(tasks)


"""
sys.path.insert(0,r'S:\PYTHON_PIPELINE\westernx\remotecontrol')
sys.path.insert(1,r'S:\PYTHON_PIPELINE\westernx\uitools')
import remotecontrol.interpreter
>>> thread = remotecontrol.interpreter.spawn(('', 12345))
"""

##
##
##    QSHOT.signal_main_view_selection_changed.connect(lambda *x: view_selection_changed(QSHOT, *x))
##    QSHOT.signal_after_view_selection_changed.connect(lambda *x: after_view_selection_changed(QSHOT, *x))
##    QSHOT.signal_view_doubleclicked.connect(lambda *x: view_doubleclicked(QSHOT, *x))
##
##    if hiero_ui:
##        wm = hiero_ui.windowManager()
##        wm.addWindow(sideBar)
##        wm.addWindow(grid)
##        wm.addWindow(notes)
##        print 'SETUP QSHOT DONE'
##    else:
##        from qshot.qt import QtGui
##        app = QtGui.QApplication([])
##        #app.dark = True
##        QSHOT.show()
##        app.exec_()
##
##
##
##
##
##
##QPAGE = QSHOT.current_page()
##QSHOT.set_page(QSHOT.config_global.initial_project,'Task')
##
##
##
##
##import qshot.programs.hiero.wing as wing
##wing.wingdbstub.Ensure()
##
##
##import qshot.gui.main
##
##
##
##reload(qshot.gui.main)
##import qshot.entities.task.page.task_sidebar as task_sidebar
##import qshot.programs.hiero.hiero_qshot as hq
##reload(hq)
##hq.qshot_gui()
##
##
##PROJECT, CLIPBIN, SEQUENCE, TRACK = hq.setup_shit()
##"""
##
##"""
##import hiero.core as hc
##def setup_shit():
##    project =  hc.newProject()
##    clipsBin = project.clipsBin()
##
##    # create the sequence
##    sequence = hc.Sequence('qshot')
##    clipsBin.addItem(hc.BinItem(sequence))
##    track = hc.VideoTrack('qshot_1')
##    sequence.addTrack(track)
##
##    return project, clipsBin, sequence, track
##
##PROJECT, CLIPBIN, SEQUENCE, TRACK = setup_shit()
##
##name = 'q003.0_s006.0_anim_v001'
##path = r'N:\rulletrappen\footage\q003.0\shots\q003.0_s006.0\output_anim\v001\q003.0_s006.0_anim_v001.%04d.jpg'
##start = 2301
##end = 2559
##cut_in, cut_out = 0, (end-start)
##edit_in, edit_out = 0, (end-start)
##
##
##mediasource = hc.MediaSource(path)
##clip = hc.Clip(mediasource)
##CLIPBIN.addItem(hc.BinItem(clip))
##
##trackItem = TRACK.createTrackItem(name)
##trackItem.setSource(clip)
##
##trackItem.setSourceIn(cut_in)
##trackItem.setSourceOut(cut_out)
##trackItem.setTimelineIn(edit_in)
##trackItem.setTimelineOut(edit_out)
##SEQUENCE.setOutTime(edit_out)
##
##
##TRACK.addTrackItem(trackItem)
##
##dir(TRACK)
##"""
##
##import qshot.gui.main
##try:
##    import hiero.core as hc
##    import hiero.ui as hiero_ui
##except:
##    import qshot.programs.hiero._dummy_hiero as hc
##    hiero_ui = None
##
##
##def setup_shit():
##    project =  hc.newProject()
##    clipsBin = project.clipsBin()
##
##    # create the sequence
##    sequence = hc.Sequence('qshot')
##    clipsBin.addItem(hc.BinItem(sequence))
##    track = hc.VideoTrack('qshot_1')
##    sequence.addTrack(track)
##
##    return project, clipsBin, sequence, track
##
##
##
##def qshot_gui():
##    QSHOT = qshot.gui.main.QshotWindow()
##    QPAGE = QSHOT.current_page()
##
##    sideBar = QPAGE.sidebar
##    sideBar.setWindowTitle("Qshot Search")
##    sideBar.setObjectName( 'qshot_search')
##
##    grid = QPAGE.view().parent()
##    grid.setWindowTitle("Qshot Grid")
##    grid.setObjectName('qshot_grid')
##
##    notes = QPAGE.note_widget
##    notes.setWindowTitle('Qshot Notes')
##    notes.setObjectName('qshot_notes')
##
##    QSHOT.signal_main_view_selection_changed.connect(lambda *x: view_selection_changed(QSHOT, *x))
##    QSHOT.signal_after_view_selection_changed.connect(lambda *x: after_view_selection_changed(QSHOT, *x))
##    QSHOT.signal_view_doubleclicked.connect(lambda *x: view_doubleclicked(QSHOT, *x))
##
##    if hiero_ui:
##        wm = hiero_ui.windowManager()
##        wm.addWindow(sideBar)
##        wm.addWindow(grid)
##        wm.addWindow(notes)
##        print 'SETUP QSHOT DONE'
##    else:
##        from qshot.qt import QtGui
##        app = QtGui.QApplication([])
##        #app.dark = True
##        QSHOT.show()
##        app.exec_()
##
##def view_selection_changed(gui, page, view, data):
##    print 'view_selection_changed', (page, view, len(data))
##def after_view_selection_changed(gui, page, view, data):
##    print 'after_view_selection_changed', (page, view, len(data))
##
##def view_doubleclicked(gui, *x):
##    print 'view_doubleclicked'
##    tasks = gui.current_page().get_selected_entities()
##    task = tasks[0]
##    step = task['step']
##    if step in ('layout','block') and task['projectname']=='rulletrappen':
##        step = 'anim'
##
##    from qshot.sql.model import Version
##    versions = Version.find(Version.shot_id==task['shot_id'],
##                            Version.step==step)
##    version = versions[0]
##    footage = version.pathXX()
##    add_clip(version.pathXX(), version.source_in, version.source_out)
##
##
##def add_clip(path, start, end):
##    print("add_clip(r'%s', %s, %s)" % (path, start, end))
##    mediasource = hc.MediaSource(path)
##    clip = hc.Clip(mediasource)
##    CLIPBIN.addItem(hc.BinItem(clip))
##
##    trackItem = TRACK.createTrackItem('FATAL_FITTE')
##    TRACK.addTrackItem(trackItem)
##    trackItem.setSource(clip)
##
##    start_normalized, end_normalized = 0, end-start
##    trackItem.setSourceIn(start)
##    trackItem.setSourceOut(end)
##    trackItem.setTimelineIn(start)
##    trackItem.setTimelineOut(end)
##    SEQUENCE.setOutTime(end)
##
##if __name__=='__main__':
##    qshot_gui()



"""
"""
import sys
sys.path.append(r'C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_2')
sys.path.append(r'S:\pipeline\external\python\site-packages-py26-64')
sys.path.append(r'S:\pipeline\external\python\site-packages')
import qshot.api.shot as api_shot
shots = api_shot.find(project='rulletrappen', master_versions='comp')
"""

import hiero.core as hc
name = 'rulletrappen'

project = hc.newProject()
clipsBin = project.clipsBin()
sequence = hc.Sequence(name)
clipsBin.addItem(hc.BinItem(sequence))
videoTrack = hc.VideoTrack(name)
sequence.addTrack(videoTrack)
bin = hc.Bin(name+' bin')
clipsBin.addItem(bin)
mainBin = bin

seqnames = sorted(set([s.seqname for s in shots]))

bins = {}
for seqname in seqnames:
    bins[seqname] = hc.Bin(seqname)
    mainBin.addItem(bins[seqname])


mediasources, clips = {},[]

#shot =  shots[0]
offset = 0
prev_seq = 'q001.0'
for i, shot in enumerate(shots):
    if not shot.version_latest:
        continue
    if shot.seqname != prev_seq:
        offset += shots[-i].edit_out
        prev_seq = shot.seqname
    #print shot.code, shot.edit_in, shot.edit_out, '-', shot.cut_in, shot.cut_out
    path =  shot.version_latest.pathXX()
    mediaSource = hc.MediaSource(path.replace('.jpg','.dpx').replace('.jpeg','.dpx'))
    clip = hc.Clip(mediaSource)
    bin = bins[shot['seqname']]
    bin.addItem(hc.BinItem(clip))

    trackItem = videoTrack.createTrackItem(shot['code'])
    trackItem.setSource(clip)

    offset += shot['cut_duration']

    """
    trackItem.setSourceIn(   offset + int(shot['edit_in']))
    trackItem.setSourceOut(  offset + int(shot['edit_out']))
    trackItem.setTimelineIn( int(shot['cut_in']))
    trackItem.setTimelineOut(int(shot['cut_out']))
    """
    trackItem.setSourceIn(   int(shot['cut_in']))
    trackItem.setSourceOut(  int(shot['cut_out']-1))
    trackItem.setTimelineIn( offset + int(shot['edit_in']))
    trackItem.setTimelineOut(offset + int(shot['edit_out'])-1)

    videoTrack.addTrackItem(trackItem)
    print shot.code, shot.edit_in, shot.edit_out, '-', shot.cut_in, shot.cut_out
"""