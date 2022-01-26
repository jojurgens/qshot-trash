from qshot import loggers
LOTSALOG = True#loggers.LOGLEVEL <= loggers._LEVELS['NAG']

LOTSALOG_AND_THEN_SOME = False
SUBJECT_MAX_LENGTH = 40
SET_FOCUS_NOTE_GRID = False
ENABLE_NOTE_STATUS = False

DISABLE_FORM_ON_CLOSED_NOTES = False
DISABLE_FORM_ON_INACTIVE_PROJECTS = False
SHOW_PENCIL_ICON = False

REFRESH_CONTEXT_REFACTOR_1 = 1
REFRESH_CONTEXT_REFACTOR_2 = False

import qshot as _qshot
from qshot import Path as _Path

def _getLogName(path):
	return 'qshot.NOTE.' +  _Path(path).stem


# -----------------------------------------------------------------------------

#from qshot.qt.style.config._scheme_dark.colors_dark import _BASE, _WINDOW, COLORS3
TEXTEDIT_COLOR = 'rgb(49, 49, 49)'
CSS = _qshot.sdict({
    'borderGrey': 'border: 1px solid grey',
    'textWidgets': ('background-color: %s;'
                    'border: 1px solid transparent;') % TEXTEDIT_COLOR,
    'textEditFrame': ('background-color: %s;'
                      'border: 1px solid rgb(30, 30, 30);') % TEXTEDIT_COLOR,
    '_row3_saveCancel_newNote1': 'border: 1px solid rgb(40, 40, 40);',
    '_row3_saveCancel_newNote2': 'border: 1px solid yellow;',
    'subjectEdit': {
        'default': '',
        'textTooLong': 'border: 1px solid rgb(100, 100, 100); color: red',
        'textChanged': 'border: 1px solid rgb(100, 100, 100)'
    }
    })



# .............................................................................

# debug colors
##CSS = _qshot.sdict({
##    'borderGrey': 'border: 1px solid red',
##    'textWidgets': ('background-color: rgb(62, 81, 114);'
##                              'border: 1px solid rgb(248, 108, 59);'),
##    'textEditFrame': ('background-color: rgb(74, 103, 41);'
##                                       'border: 1px solid rgb(253, 221, 109);'),
##    '_row3_saveCancel_newNote1': 'border: 1px solid rgb(44, 70, 85);',
##    '_row3_saveCancel_newNote2': 'border: 1px solid yellow;',
##    'subjectEdit': {
##        'default': '',
##        'textTooLong': 'border: 1px solid rgb(113, 78, 43);color: red',
##        'textChanged': 'border: 1px solid rgb(226, 232, 237)'
##    }
##    #'_row24_noteTextWidgets': ''
##    })
# -----------------------------------------------------------------------------

# debug colors
"""
class NoteWidget:
	def __init__(self, parent, config_page, app, DEMO=False):
		if _DEBUG:
			self.mainLayout.insertWidget(0, QtGui.QLabel('NoteWidget:8798'))
			self.mainLayout.addWidget(QtGui.QLabel('NoteWidget:8798 end'))
		if _DEBUGCOLORS3:
			# apply various ugly colors to all widgets for debug purposes
			self.setStyleSheet('background-color:rgb(60,60,60);')
			gui = self.edit_area.gui
			gui._row1_typeRadioButtons.setStyleSheet('background-color:magenta;')
			gui._row2_saveCancel_createNote.setStyleSheet('background-color: darkBlue;')
			gui._row3_authorDateStatus.setStyleSheet('background-color: yellow;')
			gui._row5_saveCancel_editNote.setStyleSheet('background-color: yellow;')
			gui._row6_toolsEditClose.setStyleSheet('background-color: rgb(170, 85, 127);')
			#gui.noteCreateButtonsWidget.setStyleSheet('background-color: rgb(89, 130, 96);')
			gui._row8_writeReply.setStyleSheet('background-color: rgb(98, 123, 156);')
			gui._replySaveCancel_buttonRow.setStyleSheet('background-color:yellow')

			#CONFIG._set_color(self.note_edit_0_frame, 238, 88, 172)
			#CONFIG._set_color(self, 38, 188, 72)


class NoteEditArea(_base_classes._NoteEditArea_base):
	def __init__(self, parent, config_page, daddy, widgets=None, DEMO=False):

		if _DEBUG:
			debugLabel = QtGui.QLabel('NoteEditArea')
			self.gui._scrollAreaWidgetContents.layout().insertWidget(0, debugLabel)
			debugLabel.setStyleSheet('background-color:lightGray;color:darkMagenta;')
		if _DEBUGCOLORS3:
			self.gui._scrollAreaWidgetContents.setStyleSheet('background-color:darkMagenta;')



class ReplyWidget:

		if _DEBUG:
			replybox.gui._verticalLayout.insertWidget(
				0, QtGui.QLabel('replyBox a971'))
		if _DEBUGCOLORS3:
			replybox.setStyleSheet('background-color:orange')

"""

class Constants:
	TOGGLE_SHOW_CLOSED = 'toggle_show_closed'
	TOGGLE_SHOW_SHOTNOTES = 'toggle_show_shotnotes'