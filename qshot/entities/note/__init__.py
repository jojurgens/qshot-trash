DISABLE_INACTIVE_PROJECTS = False
ENABLE_DISABLE_FORM = True
SET_NOTE_STATUS = False
LOTSALOG = False
LOTSALOG_AND_THEN_SOME = False
SUBJECT_MAX_LENGTH = 40
SET_FOCUS_NOTE_GRID = False

import qshot as _qshot
from qshot import Path as _Path
BETA3 = _qshot.__version__.startswith('3')
LOG_LEVEL = 1

def get_logname(path):
	return 'notes.' +  _Path(path).stem


INPUT_WIDGETS_STYLE = ('background-color: rgb(57, 57, 57);'
                       'border: 1px solid rgb(50,50,50);')


def onShitClicked(self, event):
	v = self.view2()
	x,y = event.x(), event.y()
	clickRect = (0,5,20,18)
	localPos = v.mapFromGlobal(event.pos())
	pos = v.viewport().mapToGlobal(event.pos())
	visualRect = self.view2().visualRect(self.CONTROLLER.selectedIndexes()[0])

	is_in_upper_part_of_row = (event.pos().y() >= visualRect.y()
	                           and event.pos().y() <= visualRect.y() + 20)
	if is_in_upper_part_of_row:
		if v.width()-x < 30:
			# clicking right side of cell - show type menu
			self.menu_type.exec_(pos)
		elif x <= 20:
			print 'is fuck 2', v.width(), x, v.width()-x
			data = v.underCursor['data']._rowSourceData

			import qshot.qt
			import qshot.entities.note.note_widgets as note_widgets
			if self.menu_step and not qshot.qt.isdeleted(self.menu_step):
				self.menu_step.deleteLater()
			self.menu_step = note_widgets.ButtonMenu(self.menuParent,
				                                     what='step', button=None,
				                                     page_type=data['linked_entity_type'],
				                                     projectname=data['projectname'])
			self.menu_step.exec_(pos)

# debug colors
"""
class NoteWidget:
	def __init__(self, parent, config_page, MEGA, DEMO=False):
		if _DEBUG:
			self.mainLayout.insertWidget(0, QtGui.QLabel('NoteWidget:8798'))
			self.mainLayout.addWidget(QtGui.QLabel('NoteWidget:8798 end'))
		if _DEBUG_COLORS:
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
		if _DEBUG_COLORS:
			self.gui._scrollAreaWidgetContents.setStyleSheet('background-color:darkMagenta;')



class ReplyWidget:

		if _DEBUG:
			replybox.gui._verticalLayout.insertWidget(
				0, QtGui.QLabel('replyBox a971'))
		if _DEBUG_COLORS:
			replybox.setStyleSheet('background-color:orange')

"""