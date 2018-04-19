# -*- coding: utf-

import sys, time
import datetime as dt
from functools import partial
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
from qshot import Path
import qshot.entities.user.find as find
import qshot.gui.menus

import qshot.loggers
_LOGNAME = qshot.loggers.get_logname(__file__)

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn
	_qubePlugins = {}

	def add_items_first(self):
##		self.makeAction('Play',
##		            lambda *x: self.signal_command.emit(c.qube_play, {}),
##		            icon = qicons.film.play_smallArrow_darktheme)
##
##		self.makeAction('Open Source Folder',
##		            lambda *x: self.signal_command.emit(c.qube_open_sourcedir, {}),
##		            icon = qicons.folder_open)
##
##		self.makeAction('Open Output Folder',
##		            lambda *x: self.signal_command.emit(c.qube_open_destdir, {}),
##		            icon = qicons.folder_open)
##
##		self.addSeparator()

		if self.first.sourcedata['rendertype'].lower().strip()=='ass':
			self.makeAction(u'AssProbe ™',
			                lambda *x: self.signal_command.emit(c.qube_assprobe, {}),
			                icon = qicons.actions.search.QIcon)
			self.addSeparator()

##		self.makeAction('Refresh', lambda *x: self.qubeCommand('refresh'))
##		self.makeAction('Show Info', lambda *x: self.signal_command.emit('qube_show_info', {}))
##		self.addSeparator()
		s = 's' if len(self.selectedEntities()) > 1 else ''
		self._actions = {}
		for operation, label, icon, args in [
		    (c.qube_play, 'Play', qicons.film.play_smallArrow_darktheme, {}),
		    (c.qube_open_sourcedir, 'Open Source Folder', qicons.folder_open, {}),
		    (c.qube_open_destdir, 'Open Output Folder', qicons.folder_open, {}),
		    ('','','',''),

		    (c.qube_block_purge, 'Block and Purge', None, {}),
		    (c.qube_block_finish, 'Finish, then Block', None, {}),
		    (c.qube_unblock, 'Unblock', None, {}),
		    ('','','',''),
		    (c.qube_kill, 'Kill', None, {}),
		    ('','','',''),
		    (c.qube_assprobe, u'AssProbe ™', None, {}),
		    ('','','',''),
		    (c.qube_override_status, 'Mark as Ignored',   qicons.balls.greyDark, {'status': 'ignored' }),
		    (c.qube_override_status, 'Mark as Killed',    qicons.balls.brown,    {'status': 'killed'}  ),
		    (c.qube_override_status, 'Mark as Failed',    qicons.balls.red,      {'status': 'failed'}  ),
		    (c.qube_override_status, 'Mark as Completed', qicons.balls.blue,     {'status': 'complete'}),
		    ('','','',''),
		    ('qube_copy_to_clipboard', 'Copy Job Id'+s,      qicons.actions.paste, {'what': 'id'}),
		    ('qube_copy_to_clipboard', 'Copy Job Name'+s,    qicons.actions.paste, {'what': 'name'}),
		    ('qube_copy_to_clipboard', 'Copy Source Path'+s, qicons.actions.paste, {'what': 'sourcepath'}),
		    ('qube_copy_to_clipboard', 'Copy Output Path'+s, qicons.actions.paste, {'what': 'destpath'}),
		    ]:
			if operation=='':
				self.addSeparator()
			else:
				callback = partial(self.signal_command.emit, operation, args)
				self._actions[operation] = self.makeAction(label, callback, icon)

##		self.makeAction('Block (+ Purge)',
##		                lambda *x: self.signal_command.emit(c.qube_block_purge, {}))
##		self.makeAction('Block (+ Finish)',
##		                lambda *x: self.signal_command.emit(c.qube_block_finish, {}))
##		self.makeAction('Unblock',
##		                lambda *x: self.signal_command.emit(c.qube_unblock, {}))
##		self.addSeparator()
##		self.makeAction('Kill', lambda *x: self.qubeCommand('kill'))
##		self.addSeparator()
##		self.makeAction('Mark as Ignored',   lambda: self.overrideStatus('ignored'),  icon=qicons.balls.greyDark)
##		self.makeAction('Mark as Killed',    lambda: self.overrideStatus('killed'),   icon=qicons.balls.brown)
##		self.makeAction('Mark as Failed',    lambda: self.overrideStatus('failed'),   icon=qicons.balls.red)
##		self.makeAction('Mark as Completed', lambda: self.overrideStatus('complete'), icon=qicons.balls.blue)
##		self.addSeparator()

##		def copy(column):
##			values = [x[column] for x in self.selectedEntities()]
##			text = ' '.join(map(str, values))
##
##			clipboard = QtGui.QApplication.clipboard()
##			clipboard.setText(text)
##
##		self.makeAction('Copy Job Id'+s, lambda *x: copy('id'),
##				        qicons.actions.paste.getQIcon())
##		self.makeAction('Copy Job Names'+s, lambda *x: copy('job_name'),
##				        qicons.actions.paste.getQIcon())
##		self.makeAction('Copy Source Path'+s, lambda *x: copy('job_name'),
##				        qicons.actions.paste.getQIcon())
##		self.makeAction('Copy Output Path'+s, lambda *x: copy('job_name'),
##				        qicons.actions.paste.getQIcon())

##	def qubeCommand(self, what):
##		import qshot.programs.qube.commands as qcmd
##		ids = [x['id'] for x in self.selectedEntities()]
##		#if what=='asspoke':
##		#	import qshot.entities.render.render_reader as rendread
##		#	jobinfo = rendread.get_jobinfo(ids[0])
##		#	assdir = Path(jobinfo['destpath']).parent
##		#	command = (r'C:\python27\python.exe'
##		#	           r' S:\pipeline\qscripts\qscripts\qscripts-dev\qscripts\apps\arnold\qArnold\ass_read\reader.py'
##		#	           ' 1 "%s"') % assdir
##		#	print command
##		#	tempbat = Path().tempdir() / 'poke_ass.bat'
##		#	tempbat.write(command)
##		#	tempbat.startfile()
##		#	assdir.startfile()
##		#	return
##		result = qcmd._gui_command(what, ids, self)
##
##		if what=='block_finish' and result.get('success'):
##			QtGui.QMessageBox.information(self, 'Qube',
##						                  result['message'],
##						                  QtGui.QMessageBox.Ok)
##		if result.get('success') is False:
##			QtGui.QMessageBox.warning(self, 'Qube',
##						              'Nothing Happened',
##						              QtGui.QMessageBox.Ok)
##		self.signal__reload_data.emit()


	def overrideStatus(self, what):
		ids = tuple([int(x['id']) for x in self.selectedEntities()])
		if len(ids)>1:
			statement = "UPDATE Renderjob SET status_override='%s' WHERE id IN %s" % (what, ids)
		else:
			statement = "UPDATE Renderjob SET status_override='%s' WHERE id=%i" % (what, ids[0])
		print statement
		import qshot.sql.helpers as sqh
		sqh.execute(statement)
		self.signal__reload_data.emit()

	def setCompleted(self):
		self.overrideStatus('complete')

	def setIgnore(self):
		self.overrideStatus('ignored')

	def setIgnore(self):
		self.overrideStatus('ignored')

	def add_items(self):
		pass

	def add_items_last(self):
		pass

# Tried implementing ArtistView plugins, but waaay too much hassle.
# Most likely only possible with Python 2.6

##slected = self.selectedEntities()
##for label, plugin in [('Retry', 'QubeMenuJobBlock'),
##                      ('Kill', 'QubeMenuJobKill'),
##                      ('Retry Failed Frames', 'QubeMenuJobRetryFailedFrames'),
##                      ('Browse Output Dir', 'QubeMenuJobBrowser')]:
##	self.makeAction(label, lambda x, pl=plugin: self.executePlugin(pl))

##def _loadPlugins(self):
##	try:
##		import qb
##	except:
##		import sys
##		sys.path.append(r'C:\qvisten_pipeline\python\qube_api')
##	import qshot.entities.render.page.artistview_plugins.QubeMenuJobBlock as QubeMenuJobBlock
##	import qshot.entities.render.page.artistview_plugins.QubeMenuJobKill as QubeMenuJobKill
##	import qshot.entities.render.page.artistview_plugins.QubeMenuJobRetryFailedFrames as QubeMenuJobRetryFailedFrames
##	import qshot.entities.render.page.artistview_plugins.QubeMenuJobBrowser as QubeMenuJobBrowser
##	self._qubePlugins.update({
##	    'QubeMenuJobBlock': QubeMenuJobBlock.UserUIPlugin(),
##	    'QubeMenuJobKill': QubeMenuJobKill.UserUIPlugin(),
##	    'QubeMenuJobRetryFailedFrames': QubeMenuJobRetryFailedFrames.UserUIPlugin(),
##	    'QubeMenuJobBrowser': QubeMenuJobBrowser.UserUIPlugin(),
##	})
##
##def executePlugin(self, what):
##	if not self._qubePlugins:
##		self._loadPlugins()
##
##	import qb
##	jobs = qb.jobinfo(id=[x['id'] for x in self.selectedEntities()], fields=['agenda'])
##	jobs[0].frames = jobs[0]['agenda']
##
##	plugin = self._qubePlugins[what]
##
##	if hasattr(plugin, 'askUser'):
##		ask = plugin.askUser(jobs=jobs)
##
##		if not self.APP.show_question2(ask['text'],
##		                               title = ask['title'],
##		                               #detailed_text = ask['detailed_text'],
##		                               informative_text = ask['info_text']):
##			return
##	plugin.run(jobs=jobs)