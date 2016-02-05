from random import randint
from qshot.qt.qthelpers import makeAction
import qshot.icons2 as qicons
from qshot.lib.qpath import Path
from qshot.qt import QtGui

def setup_menu(self):
	projectname, seqname, shotname, rows = self.get_shit_from_main_gui()
	projectpaths, imseqpaths = self.get_projectpaths(projectname, seqname, rows)
	something_selected = len(rows)>0

	if shotname or seqname:
		makeAction(self, (shotname or seqname), enabled=False)

	#if not rows:
	#if projectname:
	self.make_folder_action(self, 'Project', 'project',
                            projectpaths.get('projectdir'),
                            selected_rows=rows, enabled=projectname!='')
	#self.make_folder_action(self, 'Editorial', 'editorial',
	#                        projectpaths.get('editorial'),
	#                        selected_rows=rows, enabled=projectname!='')
	self.make_folder_action(self, 'Footage', 'footage',
                            projectpaths.get('footage'),
                            selected_rows=rows, enabled=projectname!='')
	self.addSeparator()

	# sequence folder - if something selected or self.seqname set
	seqpath, seq_enabled, seq_icon = '', False, ''
	#if seqname:
##		seqpath = projectpaths.get('seqdir')
##		make_folder_action = True
##		seq_icon = (qicons.filetypes.folders.folder_missing,
##		            qicons.filetypes.folders.folder_missing, )

	#self.make_folder_action(self, 'Sequence', 'seq', seqpath,
	#                       selected_rows=rows, enabled=seqname not in (None, ''))
	#def do_doggy2(self, name, path, enabled=True, open_parent=False, **kwargs):

	do_doggy2(self, 'Sequence',
	          projectpaths.get('seqdir', quiet=True),
	          seqname not in (None, ''))


	if projectname != 'solan':
		ppget = projectpaths.get
		for name, path in (
	        ('Anim files', ppget('animdir', quiet=True)),
	        ('Comp files', ppget('compdir', quiet=True)),
		    ('',''),
	        ('Playblast output',ppget('output_anim', quiet=True)),
	        ('Render output',   ppget('output_render', quiet=True)),
	        ('Comp Output',     ppget('output_comp', quiet=True)),
		    ('',''),
	        ('Playblast movies', ppget('movie_shotdir', step='block', quiet=True)),
	        ('Render movies',   ppget('movie_shotdir', step='light', quiet=True)),
	        ('Comp movies',     ppget('movie_shotdir', step='comp', quiet=True))):

			if not name:
				self.addSeparator()
			else:
				if name == 'Anim': # seq based
					do_doggy2(self, name, path, enabled=seqname not in (None, ''))
				else:
					#name = '%s (%s)' % (name, path)
					do_doggy2(self, name, path, enabled = shotname not in (None, ''))

##			self.make_folder_action(self, name, key, path, open_parent, rows,
##			                        enabled=seqname not in (None, ''))
	else:
##		if shotname:
##			pthx = projectpaths.get('compdir')
##		else:
##			pthx = ''
##		except:
##			pthx = '!'
##
####		args = dict(name='Comp: '+pthx,
####		            key='compdir',
####		            path = None,
####		            open_parent=False,
####		            selected_rows=rows)
##		self.make_folder_action(self, **args)
		#def do_doggy2(self, name, path, enabled=True, open_parent=False, **kwargs):

		do_doggy2(self, 'Comp',
		         projectpaths.get('compdir', quiet=True),
		         enabled = shotname!='')

		#do_doggy(self, 'Comp Output', 'compdir', folders['comp_dir'])

	#if not self.selected_rows:
	#	first_seq = is_same_seq = all([row.item.getValue('seqname')==)

	folders = {}
	if rows:
		get_latest_sucker = imseqpaths.get_latest_sucker
		cut_in = rows[0].sourcedata['cut_in']

		if projectname != 'solan': # if project_technique is CG, whatev
			blast_dir = get_latest_sucker(step='block', cut_in=cut_in)
			rend_dir  = get_latest_sucker(step='light')
			folders['blast_dir'] = blast_dir and blast_dir[0].path or ''
			folders['rend_dir']  = rend_dir  and rend_dir[0].path  or ''
		else:
			folders['blast_dir'], folders['rend_dir'] = '',''

		folders['comp_dir']  = get_latest_sucker(step='comp')
		if isinstance(folders['comp_dir'], list):
			folders['comp_dir'] = folders['comp_dir'][0]
		folders['comp_dir'] = folders['comp_dir'].parent
	else:
		folders['comp_dir'] = ''

	enabled = True
	icon = qicons.filetypes.folders.folder_open

	if projectname != 'solan':
		1
##		for name, key, path in (
##	        ('Playblast Output', 'output_anim', folders.get('blast_dir')),
##	        ('Render Outout', 'output_render',  folders.get('rend_dir')),
##	        ('Comp Output', 'output_comp',     folders.get('comp_dir'))):
##			#path = path or self.projectpaths.get(key)
##			self.make_folder_action(self, name, key, path, -1, rows)
	else:
		do_doggy(self, 'Comp Output', 'x',
		         folders['comp_dir'],
		         enabled=shotname!='')
		do_doggy(self, 'Plate', 'x', projectpaths.get('platedir', quiet=True))

##	if projectname == 'solan':
##		self.addSeparator()
##		grExports = r'\\rendermanager\feature\solan_askim_backup\grExports\vfx\solan\footage'
##		if seqname:
##			grExports += '\%s\shots' % seqname
##
##		if len(rows)==1:
##			shotname = rows[0].item.getValue('shotname')
##			grExports += '\%s\plate' % shotname
##
##		grExports_askim = grExports.replace(
##	        r'\\rendermanager\feature\solan_askim_backup\grExports\vfx\solan\footage',
##	        r'\\10.0.0.1\srv\grExports\vfx\solan\footage')
##
##		makeAction(self, 'grExports',
##	                   callback = lambda: self.open_dir(grExports, False),
##	                   icon = qicons.filetype_folder_open)
##		makeAction(self, 'grExports Askim',
##	                   callback = lambda: self.open_dir(grExports_askim, False),
##	                   icon = qicons.filetype_folder_open)
##


def do_doggy(self, name, key, path, enabled=True, **kwargs):
	icon = qicons.filetypes.folders.folder_open
	if enabled and path:
		try:
			exists = not path.missing
		except:
			import os
			exists = os.path.exists(path)
		if not exists:
			icon = qicons.filetypes.folders.folder_missing

	else:
		enabled = False

	self.make_folder_action(self,
	                        name,
                            key,
                            icon = icon,
                            path = path,
                            enabled = enabled,
	                        **kwargs)

def do_doggy2(self, name, path, enabled=True, open_parent=False, **kwargs):
	icon = qicons.filetypes.folders.folder_open
	if enabled and path:
		try:
			exists = not path.missing
		except:
			import os
			exists = os.path.exists(path)
		if not exists:
			icon = qicons.filetypes.folders.folder_missing

	else:
		enabled = False

	makeAction(self, name,
	           lambda: self.open_dir(path, open_parent),
	           icon = icon,
	           enabled = enabled)

import qshot.icons2 as qicons
import qshot.help as qhelp

def exportMenu__makeActions(self, entity_type):
	entity_name = entity_type.capitalize()
	entity_plural = entity_type + 's'
	import qshot.entities.shot.page.shot_actions as shot_actions
	self.actions = {
	    'export_selected_mov': {
	        'label':    "Batch Export Selected to Quicktime",
	        'callback': lambda: self.signal_command.emit('export_selected_mov', {}),
	        'icon':     qicons.apps.qube,
	        'tooltip':  qhelp.shot_export_mov_selected},

		'export_all_mov': {
	        'label':    "Batch Export All to Quicktime",
	        'callback': lambda: self.signal_command.emit('export_all_mov', {}),
	        'icon':     qicons.apps.qube,
	        'tooltip':  qhelp.shot_export_mov},

	    'export_entitylist_webpage': {
	        'label':    'Export '+entity_name+"List WebPage",
	        'callback': lambda: self.signal_command.emit('export_entitylist_webpage', {}),
	        'icon':     qicons.filetypes.webpage,
	        'tooltip':  ('Save a web page containing a basic list of all visible %s, \n'
	                     'including thumbnails and an area where thos who prefer \n'
	                     'analogue can write comments.') % entity_plural},

	    'export_entity_gallery_webpage': {
	        'label':    'Export '+entity_name+" Gallery",
	        'callback': lambda: self.signal_command.emit('export_entity_gallery_webpage', {}),
	        'icon':     qicons.filetypes.webpage,
	        'tooltip':  ('Save a web page containing a gallery of all visible %s. \n'
	                     'Print it out and use it for wrapping Christmas presents.') % entity_plural},

	    'export_excel': {
	        'label':    'Export to Excel (beta)',
	        'callback': lambda: self.exportExcel(),
	        'icon':     qicons.filetypes.excel,
	        'tooltip':  ('Export visible data to an Excel spreadsheet')},
	    }


def copyData(view, visibleOnly=True, selectedOnly=False, setClipboard=False):

	if selectedOnly:
		sourceData = [x.sourcedata for x in view.getSelected()]
	else:
		sourceData = view.CONTROLLER.sourceData()
	entity_type = sourceData[0]['entity_type']

	columnList = view.columns()
	if visibleOnly:
		columnConfigs = columnList.getVisible()
	else:
		columnConfigs = columnList.getColumns(hidden=True)

	##for c in columnConfigs:
	##	print c.datatype.ljust(10), c.nicename.ljust(10), c.code
	columns = []
	for c in columnConfigs:
		if c.datatype in ('filmstrip','task')\
	       or c.code in ('version_latest','Summary','Project/Entity','Auth/Date')\
		   or '_html_summary_' in c.code:
			continue
		else:
			columns.append(c)

	headers = [c.nicename for c in columns]
	codes = [c.code for c in columns]


	if entity_type=='Note':
		headers, codes = [], []
		force_columns = [('id','id'),
		                 ('linked_entity_type', 'Ent.Type'),
		                 ('link_code', 'Entity'),
		                 ('author','Author'),
		                 ('created_at', 'Date'),
		                 ('step','Step'),
		                 ('type','Type'),
		                 ('subject','Subject'),
		                 ('content', 'Content'),
		                 ('closed', 'Closed')]
		for c, h in force_columns:
			codes.append(c)
			headers.append(h)

	elif entity_type=='Task':
		headers, codes = [], []
		force_columns = [('id','id'),
		                 #('link_code', 'Entity'),
		                 ('step', 'Step'),
		                 ('code', 'Name'),
		                 ('usernames', 'Artist'),
		                 ('status', 'Status'),
		                 ('bid_days','Default Days'),
		                 #('duration','Estimated Days'),
		                 ('worked', 'Worked Days'),
		                 ('remaining', 'Remaining Days'),
		                 ('start_date', 'Start Date'),
		                 ('due_date', 'Deadline'),
		                 ('projectname', 'Project'),
		                 ('link_type', 'Ent.Type'),]
		for c, h in force_columns:
			codes.append(c)
			headers.append(h)

	elif 'id' not in codes:
		headers = ['id'] + headers
		codes = ['id'] + codes

	rows = []
	for row in sourceData:
		data = []
		for c in codes:
			if c not in row:
				value = '?'
			else:
				value = row[c]

				if value is None:
					value = '""'
				elif value is True:
					value = '"yes"'
				elif value is False:
					value = '"no"'

				elif isinstance(value, list) and isinstance(value[0], dict):
					try:
						value = '"%s"' % ', '.join([x['code'] for x in value])
					except:
						value = '"Error"'

				elif isinstance(value, basestring):
					value = value.replace('"',r'\"')
					try:
						value = u'"%s"' % value
					except:
						from qshot.lib.helpers import unicode_hack
						value = u'"DECODE ERROR %s"' % unicode_hack(value)
					#value = unicode(value, 'utf8', "strict")
				else:
					value = '"%s"' % value
			data.append(value)
		rows.append(data)

##		import qshot.lib.prettytable
##		table = qshot.lib.prettytable.PrettyTable(headers)
##		for row in rows:
##			table.add_row(row)

	text = ['\t'.join(headers)]
	text.extend(['\t'.join(row) for row in rows])
	text = '\n'.join(text)

	if setClipboard:
		clipboard = QtGui.QApplication.clipboard()
		clipboard.setText(text)

	return headers, rows, text
	#print text

##		f = Path(__file__).parent / 'kuk.txt'
##		Path.write
##		f.write(text, 'latin1')

	#self.showPopupMessage(' You can now paste the data into Excel or a text document. ')
##def _emitSignal(what, message):
##def exportMenu__selectedEntities(self):
##	return self.owner.selectedEntities() # assumes parent is ViewContextMenu
##
##def exportMenu__entities(self):
##	return self.parent().entities() # assumes parent is ViewContextMenu
##
##def exportMenu__exportExcel(self):
##	headers, data = copyColumns(self, True, True)
##	import qshot.apps.print_list.export_excel as export_excel
##	for row in data:
##		for i, col in enumerate(row):
##			row[i] = col[1:-1]
##	export_excel.write_excel(headers, data)
##	self.showPopupMessage(' Exported Excel file to C:/qvisten_pipeline ')

def exportMenu__showPopupMessage(self, message):
	if self.where == 'contextMenu':
		menu, view = self.parent(),self.parent().parent()
		view = self.parent().parent()
		pos = menu.mapTo(view, menu.pos())
		view.showPopupMessage(message,
			                  showWhileMouseDown = False,
			                  timeout = 4000)