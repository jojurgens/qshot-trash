DISABLE_INACTIVE_PROJECTS = False
ENABLE_DISABLE_FORM = True
SET_NOTE_STATUS = False
LOTSALOG = True
LOTSALOG_AND_THEN_SOME = False
SUBJECT_MAX_LENGTH = 40
SET_FOCUS_NOTE_GRID = False

import qshot as _qshot
BETA3 = _qshot.__version__.startswith('3')

import qshot.configg.colors.dark as dark
if dark.DARKEST:
	INPUT_WIDGETS_COLORS = {
	    'background': 'rgb(50, 50, 50)',
	    'border': 'rgb(40,40,40)',
	    'error': 'red'
	}
else:
	INPUT_WIDGETS_COLORS = {
	    'background': 'rgb(57, 57, 57);',
	    'border': 'rgb(50,50,50)',
	    'error': 'red'
	}

INPUT_WIDGETS_STYLE_TEMPLATE = ('background-color: {background};'
                                'border: 1px solid {border};')

INPUT_WIDGETS_STYLE = INPUT_WIDGETS_STYLE_TEMPLATE.format(**INPUT_WIDGETS_COLORS)
INPUT_WIDGETS_BGCOLOR = 'background-color: %s;' % INPUT_WIDGETS_COLORS['background']

##INPUT_WIDGETS_STYLE = ('background-color: pink;'
##                       'border: 1px solid yellow;')

def onShitClicked(self, event):
	v = self.view2()
	x,y = event.x(), event.y()
	localPos = v.mapFromGlobal(event.pos())
	pos = v.viewport().mapToGlobal(event.pos())
	if v.width()-x < 40:
		self.menu_type.exec_(pos)
	elif x < 40:
		print 'is fuck 2', v.width(), x, v.width()-x
		data = v.underCursor['data']._rowSourceData

		import qshot.qt
		import qshot.entities.note.note_widgets as note_widgets
		if self.menu_step and not qshot.qt.isdeleted(self.menu_step):
			self.menu_step.deleteLater()
		self.menu_step = note_widgets.ButtonMenu(self.menuParent, what='step', button=None,
		                                         page_type=data['linked_entity_type'],
		                                         projectname=data['projectname'])
		self.menu_step.exec_(pos)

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