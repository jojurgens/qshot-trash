# -*- coding: utf-8-*-
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
from qshot import Path

##def create_xsheets(page, args):
##	"""Creates a Dragon X-Sheet project. Called from ShotPage"""
##	import qshot.programs.dragon.create_take as create_take
##	if CONFIG.debug['reload_dragon_create']: reload(create_take)
##
##	created = []
##	exists = []
##	errors = []
##	for s in args['shots']:
##		s = s.sourcedata
##		#try:
##		xsheet = create_take.create_xsheet(s)
##		created.append((xsheet, s))
##		#except OSError:
##		#	exists.append((None, s))
##		#except Exception as err:
##		#	errors.append((err, s))
##
##	shot_ids = [('Shot', s['id']) for x,s in created]
##	page.set_task_value(shot_ids, 'xsheet', 'status', 'rdy')
##
##	s = ['s',''][len(created)==1]
##	message = 'Created x-sheets for %i shots' % len(created)
##	if exists:
##		s = ['s',''][len(exists)==1]
##		message += '\n%i sheets were not created because they already exist.'\
##		    % len(exists)
##
##	QtGui.QMessageBox.information(page.widget, 'X-Sheets', message,
##	                              QtGui.QMessageBox.Ok)
##
##def _create_xsheets_action(self):
##	"""Called from ShotMenu"""
##	qth.makeAction(self, 'Create X-Sheet',
##	                lambda: self.signal_command.emit('create_xsheet',
##	                                                {'shots': self.selected}),
##	                qicons2.filetypes.csv)


def create_take(page, shot):
	def take_created_callback(take):
		# cheap hack to send take_created signal upwards to anyone who needs to  know
		page.GRID.CONTROLLER.signal_command.emit('take_created', {'take':take})

	import qshot.programs.dragon.create_take_gui as create_take_gui
	if CONFIG.debug['reload_dragon_create']: reload(create_take_gui)

	t = create_take_gui.main(None, shot['projectname'], shot['seqname'], shot['code'])
	t.take_created.connect(take_created_callback)
	t.show()
	page._gui_create_take = t
	return t

def on_take_created(parent, take_result):
	subpage = parent.sub_tabs.tabs['Take'].content
	new_take = take_result['take'].extract()#subpage.GRID.inject2(take_result['take'].extract())
	#ids = [r.id for r in subpage.GRID.ENTITY_LIST2]
	#ids.apppend(new_take['id'])
	subpage.GRID.INJECT_NEW_PROJECT_LALALA([new_take])


def _create_take_action(menu):
	"""Called from ShotMenu"""
	qth.makeAction(menu, 'Create Takes',
	               lambda: menu.signal_command.emit('create_take',
	                                                menu.first.sourcedata),
	               qicons2.film.movie_camera)


def open_version_folders(parent, versions):
	if len(versions)>10 and parent:
		self.signal_show_message.emit('warn', 'Too many folders selected',
	                                  'Can\'t open more than 10 folders at a time')
		return

	for version in versions:
		pth = Path(version['path_root'],
	               version['path_base']).parent
		if pth.exists():
			pth.startfile()

def _action_open_version_folders(parent, versions):
	self.makeAction('Open Version Folder',
	                lambda: open_version_folders(versions),
	                qicons2.filetype_folder_open,
	                enabled=len(versions))

def scan_versions(parent):
	import qshot.gui.misc
	qshot.gui.misc.scan_versions(self.selected)
	parent.signal_show_message.emit('info', 'Searching',
	                                ('Searching for renders. \n'
	                                 'Refresh the shotlist when the command window closes'))

