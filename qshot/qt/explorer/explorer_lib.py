from __future__ import print_function

import os, sys
import os.path as osp
#from qtpy.compat import to_qvariant, from_qvariant
from qshot.qt.QtCore import (QEvent, QLibraryInfo, QLocale, QObject, Qt, QTimer,
                             QTranslator, Signal, Slot)
from qshot.qt.QtGui import QIcon, QKeyEvent, QKeySequence, QPixmap
from qshot.qt.QtGui import (QAction, QApplication, QHBoxLayout, QLabel,
                            QLineEdit, QMenu, QStyle, QToolBar, QToolButton,
                            QVBoxLayout, QWidget, QFileDialog)
from qshot.qsix import unicode
from qshot.qsix import basestring
from qshot.qsix import raw_input

PY2 = sys.version[0] == '2'
PY3 = sys.version[0] == '3'
from .icon_manager import get_icon



if PY2:
    # Python 2
    input = raw_input
    getcwd = os.getcwdu
    cmp = cmp
    import string
    str_lower = string.lower
    from itertools import izip_longest as zip_longest
else:
    # Python 3
    input = input
    getcwd = os.getcwd
    def cmp(a, b):
        return (a > b) - (a < b)
    str_lower = str.lower
    from itertools import zip_longest

_ = unicode
vcs = None

class encoding:
    @classmethod
    def to_unicode_from_fs(string):
        """
        Return a unicode version of string decoded using the file system encoding.
        """
        if not is_string(string): # string is a QString
            string = to_text_string(string.toUtf8(), 'utf-8')
        else:
            if is_binary_string(string):
                try:
                    unic = string.decode(FS_ENCODING)
                except (UnicodeError, TypeError):
                    pass
                else:
                    return unic
        return string

    @classmethod
    def write(cls, text, filename, encoding='utf-8', mode='wb'):
        """
        Write 'text' to file ('filename') assuming 'encoding'
        Return (eventually new) encoding
        """
        text, encoding = encode(text, encoding)
        with open(filename, mode) as textfile:
            textfile.write(text)
        return encoding

    @classmethod
    def is_text_file(cls, filename):
        #"""
        #Test if the given path is a text-like file.
        #"""
        #try:
        #    return not is_binary(filename)
        #except (OSError, IOError):
        #    return False
        return True # oh, never mind

class misc(object):
    @classmethod
    def getcwd_or_home(cls):
        """Safe version of getcwd that will fallback to home user dir.

        This will catch the error raised when the current working directory
        was removed for an external program.
        """
        try:
            return getcwd()
        except OSError:
            debug_print("WARNING: Current working directory was deleted, "
                        "falling back to home dirertory")
            return get_home_dir()

    @classmethod
    def remove_pyc_pyo(fname):
        """Eventually remove .pyc and .pyo files associated to a Python script"""
        if osp.splitext(fname)[1] == '.py':
            for ending in ('c', 'o'):
                if osp.exists(fname+ending):
                    os.remove(fname+ending)

    @classmethod
    def rename_file(cls, source, dest):
        """
        Rename file from *source* to *dest*
        If file is a Python script, also rename .pyc and .pyo files if any
        """
        os.rename(source, dest)
        misc.remove_pyc_pyo(source)

    @classmethod
    def remove_file(cls, fname):
        """
        Remove file *fname*
        If file is a Python script, also rename .pyc and .pyo files if any
        """
        os.remove(cls, fname)
        misc.remove_pyc_pyo(fname)

    @classmethod
    def move_file(cls, source, dest):
        """
        Move file from *source* to *dest*
        If file is a Python script, also rename .pyc and .pyo files if any
        """
        import shutil
        shutil.copy(source, dest)
        remove_file(source)

    @classmethod
    def onerror(cls, function, path, excinfo):
        """Error handler for `shutil.rmtree`.

        If the error is due to an access error (read-only file), it
        attempts to add write permission and then retries.
        If the error is for another reason, it re-raises the error.

        Usage: `shutil.rmtree(path, onerror=onerror)"""
        if not os.access(path, os.W_OK):
            # Is the error an access error?
            os.chmod(path, stat.S_IWUSR)
            function(path)
        else:
            raise

class programs(object):
    @classmethod
    def start_file(cls, filename):
        """
        Generalized os.startfile for all platforms supported by Qt

        This function is simply wrapping QDesktopServices.openUrl

        Returns True if successfull, otherwise returns False.
        """
        from qtpy.QtCore import QUrl
        from qtpy.QtGui import QDesktopServices

        # We need to use setUrl instead of setPath because this is the only
        # cross-platform way to open external files. setPath fails completely on
        # Mac and doesn't open non-ascii files on Linux.
        # Fixes Issue 740
        url = QUrl()
        url.setUrl(filename)
        return QDesktopServices.openUrl(url)

# qthelpers

class SpyderAction(QAction):
    """Spyder QAction class wrapper to handle cross platform patches."""

    def __init__(self, *args, **kwargs):
        """Spyder QAction class wrapper to handle cross platform patches."""
        super(SpyderAction, self).__init__(*args, **kwargs)
        self._action_no_icon = None

        if sys.platform == 'darwin':
            self._action_no_icon = QAction(*args, **kwargs)
            self._action_no_icon.setIcon(QIcon())
            self._action_no_icon.triggered.connect(self.triggered)
            self._action_no_icon.toggled.connect(self.toggled)
            self._action_no_icon.changed.connect(self.changed)
            self._action_no_icon.hovered.connect(self.hovered)
        else:
            self._action_no_icon = self

    def __getattribute__(self, name):
        """Intercept method calls and apply to both actions, except signals."""
        attr = super(SpyderAction, self).__getattribute__(name)

        if hasattr(attr, '__call__') and name not in ['triggered', 'toggled',
                                                      'changed', 'hovered']:
            def newfunc(*args, **kwargs):
                result = attr(*args, **kwargs)
                if name not in ['setIcon']:
                    action_no_icon = self.__dict__['_action_no_icon']
                    attr_no_icon = super(QAction,
                                         action_no_icon).__getattribute__(name)
                    attr_no_icon(*args, **kwargs)
                return result
            return newfunc
        else:
            return attr

    @property
    def no_icon_action(self):
        """Return the action without an Icon."""
        return self._action_no_icon

def create_action(parent, text, shortcut=None, icon=None, tip=None,
                  toggled=None, triggered=None, data=None, menurole=None,
                  context=Qt.WindowShortcut):
    """Create a QAction"""
    action = SpyderAction(text, parent)
    if triggered is not None:
        action.triggered.connect(triggered)
    if toggled is not None:
        action.toggled.connect(toggled)
        action.setCheckable(True)
    if icon is not None:
        if is_text_string(icon):
            icon = get_icon(icon)
        action.setIcon(icon)
    if tip is not None:
        action.setToolTip(tip)
        action.setStatusTip(tip)
    if data is not None:
        action.setData(to_qvariant(data))
    if menurole is not None:
        action.setMenuRole(menurole)

    # Workround for Mac because setting context=Qt.WidgetShortcut
    # there doesn't have any effect
    if sys.platform == 'darwin':
        action._shown_shortcut = None
        if context == Qt.WidgetShortcut:
            if shortcut is not None:
                action._shown_shortcut = shortcut
            else:
                # This is going to be filled by
                # main.register_shortcut
                action._shown_shortcut = 'missing'
        else:
            if shortcut is not None:
                action.setShortcut(shortcut)
            action.setShortcutContext(context)
    else:
        if shortcut is not None:
            action.setShortcut(shortcut)
        action.setShortcutContext(context)

    return action

def add_actions(target, actions, insert_before=None):
    """Add actions to a QMenu or a QToolBar."""
    previous_action = None
    target_actions = list(target.actions())
    if target_actions:
        previous_action = target_actions[-1]
        if previous_action.isSeparator():
            previous_action = None
    for action in actions:
        if (action is None) and (previous_action is not None):
            if insert_before is None:
                target.addSeparator()
            else:
                target.insertSeparator(insert_before)
        elif isinstance(action, QMenu):
            if insert_before is None:
                target.addMenu(action)
            else:
                target.insertMenu(insert_before, action)
        elif isinstance(action, QAction):
            if isinstance(action, SpyderAction):
                if isinstance(target, QMenu) or not isinstance(target, QToolBar):
                    try:
                        action = action.no_icon_action
                    except RuntimeError:
                        continue
            if insert_before is None:
                # This is needed in order to ignore adding an action whose
                # wrapped C/C++ object has been deleted. See issue 5074
                try:
                    target.addAction(action)
                except RuntimeError:
                    continue
            else:
                target.insertAction(insert_before, action)
        previous_action = action

def file_uri(fname):
    """Select the right file uri scheme according to the operating system"""
    if os.name == 'nt':
        # Local file
        if re.search(r'^[a-zA-Z]:', fname):
            return 'file:///' + fname
        # UNC based path
        else:
            return 'file://' + fname
    else:
        return 'file://' + fname

def create_plugin_layout(tools_layout, main_widget=None):
    """
    Returns a layout for a set of controls above a main widget. This is a
    standard layout for many plugin panes (even though, it's currently
    more often applied not to the pane itself but with in the one widget
    contained in the pane.

    tools_layout: a layout containing the top toolbar
    main_widget: the main widget. Can be None, if you want to add this
        manually later on.
    """
    layout = QVBoxLayout()
    layout.setContentsMargins(0, 0, 0, 0)
    spacing = calc_tools_spacing(tools_layout)
    if spacing is not None:
        layout.setSpacing(spacing)

    layout.addLayout(tools_layout)
    if main_widget is not None:
        layout.addWidget(main_widget)
    return layout

def calc_tools_spacing(tools_layout):
    """
    Return a spacing (int) or None if we don't have the appropriate metrics
    to calculate the spacing.

    We're trying to adapt the spacing below the tools_layout spacing so that
    the main_widget has the same vertical position as the editor widgets
    (which have tabs above).

    The required spacing is

        spacing = tabbar_height - tools_height + offset

    where the tabbar_heights were empirically determined for a combination of
    operating systems and styles. Offsets were manually adjusted, so that the
    heights of main_widgets and editor widgets match. This is probably
    caused by a still not understood element of the layout and style metrics.
    """
    metrics = {  # (tabbar_height, offset)
        'nt.fusion': (32, 0),
        'nt.windowsvista': (21, 3),
        'nt.windowsxp': (24, 0),
        'nt.windows': (21, 3),
        'posix.breeze': (28, -1),
        'posix.oxygen': (38, -2),
        'posix.qtcurve': (27, 0),
        'posix.windows': (26, 0),
        'posix.fusion': (32, 0),
    }
    qapp = QApplication.instance()
    if hasattr(qapp, 'style'):
        style_name = qapp.style().property('name')
        key = '%s.%s' % (os.name, style_name)
    else:
        # Maya 2020 doesnt have it at least
        key = '%s.%s' % (os.name, 'style')

    if key in metrics:
        tabbar_height, offset = metrics[key]
        tools_height = tools_layout.sizeHint().height()
        spacing = tabbar_height - tools_height + offset
        return max(spacing, 0)

def getexistingdirectory(parent=None, caption='', basedir='',
                         options=QFileDialog.ShowDirsOnly):
    """Wrapper around QtGui.QFileDialog.getExistingDirectory static method
    Compatible with PyQt >=v4.4 (API #1 and #2) and PySide >=v1.0"""
    # Calling QFileDialog static method
    if sys.platform == "win32":
        # On Windows platforms: redirect standard outputs
        _temp1, _temp2 = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = None, None
    try:
        result = QFileDialog.getExistingDirectory(parent, caption, basedir,
                                                  options)
    finally:
        if sys.platform == "win32":
            # On Windows platforms: restore standard outputs
            sys.stdout, sys.stderr = _temp1, _temp2
    if not is_text_string(result):
        # PyQt API #1
        result = to_text_string(result)
    return result


def getsavefilename(parent=None, caption='', basedir='', filters='',
                    selectedfilter='', options=None):
    """Wrapper around QtGui.QFileDialog.getSaveFileName static method
    Returns a tuple (filename, selectedfilter) -- when dialog box is canceled,
    returns a tuple of empty strings
    Compatible with PyQt >=v4.4 (API #1 and #2) and PySide >=v1.0"""
    return _qfiledialog_wrapper('getSaveFileName', parent=parent,
                                caption=caption, basedir=basedir,
                                filters=filters, selectedfilter=selectedfilter,
                                options=options)

def get_home_dir():
    """
    Return user home directory
    """
    try:
        # expanduser() returns a raw byte string which needs to be
        # decoded with the codec that the OS is using to represent
        # file paths.
        path = encoding.to_unicode_from_fs(osp.expanduser('~'))
    except Exception:
        path = ''

    if osp.isdir(path):
        return path
    else:
        # Get home from alternative locations
        for env_var in ('HOME', 'USERPROFILE', 'TMP'):
            # os.environ.get() returns a raw byte string which needs to be
            # decoded with the codec that the OS is using to represent
            # environment variables.
            path = encoding.to_unicode_from_fs(os.environ.get(env_var, ''))
            if osp.isdir(path):
                return path
            else:
                path = ''

        if not path:
            raise RuntimeError('Please set the environment variable HOME to '
                               'your user/home directory path so Spyder can '
                               'start properly.')

def to_binary_string(obj, encoding=None):
    """Convert `obj` to binary string (bytes in Python 3, str in Python 2)"""
    if PY2:
        # Python 2
        if encoding is None:
            return str(obj)
        else:
            return obj.encode(encoding)
    else:
        # Python 3
        return bytes(obj, 'utf-8' if encoding is None else encoding)


def is_text_string(obj):
    """Return True if `obj` is a text string, False if it is anything else,
    like binary data (Python 3) or QString (Python 2, PyQt API #1)"""
    if PY2:
        # Python 2
        return isinstance(obj, basestring)
    else:
        # Python 3
        return isinstance(obj, str)

def to_text_string(obj, encoding=None):
    """Convert `obj` to (unicode) text string"""
    if PY2:
        if isinstance(obj, unicode):
            return obj
        # Python 2
        if encoding is None:
            return unicode(obj)
        else:
            return unicode(obj, encoding)
    else:
        # Python 3
        if encoding is None:
            return str(obj)
        elif isinstance(obj, str):
            # In case this function is not used properly, this could happen
            return obj
        else:
            return str(obj, encoding)
