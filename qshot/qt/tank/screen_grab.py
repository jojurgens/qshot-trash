# Copyright (c) 2015 Shotgun Software Inc.
#
# CONFIDENTIAL AND PROPRIETARY
#
# This work is provided "AS IS" and subject to the Shotgun Pipeline Toolkit
# Source Code License included in this distribution package. See LICENSE.
# By accessing, using, copying or modifying this work you indicate your
# agreement to the Shotgun Pipeline Toolkit Source Code License. All rights
# not expressly granted therein are reserved by Shotgun Software Inc.
from  __future__ import division
import tempfile
import sys
import os

"""
TODO: ui PySide signals:
if QtGui.PYSIDE:
    self.buttonBox.accepted.connect(Dialog.accept)
    self.buttonBox.rejected.connect(Dialog.reject)
else:
    QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("accepted()")), Dialog.accept)
    QtCore.QObject.connect(self.buttonBox, QtCore.SIGNAL(_fromUtf8("rejected()")), Dialog.reject)
"""
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
# import sgtk


def CRASH(x):
    print x


class ScreenGrabber(QtGui.QDialog):
    """
    A transparent tool dialog for selecting an area (QRect) on the screen.

    This tool does not by itself perform a screen capture. The resulting
    capture rect can be used (e.g. with the get_desktop_pixmap function) to
    blit the selected portion of the screen into a pixmap.
    """

    def __init__(self, parent, restrict_1_1, restrict_16_9):
        """
        Constructor
        """
        assert parent is not None
        CRASH('ScreenGrabber 1 - restrict_1_1:%s, restrict_16_9:%s' % (restrict_1_1, restrict_16_9))
        super(ScreenGrabber, self).__init__(parent)
        self._restrict_1_1 = restrict_1_1
        self._restrict_16_9 = restrict_16_9

        self._opacity = 2
        self._click_pos = None
        self._capture_rect = QtCore.QRect()

        CRASH('ScreenGrabber 2')
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint |
                            QtCore.Qt.WindowStaysOnTopHint |
                            QtCore.Qt.CustomizeWindowHint |
                            QtCore.Qt.Tool)
        CRASH('ScreenGrabber 3')
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.setCursor(QtCore.Qt.CrossCursor)
        self.setMouseTracking(True)

        desktop = QtGui.QApplication.instance().desktop()
        desktop.resized.connect(self._fit_screen_geometry)
        desktop.screenCountChanged.connect(self._fit_screen_geometry)
        CRASH('ScreenGrabber 4')
        self.address = hex(id(self)).upper().replace('X', 'x')

    @property
    def capture_rect(self):
        """
        The resulting QRect from a previous capture operation.
        """
        return self._capture_rect

    def paintEvent(self, event):
        """
        Paint event
        """
        # Convert click and current mouse positions to local space.
        mouse_pos = self.mapFromGlobal(QtGui.QCursor.pos())
        click_pos = None
        if self._click_pos is not None:
            click_pos = self.mapFromGlobal(self._click_pos)

        painter = QtGui.QPainter(self)

        # Draw background. Aside from aesthetics, this makes the full
        # tool region accept mouse events.
        painter.setBrush(QtGui.QColor(0, 0, 0, self._opacity))
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawRect(event.rect())

        # Clear the capture area
        if click_pos is not None:
            if self._restrict_16_9:# or _controlKeyDown():
                capture_rect = QtCore.QRect(click_pos.x(),
                                            click_pos.y(),
                                            mouse_pos.x()-click_pos.x(),
                                            ((mouse_pos.x()-click_pos.x())/16)*9)
            elif self._restrict_1_1:
                capture_rect = QtCore.QRect(click_pos.x(),
                                            click_pos.y(),
                                            mouse_pos.x()-click_pos.x(),
                                            mouse_pos.x()-click_pos.x())
            else:
                capture_rect = QtCore.QRect(click_pos, mouse_pos)

            painter.setCompositionMode(QtGui.QPainter.CompositionMode_Clear)
            painter.drawRect(capture_rect)
            painter.setCompositionMode(QtGui.QPainter.CompositionMode_SourceOver)

        pen = QtGui.QPen(QtGui.QColor(255, 255, 255, 64), 1, QtCore.Qt.DotLine)
        painter.setPen(pen)

        # Draw cropping markers at click position
        if click_pos is not None:
            painter.drawLine(event.rect().left(), click_pos.y(),
                             event.rect().right(), click_pos.y())
            painter.drawLine(click_pos.x(), event.rect().top(),
                             click_pos.x(), event.rect().bottom())

        # Draw cropping markers at current mouse position
        # todo: Maybe draw them at 1:1 and/or 16:9
        painter.drawLine(event.rect().left(), mouse_pos.y(),
                         event.rect().right(), mouse_pos.y())
        painter.drawLine(mouse_pos.x(), event.rect().top(),
                         mouse_pos.x(), event.rect().bottom())

        # paint address
##        pen = QtGui.QPen(QtGui.QColor('yellow'))
##        painter.setPen(pen)
##        painter.drawText(11,11,111,111, Qt.AlignLeft|Qt.AlignTop, self.address)

##        if click_pos is not None:
##            pen = QtGui.QPen(QtGui.QColor('yellow'))
##            painter.setPen(pen)
##            text = 'mouse: %s, click: %s, capture: %s, y:%s,h:%s' \
##                % (mouse_pos, click_pos, capture_rect, capture_rect.y(),capture_rect.height())
####            w,h = (capture_rect.width(),capture_rect.height())
####            if w < 0:
####                w = w * -1
####            if h < 0:
####                h = h * -1
####            text = '%s - %s x %s - %s' % (capture_rect, w,h, round(w/h, 3))
##            text = text.replace('PyQt4.QtCore','')
##
##            textRect = QtCore.QRect(click_pos.x()+5, click_pos.y()-30,
##                                    click_pos.x()+5, event.rect().bottom())
##            if capture_rect.width()>0 and capture_rect.height()<0:
##                painter.setPen(pen)
##                textRect = QtCore.QRect(click_pos.x()+5, click_pos.y()+10,
##                                        click_pos.x()+5, event.rect().bottom())
##
##            painter.drawText(textRect, Qt.AlignLeft|Qt.AlignTop, text)

    def keyPressEvent(self, event):
        """
        Key press event
        """
        # for some reason I am not totally sure about, it looks like
        # pressing escape while this dialog is active crashes Maya.
        # I tried subclassing closeEvent, but it looks like the crashing
        # is triggered before the code reaches this point.
        # by sealing the keypress event and not allowing any further processing
        # of the escape key (or any other key for that matter), the
        # behaviour can be successfully avoided.

        # TODO: See if we can get the behacior with hitting escape back
        # maybe by manually handling the closing of the window? I tried
        # some obvious things and weren't successful, but didn't dig very
        # deep as it felt like a nice-to-have and not a massive priority.

        # Qshot todo: How to get that control key state has changed
        pass

    def mousePressEvent(self, event):
        """
        Mouse click event
        """
        CRASH('ScreenGrabber.mousePressEvent 1')
        if event.button() == QtCore.Qt.LeftButton:
            # Begin click drag operation
            self._click_pos = event.globalPos()
        CRASH('ScreenGrabber.mousePressEvent 2')

    def mouseReleaseEvent(self, event):
        """
        Mouse release event
        """
        CRASH('ScreenGrabber.mouseReleaseEvent 1')
        if event.button() == QtCore.Qt.LeftButton and self._click_pos is not None:
            # End click drag operation and commit the current capture rect
            if self._restrict_16_9:
                click_pos = self._click_pos
                mouse_pos = QtGui.QCursor.pos()
                self._capture_rect = QtCore.QRect(click_pos.x(), click_pos.y(),
                                                  mouse_pos.x()-click_pos.x(),
                                                  ((mouse_pos.x()-click_pos.x())/16)*9)
            else:
                self._capture_rect = QtCore.QRect(self._click_pos,
                                                  event.globalPos()).normalized()
            self._click_pos = None
        CRASH('ScreenGrabber.mouseReleaseEvent 2')
        self.close()
        CRASH('ScreenGrabber.mouseReleaseEvent 3')

    def mouseMoveEvent(self, event):
        """
        Mouse move event
        """
        self.repaint()

    def showEvent(self, event):
        """
        Show event
        """
        self._fit_screen_geometry()
        # Start fade in animation
        fade_anim = QtCore.QPropertyAnimation(self, "_opacity_anim_prop", self)
        fade_anim.setStartValue(self._opacity)
        fade_anim.setEndValue(127)
        fade_anim.setDuration(75)
        fade_anim.setEasingCurve(QtCore.QEasingCurve.OutCubic)
        fade_anim.start(QtCore.QAbstractAnimation.DeleteWhenStopped)

    def _set_opacity(self, value):
        """
        Animation callback for opacity
        """
        self._opacity = value
        self.repaint()

    def _get_opacity(self):
        """
        Animation callback for opacity
        """
        return self._opacity

    _opacity_anim_prop = QtCore.Property(int, _get_opacity, _set_opacity)

    def _fit_screen_geometry(self):
        # Compute the union of all screen geometries, and resize to fit.
        desktop = QtGui.QApplication.instance().desktop()
        workspace_rect = QtCore.QRect()
        for i in range(desktop.screenCount()):
            workspace_rect = workspace_rect.united(desktop.screenGeometry(i))
        self.setGeometry(workspace_rect)




class ExternalCaptureThread(QtCore.QThread):
    """
    Wrap external screenshot call in a thread just to be on the safe side!
    This helps avoid the os thinking the application has hung for
    certain applications (e.g. Softimage on Windows)
    """
    def __init__(self, path):
        """
        :param path: Path to write the screenshot to
        """
        QtCore.QThread.__init__(self)
        self._path = path
        self._error = None

    @property
    def error_message(self):
        """
        Error message generated during capture, None if success
        """
        return self._error

    def run(self):
        CRASH('ExternalCaptureThread.run 1')
        try:
            if sys.platform == "darwin":
                # use built-in screenshot command on the mac
                ret_code = os.system("screencapture -m -i -s %s" % self._path)
                if ret_code != 0:
                    raise sgtk.TankError("Screen capture tool returned error code %s" % ret_code)

            elif sys.platform == "linux2":
                # use image magick
                ret_code = os.system("import %s" % self._path)
                if ret_code != 0:
                    raise sgtk.TankError("Screen capture tool returned error code %s. "
                                         "For screen capture to work on Linux, you need to have "
                                         "the imagemagick 'import' executable installed and "
                                         "in your PATH." % ret_code)

            else:
                raise sgtk.TankError("Unsupported platform.")
        except Exception, e:
            self._error = str(e)

def _external_screenshot():
    """
    Use an external approach for grabbing a screenshot.
    Linux and macosx support only.

    :returns: Captured image
    :rtype: :class:`~PySide.QtGui.QPixmap`
    """
    CRASH('_external_screenshot 1')
    output_path = tempfile.NamedTemporaryFile(suffix=".png",
                                              prefix="screencapture_",
                                              delete=False).name

    pm = None
    try:
        # do screenshot with thread so we don't block anything
        CRASH('_external_screenshot 2')
        screenshot_thread = ExternalCaptureThread(output_path)
        CRASH('_external_screenshot 3')
        screenshot_thread.start()
        CRASH('_external_screenshot 4')
        while not screenshot_thread.isFinished():
            screenshot_thread.wait(100)
            CRASH('_external_screenshot 5')
            QtGui.QApplication.processEvents()
            CRASH('_external_screenshot 6')

        if screenshot_thread.error_message:
            raise sgtk.TankError("Failed to capture "
                                 "screenshot: %s" % screenshot_thread.error_message)

        # load into pixmap:
        CRASH('_external_screenshot 7')
        pm = QtGui.QPixmap(output_path)
        CRASH('_external_screenshot 8')
    finally:
        # remove the temporary file
        CRASH('_external_screenshot 9')
        if output_path and os.path.exists(output_path):
            os.remove(output_path)
        CRASH('_external_screenshot 10')

    return pm



def get_desktop_pixmap(rect):
    """
    Performs a screen capture on the specified rectangle.

    :param rect: Rectangle to capture
    :type rect: :class:`~PySide.QtCore.QRect`
    :returns: Captured image
    :rtype: :class:`~PySide.QtGui.QPixmap`
    """
    CRASH('get_desktop_pixmap 7')
    desktop = QtGui.QApplication.instance().desktop()
    result = QtGui.QPixmap.grabWindow(desktop.winId(), rect.x(), rect.y(),
                                      rect.width(), rect.height())
    CRASH('get_desktop_pixmap 7')
    return result

def screen_capture(restrict_1_1=False, restrict_16_9=False):
    """
    Modally displays the screen capture tool.

    :returns: Captured screen
    :rtype: :class:`~PySide.QtGui.QPixmap`
    """

    if sys.platform in ["linux2", "darwin"]:
        # there are known issues with the QT based screen grabbing
        # on linux - some distros don't have a X11 compositing manager
        # so transparent windows aren't supported. With macosx there
        # are known issues with some multi-diplay setups. In both
        # these cases, fall back onto a traditional approach where
        # an external application is used to grab the screenshot.
        return _external_screenshot()
    else:
        tool = ScreenGrabber(None, restrict_1_1, restrict_16_9)
        tool.exec_()
        return get_desktop_pixmap(tool.capture_rect)


def screen_capture_file(output_path=None):
    """
    Modally display the screen capture tool, saving to a file.

    :param output_path: Path to save to. If no path is specified,
                        a temp path is generated.
    :returns: path where screenshot was saved.
    """

    if output_path is None:
        output_path = tempfile.NamedTemporaryFile(suffix=".png",
                                                  prefix="screencapture_",
                                                  delete=False).name
    pixmap = screen_capture()
    pixmap.save(output_path)
    return output_path


# custom qshot class:
class ScreenGrabButton(QtGui.QPushButton):
    startGrab = QtCore.Signal()
    endGrab = QtCore.Signal()
    grabbedImage = QtCore.Signal(str)
    enterKeyPressed = QtCore.Signal()

    def __init__(self, parent,
                 restrict_1_1=False, restrict_16_9=False):
        super(ScreenGrabButton, self).__init__(parent)
        self.setFlat(True)
        self._screenGrabbers = []
        #self.setText('Capture Screen')
        #self.setFixedSize(150,150)
        self.clicked.connect(lambda *x: self.capture())

        self._restrict_1_1 = restrict_1_1
        self._restrict_16_9 = restrict_16_9
##        self._before_capture = None
##        self._after_capture = None

        if not parent:
            self._hideParent = False

    def capture(self):
        CRASH('ScreenGrabButton.capture 1')

        # shitty aspect ration hack, just get it from parent dialog
        self._restrict_1_1  = self.parent()._gui.aspect_1_1.isChecked()
        self._restrict_16_9 = self.parent()._gui.aspect_16_9.isChecked()

        self.startGrab.emit()
####        if self._before_capture:
####            self._before_capture()
####        #else:
##		#self.hide()
##		CRASH('ScreenGrabButton.capture 2')
##		self.capturedPixmap = screen_capture(self._restrict_1_1,
##				                             self._restrict_16_9)
##		CRASH('ScreenGrabButton.capture 3')
##		#if self._hideParent:
##		#    self.parent().show()
##		#else:
##		CRASH('ScreenGrabButton.capture 4')


        tool = ScreenGrabber(self, self._restrict_1_1, self._restrict_16_9)
        self._screenGrabbers.append(tool)
        CRASH('EXEC screengrabbber start')
        tool.exec_()
        CRASH('EXEC screengrabbber done')
        self.capturedPixmap = get_desktop_pixmap(tool.capture_rect)
##		self.capturedPixmap = screen_capture(self._restrict_1_1,
##				                             self._restrict_16_9)
        CRASH('ScreenGrabButton.capture 3')


        self.endGrab.emit()
        #self.show()
##        if self._after_capture:
##            self._after_capture()

        import tempfile, datetime, socket, os
        tempdir =  tempfile.gettempdir()
        filepath = '%s/screengrab__%s_%s_%s.png' \
            % (tempfile.gettempdir(),
               qshot.USERNAME,
               socket.gethostname(),
               datetime.datetime.now().strftime('%Y-%m-%d_%H.%M.%S'))

        CRASH('ScreenGrabButton.capture 5')
        self.capturedPixmap.save(filepath, 'png')
        CRASH('ScreenGrabButton.capture 6')
        self.grabbedImage.emit(filepath)
        CRASH('ScreenGrabButton.capture 7')
        self.setImage(self.capturedPixmap)
        CRASH('ScreenGrabButton.capture 8')


    def setImage(self, pixmap):
        #if self._restrict_16_9:
        scale = (260,146)

        scaled = pixmap.scaled(scale[0],scale[1],
                               QtCore.Qt.KeepAspectRatio,
                               QtCore.Qt.SmoothTransformation)
        icon = QtGui.QIcon(scaled)
        self.setIcon(icon)
        self.setText('')
        self.setIconSize(QtCore.QSize(*scale))

    def keyPressEvent(self, event):
        """
        Swallow key presses, so that they only act on the parent dialog"""
        print 'BUTTON key event',event.key()
        if event.key() in (Qt.Key_Enter, Qt.Key_Return):
            if QtGui.QApplication.keyboardModifiers() & Qt.ControlModifier:
                self.capture()
            else:
                self.enterKeyPressed.emit()
        else:
            super(ScreenGrabButton, self).keyPressEvent(event)

def _controlKeyDown():
    # not implemented, so just booger banana
    return True
    if QtGui.QApplication.keyboardModifiers() & Qt.ControlModifier:
        return True
    return False


class ScreenGrabDialog(QtGui.QDialog):
    grabbedImages = QtCore.Signal(list)
    _saveFile = None
    def __init__(self, parent,
                 restrict_1_1 = False,
                 restrict_16_9 = False,
                 saveFile = True,
                 showTextEdit = False,
                 showAspectRationCheckBoxes=True,
                 showSaveFileOption = qshot.EXECUTABLE=='maya'):
        super(ScreenGrabDialog, self).__init__(parent)
        self._images = []
        self._restrict_1_1  = restrict_1_1
        self._restrict_16_9 = restrict_16_9
        self.__class__._saveFile = saveFile

        import qshot.ui.screengrab_dialog_ui
        self._gui = qshot.ui.screengrab_dialog_ui.Ui_Dialog()
        self._gui.setupUi(self)

        if restrict_16_9:
			self._gui.aspect_16_9.setChecked(True)
		elif restrict_1_1:
			self._gui.aspect_1_1.setChecked(True)
		else:
			self._gui.aspect_free.setChecked(True)

        self._gui.aspect_help.hide()
        if not hasattr(self._gui, '_pyside_hack'):
            raise Exception(('self.buttonBox.accepted.connect(lambda: Dialog.accept())'
                             'self.buttonBox.rejected.connect(lambda: Dialog.accept())'))

        if not showAspectRationCheckBoxes:
            for k, widget in self._gui.__dict__.items():
                if k.startswith('aspect_'):
                    widget.hide()

        width, height = 533, 226
        if not showSaveFileOption:
            self._gui.checkBox_saveFile.hide()
            height = 206
        if not showTextEdit:
            self._gui.commit_message.hide()
            self._gui.commit_label.hide()
            width = 284
        self.resize(width, height)

        # 16:9 (will reimplement free ratio, and add 1:1)
        #self._gui.screenGrabButton.setFixedSize(242, 132)
        qth.setValue2(self._gui.checkBox_saveFile, saveFile)
        def setSaveFile(*x):
            self.__class__._saveFile = self._gui.checkBox_saveFile.isChecked()
        self._gui.checkBox_saveFile.clicked.connect(setSaveFile)
        self._gui.screenGrabButton.enterKeyPressed.connect(self.accept)
        self._gui.screenGrabButton.grabbedImage.connect(self._onCapture)

    def capture(self):
        #self.hide()
        CRASH('ScreenGrabDialog.capture 1')
        self._gui.screenGrabButton.capture()
        CRASH('ScreenGrabDialog.capture 2')

    def _onCapture(self, filepath):
        CRASH('ScreenGrabDialog.capture 1')
        self._images.append(filepath)

    def accept(self):
        CRASH('ScreenGrabDialog.accept 1')
        self.grabbedImages.emit(self._images)
        CRASH('ScreenGrabDialog.accept 2')
        super(ScreenGrabDialog, self).accept()
        CRASH('ScreenGrabDialog.accept 3')

    def reject(self):
        CRASH('ScreenGrabDialog.reject 1')
        from qshot import Path
        for f in self._images:
            try:
                CRASH('ScreenGrabDialog.reject 2')
                Path(f).remove()
                CRASH('ScreenGrabDialog.reject 3')
            except Exception as err:
                print 'Error 349389:',repr(err)
        CRASH('ScreenGrabDialog.reject 4')
        super(ScreenGrabDialog, self).reject()

    def resizeEvent(self, event):
        print self.width(), self.height()


if __name__=='__main__':
    from qshot.qt.darkscheme import applyScheme
    qapp = QtGui.QApplication([])
    dlg = ScreenGrabDialog(None, restrict_16_9=True)
    applyScheme(dlg)
    def onCapture(image):
        print image
    dlg._gui.screenGrabButton.grabbedImage.connect(onCapture)
    dlg.capture()
    print dlg.exec_()
##    def capture(button):
##
##        capture = screen_capture()
##        scaled = capture.scaled(150,150,
##                               QtCore.Qt.KeepAspectRatio,
##                               QtCore.Qt.SmoothTransformation)
##        icon = QtGui.QIcon(scaled)
##        button.setIcon(icon)
##        button.setText('')
##        button.setIconSize(QtCore.QSize(150,150))
##        return filepath
##
##    screenCapButton = QtGui.QPushButton()
##    screenCapButton.setFlat(True)
##    screenCapButton.setText('Capture Screen')
##    screenCapButton.setFixedSize(150,150)
##    screenCapButton.clicked.connect(lambda *x: capture(screenCapButton))
##    #capture.save('C:/qvisten_pipeline/tass.png','png')
##    screenCapButton.show()
    qapp.exec_()