"""
https://github.com/shotgunsoftware/tk-multi-workfiles2/blob/master/python/tk_multi_workfiles/util.py
https://github.com/shotgunsoftware/tk-multi-workfiles2/blob/master/python/tk_multi_workfiles/work_files.py

https://github.com/shotgunsoftware/tk-multi-workfiles2/blob/master/LICENSE
"""
from __future__ import print_function

# Copyright (c) 2015 Shotgun Software Inc.
#
# CONFIDENTIAL AND PROPRIETARY
#
# This work is provided "AS IS" and subject to the Shotgun Pipeline Toolkit
# Source Code License included in this distribution package. See LICENSE.
# By accessing, using, copying or modifying this work you indicate your
# agreement to the Shotgun Pipeline Toolkit Source Code License. All rights
# not expressly granted therein are reserved by Shotgun Software Inc.

from __future__ import division
import sys
import gc

import qshot.config.debug2 as qsdebug
KEEP_ALIVE = []

# from C:\tank\polly\tank\install\apps\app_store\tk-multi-workfiles2\v0.7.21\python\tk_multi_workfiles\work_files.py
# from C:\tank\polly\tank\install\apps\app_store\tk-multi-workfiles2\v0.7.21\python\tk_multi_workfiles\util.py

# show_modal
# https://github.com/shotgunsoftware/tk-core/blob/c864f991bb2f7553fb9200c7b57f655be5801d66/python/tank/platform/engine.py#L1071

class GarbageMan(object):
    """Track memory and other useful debug information around a opening and
    closing a Qt widget. If debug is enabled, this will print out a list of
    monitored QObject's that aren't destroyed correctly, together with some
    Python memory/object stats.

    Note that the list of QObjects is misleading if the QApplication is set
    to close when the last window is closed and the dialog is the last
    window.

    Adapted from
    https://github.com/shotgunsoftware/tk-multi-workfiles2/blob/master/python/tk_multi_workfiles/work_files.py#L20

    You must have a Shotgun license in order to use this
    """
    def __init__(self):
        self.num_objects_before = len(gc.get_objects())
        self.bytes_before = 0
        if sys.platform == "Darwin":
            import resource
            self.bytes_before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024.0 // 1024.0

    def track_object(self, name, obj):
        monitor_qobject_lifetime(obj, name)

    def teardown(self, message_prefix=''):
        # Report any non-destroyed QObjects:
        # Note, this will usually run before the main objects have been destroyed by the
        # event loop so it's important to cross-check the output with subsequent lines.
        report_non_destroyed_qobjects()

        # cleanup and grab the post-run memory info:
        gc.collect()
        bytes_after = 0
        if sys.platform == "Darwin":
            bytes_after = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024.0 // 1024.0
        num_objects_after = len(gc.get_objects())

        # and report any difference in memory usage:
        bytes_diff = bytes_after - self.bytes_before
        obj_diff = num_objects_after - self.num_objects_before
        msg = ("Memory before: %0.2fMb, current: %0.2fMb, leaked: %0.2fMb (%d new Python objects)"
               % (self.bytes_before, bytes_after, bytes_diff, obj_diff))
        #sg_app = sgtk.platform.current_bundle()
        #sg_app.log_debug(msg)
        print(message_prefix + msg)

def dbg_info(func):
    """
    Decorator function used to track memory and other useful debug information around the file-open
    and file-save modal dialog calls.  If debug is enabled, this will print out a list of monitored
    QObject's that aren't destroyed correctly together with some Python memory/object stats.
    Note that the list of QObjects is misleading if the QApplication is set to close when the last
    window is closed and the dialog is the last window.
    """
    def wrapper(*args, **kwargs):
        """
        """
        # grab the pre-run memory info:
        num_objects_before = len(gc.get_objects())
        bytes_before = 0
        if sys.platform == "Darwin":
            import resource
            bytes_before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024.0 // 1024.0

        # run the function:
        res = func(*args, **kwargs)

        # report any non-destroyed QObjects:
        # Note, this will usually run before the main objects have been destroyed by the
        # event loop so it's important to cross-check the output with subsequent lines.
        report_non_destroyed_qobjects()

        # cleanup and grab the post-run memory info:
        gc.collect()
        bytes_after = 0
        if sys.platform == "Darwin":
            bytes_after = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024.0 // 1024.0
        num_objects_after = len(gc.get_objects())

        # and report any difference in memory usage:
        bytes_diff = bytes_after - bytes_before
        obj_diff = num_objects_after - num_objects_before
        msg = ("Memory before: %0.2fMb, current: %0.2fMb, leaked: %0.2fMb (%d new Python objects)"
               % (bytes_before, bytes_after, bytes_diff, obj_diff))
        #sg_app = sgtk.platform.current_bundle()
        #sg_app.log_debug(msg)
        print(msg)
        report_non_destroyed_qobjects()

        # return the result:
        return res
    return wrapper

# storage for any tracked qobjects
_g_monitored_qobjects = {}
_g_destroyed_qobjects = []

from functools import partial
def monitor_qobject_lifetime(obj, *x, **xx):
    """
    Debug method to help track the lifetime of a QObject derived instance.  Hooks into
    the instances destroyed signal to report when the QObject has been destroyed.
    :param obj:     The QObject instance to monitor
    :param name:    An optional name to be appended to the debug output, useful for identifying
                    a specific instance of a class.
    """
    typeString = str(type(obj)).split("'")[-2]
    if hasattr(obj, 'objectName') and obj.objectName():
        objectName = '%s <%s>' % (obj.objectName(), typeString)
    else:
        objectName = '<%s>' % typeString

    try:
        parent = obj.parent()
        if parent is not None:
            typeString = str(type(parent)).split("'")[-2]
            if hasattr(parent, 'objectName') and parent.objectName():
                parentName = '%s <%s>' % (parent.objectName(), typeString)
            else:
                parentName = '<%s>' % typeString
        else:
            parentName = '<NONE>'
    except:
        # QAbstractItemModel - and probably others doesn't have parents, but
        # it does have a `parent` method
        parentName = '<NONE>'

    global _g_monitored_qobjects
    uid = len(_g_monitored_qobjects)
    _g_monitored_qobjects[uid] = objectName

    if hasattr(obj, 'destroyed') and hasattr(obj.destroyed, 'connect'):
        obj.destroyed.connect(
            partial(_on_qobject_destroyed,obj, objectName, parentName, 0))
    else:
        print('%s has no destroyed method' % name)

def _on_qobject_destroyed(obj, objectName, parentName, uid):
    """
    Slot triggered whenever a monitored qobject is destroyed - reports to debug
    that the object was destroyed.

    :param name:    Name of the instance that was destroyed
    :param uid:     Unique id of the QObject used to look it up in the monitored list
    """
    if not parentName:
        print('DESTROYING A POOR ORPHAN: '+objectName)
    print("DESTROYED %s - parent: %s" % (objectName, parentName))
##    if qshot.qt.QT_VERSION=='PySide2':
##        # In PySide2, we get 'Internal C++ object (QLabel) already deleted'
##        # when calling obj.parent() or obj.children()
##        print("DESTROYED %s - parent: %s" % (objectName, parentName))
##    else:
##        print("DESTROYED %s - parent: %s; children: %s"
##              % (objectName, parentName, obj.children()))

    if qsdebug.PYSIDE_KEEP_ALIVE:
        # Keep a reference to all destroyed objects, to try to avoid crashes in Maya 2017
        KEEP_ALIVE.append(obj)

    global _g_monitored_qobjects
    if uid in _g_monitored_qobjects:
        del _g_monitored_qobjects[uid]
    _g_destroyed_qobjects.append((uid,str(obj)))

def report_non_destroyed_qobjects(clear_list = True):
    """
    Report any monitored QObjects that have not yet been destroyed.  Care should be taken to
    account for QObjects that are pending destruction via deleteLater signals that may be
    pending.
    :param clear_list:  If true then the list of monitored QObjects will be cleared after
                        this function has reported them.
    """
    from qshot.qt import QtGui
    qapp = QtGui.QApplication.instance()
    global _g_monitored_qobjects
    print("%d monitored QObjects have been destroyed" % len(_g_destroyed_qobjects))
    print("%d monitored QObjects have not been destroyed" % len(_g_monitored_qobjects))
    #for msg in _g_monitored_qobjects.values():
    #    print(" - %s" % msg)
##    if clear_list:
##        _g_monitored_qobjects = {}
