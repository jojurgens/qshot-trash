"""
Taken from Camelot

Todo: Complete rewrite (none-GPL)
"""

from qshot.qt import QtCore, QtGui, Qt


##def set_background_color_palette(widget, background_color):
##    """
##    Set the palette of a widget to have a cerain background color.
##    :param widget: a QWidget
##    :param background_color: a QColor
##    """
##    #
##    # WARNING : Changing this code requires extensive testing of all editors
##    # in all states on all platforms (Mac, Linux, Win XP, Win Vista, Win 7)
##    #
##    if background_color not in (None, ValueLoading):
##        palette = QtGui.QPalette( widget.palette() )
##        for x in [QtGui.QPalette.Active, QtGui.QPalette.Inactive, QtGui.QPalette.Disabled]:
##            #
##            # backgroundRole : role that is used to render the background, If role is QPalette.NoRole,
##            #                  then the widget inherits its parent's background role
##            # Window : general background color
##            # Base : background color for text entry widgets
##            #
##            for y in [widget.backgroundRole(), QtGui.QPalette.Window, QtGui.QPalette.Base]:
##                palette.setColor(x, y, background_color)
##        widget.setPalette( palette )
##    else:
##        widget.setPalette( QtGui.QApplication.palette() )


class AbstractCustomEditor(object):
    """
    Helper class to be used to build custom editors.
    This class provides functionality to store and retrieve
    `ValueLoading` as an editor's value.

    Guidelines for implementing CustomEditors :

    * When an editor consists of multiple widgets, one widget must be the focusProxy
      of the editor, to have that widget immediately activated when the user single
      clicks in the table view.

    * When an editor has widgets that should not get selected when the user tabs
      through the editor, setFocusPolicy(Qt.ClickFocus) should be called on those
      widgets.
    """

    def __init__(self):
        self._value_loading = True
        self.value_is_none = False

    def set_value(self, value):
        return value
##        if value == ValueLoading:
##            self._value_loading = True
##            return None
##        else:
##            self._value_loading = False
##            if value is None:
##                self.value_is_none = True
##            else:
##                self.value_is_none = False
##            return value

    def get_value(self):
        if self._value_loading:
            return ValueLoading
        return None

    def set_field_attributes(self, editable = True,
                             background_color = None,
                             tooltip = '', **kwargs):
        #self.set_background_color(background_color)
        pass

    """
    Get the 'standard' height for a cell
    """
    def get_height(self):
        height = [QtGui.QLineEdit().sizeHint().height(),
                  QtGui.QDateEdit().sizeHint().height(),
                  QtGui.QDateTimeEdit().sizeHint().height(),
                  QtGui.QSpinBox().sizeHint().height(),
                  QtGui.QDateEdit().sizeHint().height(),
                  QtGui.QComboBox().sizeHint().height()]

        finalHeight = max(height)

        return finalHeight

##    def set_background_color(self, background_color):
##        set_background_color_palette( self, background_color )




class TextLineEditor(QtGui.QLineEdit, AbstractCustomEditor):

    def __init__(self,
                 parent,
                 length = 20,
                 field_name = 'text_line',
                 **kwargs):
        QtGui.QLineEdit.__init__(self, parent)
        self.setObjectName( field_name )
        AbstractCustomEditor.__init__(self)
# jj, bad idea:
##        if length:
##            self.setMaxLength(length)

    def set_value(self, value):
        value = AbstractCustomEditor.set_value(self, value)
        if value is not None:
            self.setText(unicode(value))
        else:
            self.setText('')
        return value

    def get_value(self):
        value_loading = AbstractCustomEditor.get_value(self)
        if value_loading is not None:
            return value_loading

        value = unicode(self.text())
        if self.value_is_none and not value:
            return None

        return value

    def set_field_attributes(self, editable = True,
                                   background_color = None,
                                   tooltip = None, **kwargs):
        self.set_background_color( background_color )
        self.set_enabled( editable )
        self.setToolTip(unicode(tooltip or ''))

    def set_enabled(self, editable=True):
        value = self.text()
        self.setEnabled(editable)
        self.setText(value)

    def paintEvent(self, event):
        super(TextLineEditor, self).paintEvent(event)

        if self.toolTip():
            draw_tooltip_visualization(self)