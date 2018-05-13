# How to interact with app is a bit all over the place, Im afraid.
# But quite doable to clean it up
import datetime as dt
NOW = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')

import note_application
note_application.REFRESH_CONTEXT_REFACTOR_1 = True

if __name__=='__main__':
	app = note_application.NoteApplication()
	ctx = app.set_context({'entity_type':'Task',
		                   'id': 105645,
		                   'code': 'q015.5_s047.0_vfx_3d',
		                   'projectname': 'solan3'})
	note = ctx.notes[0]
	ctx.set_current_note(note)


	ctx0 = app.context
	ctx0_currnote = app.context.current_note

	ctx1_saveNote = app.SAVE(id=note['id'], subject='subject %s' % NOW, content='content %s' % NOW)
	ctx1_saveNote_context = app.context
	ctx1_saveNote_context_currnote = app.context.current_note

	REPLY_TEXT = 'reply %s' % NOW
	ctx2_saveReply = app.save_reply(note['id'], content=REPLY_TEXT)
	ctx2_saveReply_context = app.context
	ctx2_saveReply_context_currnote = app.context.current_note
	ctx2_saveReply