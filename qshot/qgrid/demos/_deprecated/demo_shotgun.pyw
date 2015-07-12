
import sys
from qshot.qt import QtGui
from qshot.lib.qpath import Path
#from _import_modules import _QVariant,QtGui.QBrush, Qt
sys.path.insert(0, Path(__file__).parent.parent.str)
import gui
#import grid_delegate
import data
import view
import ui.editabletreemodel_ui as demoUi
sys.path.pop(0)

ICONPATH = r'S:/pipeline/qScripts/qScripts_jj/qscripts/packages/gui/resources/shotgun/'
ICONS = {
    'apr':  ('Approved',        ICONPATH+'status/icon_apr.png'),
    'fin':  ('Final',           ICONPATH+'status/icon_fin.png'),
    'cmpt': ('Complete',        ICONPATH+'status/icon_cmpt.png'),
    'ip':   ('In Progress',     ICONPATH+'status/icon_ip.png'),
    'ip25': ('In Progress 25%', ICONPATH+'status/task_inprogress_R.png'), # qvisten
    'ip50': ('In Progress 50%', ICONPATH+'status/icon_ip.png'),           # qvisten
    'ip75': ('In Progress 75%', ICONPATH+'status/task_inprogress_B.png'), # qvisten
    'omt':  ('Omit',            ICONPATH+'status/icon_omt.png'),
    'hld':  ('Hold',            ICONPATH+'status/icon_hld.png'),
    'rev':  ('To Approval',     ICONPATH+'status/crystalClear_xeyes_16.png'), # qvisten
    'rej':  ('Rejected',        ICONPATH+'status/icon_rev.png'),
    'rdy':  ('Ready to start',  ICONPATH+'status/icon_rdy.png'),
    'wtg':  ('Waiting',         ICONPATH+'status/icon_wtg.png'),

    'blkrdy':  ('Block Ready',  ICONPATH+'status/task_inprogress_R.png'),
    'anmrdy':  ('Anim Ready',   ICONPATH+'status/icon_ip.png')
}


class DisplayData_qgun(data.DisplayData):
	def __init__(self, data, idField='id', **kwargs):

		# add entity icons
		for row in data:
			for k, v in row.items():
				if isinstance(v, dict) and 'type' in v:
					row[k] = {
				        'iconXXX': ICONPATH + 'entities/icon_%s.png' % v['type'],
				        'value': v
				    }

##			# add status icon
##			if row['sg_status_list']:
##				status = row['sg_status_list']
##
##				row['sg_status_list'] = {
##	                'iconXXX': ICONS[status][1],
##	                'value': status,
##	                'tooltip': ICONS[status][0]
##	            }

			# add current entity's icon to id field. todo: always first row
			row['id'] = {
			    'icon': ICONPATH + 'entities/icon_%s.png' % row['type'],
			    'iconXXX': ICONPATH + 'entities/icon_%s.png' % row['type'],
			    'icon_width': 16,
			    'value': row['id']
			}

		super(DisplayData_qgun, self).__init__(data, **kwargs)


		for row in self.ROWS:
			status = row['sg_status_list']['value']
			row['sg_status_list'].update({
					'value_display': '',
					'value_group': status,
			        'iconXXX': ICONS[status][1],
			        'value': status,
			        'tooltip': ICONS[status][0]
			})



	def _setTooltip(self, i, row):
		for k in row:
			if not row[k]['tooltip']:
				if row[k]['value_display'] != '':
					row[k]['tooltip'] = row[k]['value_display']

	def setText(self, key, i, row):
		'''Decides how to display a cell value in the gui.

		* Single Entity: display name only as link
		* Entity List: display comma separated list of names
		'''
		super(DisplayData_qgun, self).setText(key, i, row)
		cell = row[key]
		value = cell['value']

		if isinstance(value, (list, tuple)):
			entities = []
			for e in value:
				entities.append(e.get('name', e.get('code')))
			cell['value_display'] = ', '.join(entities)

		elif isinstance(value, dict):
			if 'name' in value:
				cell['value_display'] = value['name']
			else:
				cell['value_display'] = unicode(value)


class View_qgun(view.TreeView):
	pass
##	def setDelegates(self, wordwrap_list=True):
##		# set the treeView delegate, which gives us striped vertical cell borders
##		self.log(loc=locals())
##
####		#reload(grid_delegate)
####		self.delegate = grid_delegate.GridDelegate(self, darkScheme=dark_scheme())
####		self.setItemDelegate(self.delegate)
##
##		# cell delegates
##
##		self.delegates_html = grid_delegate.GridDelegate(self, richText=True)
##
####		for i, col in enumerate(self.COLUMNS._columnOrder):
####			if wordwrap_list:
####				dataType = self.COLUMNS.guessType(col)
####				if dataType is list:
####					self.setItemDelegateForColumn(i, self.delegates_html)
##
##		for i, col in enumerate(self.COLUMNS._columnOrder):
##			if col == 'description':
##				self.setItemDelegateForColumn(i, self.delegates_html)
##				continue


column_names = [x.strip() for x in (
				'id sg_sequence sg_scene code sg_title description sg_status_list '
				'sg_cut_in sg_cut_out sg_cut_order sg_head_in sg_tail_out sg_edit_in sg_edit_out '
				'assets tasks  open_notes_count sg_directory  '
				'sg_movie sg_custom_data ').split(' ') if x]

columns_hide = ('sg_scene sg_cut_order sg_head_in sg_tail_out').split(' ')
#  sg_cut_in sg_cut_out sg_edit_in sg_edit_out
columns_width = {}

columns = []
for col in column_names:
	columns.append({
	    'name': col,
	    #'name': col,
	    'hidden': col in columns_hide,
	    'width': columns_width.get(col)
	})

del(columns_hide, column_names, columns_width)

class qGunGui(gui.TreeGui):
	_app_id = ('qScripts','qGunDemo')
	name = 'ShitFun'

	def __init__(self, projectname='', cache=True, parent=None, *args, **kwargs):
		#if isinstance(parent, (bool, basestring)):
		#	raise TypeError('Fisrt

		self.projectname = projectname
		self.cache = cache
		self._qbrainProjectClass = None
		self._projects = {}

		data = self.getShots()

		# sanity check
		column_names = [c['name'] for c in self.columns]
		for f in self.shotgun_fields:
			if f not in column_names:
				raise Exception("Found '%s' in self.shotgun_fields but not in self.columns"%f)
		for f in column_names:
			if f in ('Cut', 'Edit'):
				continue
			if f not in self.shotgun_fields:
				raise Exception("Found '%s' in self.columns but not in self.shotgun_fields"%f)


		# this class doesnt inherit any .ui file, so craete QMainWindow with a VerticalLayoit
		self.setupWindow()

		gui.TreeGui.__init__(self,
		                     data = data,
		                     columns = self.columns,
		                     class_displaydata = DisplayData_qgun,
		                     class_view = View_qgun,
		                     *args, **kwargs)

	def setupWindow(self):
		self.window = QtGui.QMainWindow(None)
		self.gui = demoUi.Ui_MainWindow()
		self.gui.setupUi(self.window)

	@property
	def qbrainProject(self):
		if not self._qbrainProjectClass:
			import qshot.programs.shotgun_model.entities as e
			self._qbrainProjectClass = e.Project
		return self._qbrainProjectClass


	def getCache(self, cacheFile):
		if not cacheFile.exists():
			return
		return cacheFile.read(pickle=True)


	def getProject(self):
		if self.projectname in self._projects:
			return self._projects[self.projectname]
		if self.projectname=='pelle2':
			return {'code': 'pelle2', 'type': 'Project', 'id': 324}
		elif self.projectname=='solan':
			return {'code': 'solan', 'type': 'Project', 'id': 213}
		elif self.projectname=='big_buck_bunny':
			return {'code': 'big_buck_bunny', 'type': 'Project', 'id': 98}
		else:
			self._projects[self.projectname] = self.qbrainProject.find(self.projectname)

		return self._projects[self.projectname]


	shotgun_fields = [x.strip() for x in (
        'id sg_sequence sg_scene code sg_title description sg_status_list '
        'assets tasks open_notes_count '
        'sg_cut_in sg_cut_out sg_cut_order sg_edit_in sg_edit_out sg_head_in sg_tail_out '
        'sg_directory sg_movie sg_custom_data').split(' ') if x]

	columns = columns

	def getShots(self):
		pp = self.getProject()
		cacheFile = Path(Path(__file__).parent, 'cache/%sShot.pcl' % pp['id'])

		if self.cache:
			try:
				cached = self.getCache(cacheFile)
				if cached:
					return cached
			except:
				pass

		shots = pp.get_shots(fields=self.shotgun_fields)
		shots = [s.data.extract_data() for s in shots]

		shots = shots[:10]

		for i, shot in enumerate(shots):
			shot['num'] = i

		try:
			cacheFile.write(shots, pickle=True)
		except:
			pass
		return shots

if __name__=='__main__':
	qGunGui.launch('big_buck_bunny', cache=True, sortBy='code', dark=True)

##	task_fields = (
##	    'num content adressings_cc entity step sg_status_list start_date due_date open_notes_count id type').split()
##
##	task_fields = []
##	tasks = pp.get_tasks(fields=task_fields)
##	tasks = [t.data.extract_data() for t in tasks]
