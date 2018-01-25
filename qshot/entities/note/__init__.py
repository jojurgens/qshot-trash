import qshot.loggers as _loggers
LOTSALOG = _loggers.LOGLEVEL <= _loggers._LEVELS['NAG']

LOTSALOG_AND_THEN_SOME = False
SUBJECT_MAX_LENGTH = 40
SET_FOCUS_NOTE_GRID = False
ENABLE_NOTE_STATUS = False

DISABLE_FORM_ON_CLOSED_NOTES = False
DISABLE_FORM_ON_INACTIVE_PROJECTS = False
SHOW_PENCIL_ICON = False #'qshot-dev' in __file__

import qshot as _qshot
from qshot import Path as _Path
BETA3 = _qshot.__version__.startswith('3')
#LOG_LEVEL = 1

def get_logname(path):
	return 'notes.' +  _Path(path).stem


CSS = _qshot.sdict({
    'borderGrey': 'border: 1px solid grey',
    '_row4_noteTextWidgets': ('background-color: rgb(57, 57, 57);'
                              'border: 1px solid rgb(50,50,50);'),
    '_row3_saveCancel_newNote1': 'border: 1px solid rgb(40,40,40);',
    '_row3_saveCancel_newNote2': 'border: 1px solid yellow;',
    'subjectEdit': {
        'default': '',
        'textTooLong': 'border: 1px solid rgb(100,100,100);color: red',
        'textChanged': 'border: 1px solid rgb(100,100,100)'
    }
    })
INPUT_WIDGETS_STYLE = ('background-color: rgb(57, 57, 255);'
                       'border: 1px solid rgb(250,50,50);')

# debug colors
"""
class NoteWidget:
	def __init__(self, parent, config_page, MEGA, DEMO=False):
		if _DEBUG:
			self.mainLayout.insertWidget(0, QtGui.QLabel('NoteWidget:8798'))
			self.mainLayout.addWidget(QtGui.QLabel('NoteWidget:8798 end'))
		if _DEBUG_COLORS:
			# apply various ugly colors to all widgets for debug purposes
			self.setStyle-Sheet('background-color:rgb(60,60,60);')
			gui = self.edit_area.gui
			gui._row1_typeRadioButtons.setStyle-Sheet('background-color:magenta;')
			gui._row2_saveCancel_createNote.setStyle-Sheet('background-color: darkBlue;')
			gui._row3_authorDateStatus.setStyle-Sheet('background-color: yellow;')
			gui._row5_saveCancel_editNote.setStyle-Sheet('background-color: yellow;')
			gui._row6_toolsEditClose.setStyle-Sheet('background-color: rgb(170, 85, 127);')
			#gui.noteCreateButtonsWidget.setStyle-Sheet('background-color: rgb(89, 130, 96);')
			gui._row8_writeReply.setStyle-Sheet('background-color: rgb(98, 123, 156);')
			gui._replySaveCancel_buttonRow.setStyle-Sheet('background-color:yellow')

			#CONFIG._set_color(self.note_edit_0_frame, 238, 88, 172)
			#CONFIG._set_color(self, 38, 188, 72)


class NoteEditArea(_base_classes._NoteEditArea_base):
	def __init__(self, parent, config_page, daddy, widgets=None, DEMO=False):

		if _DEBUG:
			debugLabel = QtGui.QLabel('NoteEditArea')
			self.gui._scrollAreaWidgetContents.layout().insertWidget(0, debugLabel)
			debugLabel.setStyle-Sheet('background-color:lightGray;color:darkMagenta;')
		if _DEBUG_COLORS:
			self.gui._scrollAreaWidgetContents.setStyle-Sheet('background-color:darkMagenta;')



class ReplyWidget:

		if _DEBUG:
			replybox.gui._verticalLayout.insertWidget(
				0, QtGui.QLabel('replyBox a971'))
		if _DEBUG_COLORS:
			replybox.setStyle-Sheet('background-color:orange')

"""