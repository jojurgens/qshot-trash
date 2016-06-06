import qshot
#try: # 1.7/2.0
from qshot.gui.entitypage_misc import *
import qshot.conform as conform
from qshot.datatypes.task import TaskColumn
from qshot.treeview.data import DisplayData
from qshot.treeview.color import Color2
import qshot.treeview.color as colors
from qshot.treeview._dependencies.qthelpers import makeAction
##except:
##	from qshot.gui.pages.entitypage_misc import *
##	import qshot.tools.conform as conform
##	from qshot.gui.datatypes.task import TaskColumn
##	from qshot.qgrid.data import DisplayData
##	from qshot.qt.color import Color2
##	import qshot.qt.color as colors
##	from qshot.qt.qthelpers import makeAction


EDLFILES = conform.get_edlfiles()

class ConformColumns(object):
	columns = [
	    {'name': 'id',              'nicename': '\nid',            'datatype': 'int'},
	    {'name': 'clip_name',       'nicename': '\nClip Name',     'datatype': 'str', 'editable':True},
	    {'name': 'uses',            'nicename': 'Clip\nUsed ',     'datatype': 'int'},
	    {'name': 'seqname',         'nicename': '\nSeq',           'datatype': 'str'},
	    {'name': 'shotname',        'nicename': '\nShot',          'datatype': 'str', 'editable':True},
	    {'name': 'status',          'nicename': '\nStatus',        'datatype': 'str'},
	     {'name': 'edit_in_tc',      'nicename': 'Reel In\nTimeCode', 'datatype': 'str', 'html': True, 'editable':True},
	    {'name': 'edit_out_tc',     'nicename': 'Reel Out\nTimeCode', 'datatype': 'str', 'html': True, 'editable':True},

	    {'name': 'edit_in',         'nicename': 'Reel\nIn',        'datatype': 'str', 'editable':True},
	    {'name': 'edit_out',        'nicename': 'Reel\nOut',       'datatype': 'str', 'editable':True},
	    {'name': 'edit_source_in',  'nicename': 'Cut\nIn',        'datatype': 'int'},
	    {'name': 'edit_source_out', 'nicename': 'Cut\nOut',       'datatype': 'int'},
	    {'name': 'length_edit',     'nicename': 'Edit\nLength',   'datatype': 'int'},

	    {'name': 'footage_head',    'nicename': 'qShot\nIn',       'datatype': 'int'},
	    {'name': 'footage_tail',    'nicename': 'qShot\nOut',      'datatype': 'int'},
	    {'name': 'length_shot',     'nicename': 'qShot\nLength',   'datatype': 'int'},

	    {'name': 'version_in',      'nicename': 'Render\nIn',    'datatype': 'int'},
	    {'name': 'version_out',     'nicename': 'Render\nOut',   'datatype': 'int'},
	    {'name': 'length_version',  'nicename': 'Render\nLength','datatype': 'int'},

	    {'name': 'snip_head',       'nicename': 'Snip\nHead',     'datatype': 'int'},
	    {'name': 'snip_tail',       'nicename': 'Snip\nTail',     'datatype': 'int'},

	    {'name': 'comments',        'nicename': 'Editorial\nComments','datatype': 'str', 'hidden':True},
	    {'name': 'errors',          'nicename': 'Footage\nErrors','datatype': 'str'},

	    TaskColumn('task:render',    'Render',   editable=False,   **{'width':33, 'step':'render',   'headerIcon':qicons.tasks.comp_12.getQPixmap()}),
	    TaskColumn('task:comp',      'Comp',     editable=False,   **{'width':33, 'step':'comp',   'headerIcon':qicons.tasks.comp_12.getQPixmap()}),

	    {'name': 'size',            'nicename': '\nSize',         'datatype': 'str', 'align':'right'},
	    {'name': 'rendered',        'nicename': '\nRendered',     'datatype': 'str', 'align':'right'},
	    {'name': 'media',           'nicename': '\nMedia',        'datatype': 'str', 'editable':True}
	]

	_column_widths = {'clip_name': 153,
	                  'uses': 33,
	                  'comments': 100,
	                  'edit_in': 47,
	                  'edit_out': 47,
	                  'edit_in_tc': 70,
	                  'edit_out_tc': 70,
	                  'edit_source_in': 30,
	                  'edit_source_out': 32,
	                  'footage_head': 40,
	                  'footage_tail': 40,
	                  'status': 50,
	                  'id': 30,
	                  'length_edit': 47,
	                  'length_shot': 45,
	                  'length_version': 47,
	                  'media': 524,
	                  'seqname': 50,
	                  'shotname': 81,
	                  'snip_head': 37,
	                  'snip_tail': 36,
	                  'version_in': 49,
	                  'task:comp': 50,
	                  'task:render': 30,
	                  'version_out': 45}
	for c in columns:
		c['width'] = _column_widths.get(c['name'], 80)
		#c['html'] = True
	del(_column_widths, c)

	def __init__(self):
		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self.set_colors()

		for k in 'edit_in_tc edit_out_tc edit_in edit_out'.split(' '):
			self.columns_by_name[k]['tooltip'] = 'Reel edit position (from Premiere)'

		for k in 'edit_source_in edit_source_out edit_in edit_out'.split(' '):
			self.columns_by_name[k]['tooltip'] = 'Individual cut in/out (in Premiere), relative to each Quicktime\'s start frame'


		for k in 'footage_head footage_tail length_shot'.split(' '):
			self.columns_by_name[k]['tooltip'] = 'qShot frame numbers'

		for k in 'version_in version_out length_version'.split(' '):
			self.columns_by_name[k]['tooltip'] = 'Rendered image sequence frame numbers'

		for k in 'snip_head snip_tail'.split(' '):
			self.columns_by_name[k]['tooltip'] = 'Editorial changes (when rendeed footage is longer than cut. Double check these in Hiero'

	def set_colors(self):
		# background colors
		named = self.columns_by_name

		# edit_in_tc edit_out_tc
		for cn in 'edit_in edit_out edit_source_in edit_source_out length_edit'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  Color2((36,50,38))#((36,42,51))

		for cn in 'footage_head footage_tail length_shot'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  Color2((50,36,48))

		for cn in 'version_in version_out length_version'.split(' '):
			if cn in named:
				named[cn]['backgroundColor'] =  Color2((36,42,51))
##						             [(228, 228, 240), (36,42,51)],
##						             # dark row > windows theme / maya theme
##						             [(222, 222, 240), (31,37,44)])
##
##		if 'edit_in' in named:
##			for cn in ('edit_in', 'edit_out'):
##				named[cn]['backgroundColor'] = (
##					                     [(242, 227, 225), (36,50,38)],
##					                     [(237, 219, 216), (33,45,32)])
##
##		for cn in ('duration', 'seconds'):
##			named[cn]['backgroundColor'] = (
##					                 [(228,242,225), (50,36,48)],
##					                 [(219,237,216), (44,32,45)])



class CutPage_Data(DisplayData):
	#def setText(self, k, i, row):
	#	super(ConformPage_Data, self).setText(k, i, row)

	def SET_COLOR_2(self, bg_text, key, row, rowdata, color=None):
		color = None
		if bg_text=='text':
			value = rowdata[key]
			if key in ('snip_head', 'snip_tail'):
				if value == 0:
					color = Color2('grey')
				else:
					color = Color2('orange')

			elif key=='uses' and value==1:
				color = Color2('grey')


			elif key=='media' and value == 'MISSING':
				color = Color2((255,50,50))

			elif key=='size' and value>4000:
				color = Color2((255,50,50))

			elif key=='media' and value.lower().endswith('exr'):
				color = Color2((0,200,0))


			elif key in ('footage_head', 'version_in'):
				if rowdata['version_in']\
				   and rowdata['footage_head'] != rowdata['version_in']:
					color = Color2((255,50,50))

			elif key in ('length_edit', 'length_shot', 'length_version'):
				if rowdata['length_edit'] > rowdata['length_shot']:
					color = Color2((255,50,50))
				elif rowdata['length_version']\
					 and rowdata['length_edit'] != rowdata['length_version']:
					color = Color2('orange')
				elif rowdata['length_edit'] != rowdata['length_shot']:
					color = Color2('pink')

			elif key=='clip_name':
				if not rowdata['shotname']:
					color = Color2((255,50,50))

			elif key=='status':
				if value=='missing':
					color = Color2((255,50,50))
				if value=='error':
					color = Color2((255,50,50))
				if value=='snip':
					color = Color2('orange')
				if value=='unfin':
					color = Color2('yellow')


		super(CutPage_Data, self).SET_COLOR_2(bg_text, key, row, rowdata, color)

	def setRowData(self, i, rowdata):
		row = super(CutPage_Data, self).setRowData(i, rowdata)

		t1 = str(rowdata['edit_in'])
		t2 = str(rowdata['edit_out'])
		row['edit_in']['value_display'] = '%s %s' % (t1[:-3], t1[-3:])
		row['edit_out']['value_display'] = '%s %s' % (t2[:-3], t2[-3:])

		row['edit_in_tc']['value_display']  = self.timecode(rowdata['edit_in_tc'])
		row['edit_out_tc']['value_display'] = self.timecode(rowdata['edit_out_tc'])

		return row

	def setTooltip(self, i, row):
		for k in 'id clip_name uses seqname shotname'.split(' '):
			row[k]['tooltip'] = '<pre>'+row['lines']+'</pre>'
		row['comments']['tooltip'] = row['comments']['value']
		row['errors']['tooltip'] = row['errors']['value']
		row['media']['tooltip'] = row['media']['value']


	def timecode(self, tc):
		#tc = '<font color=grey>%s</font>%s:%s:%s' % (tc[:3],tc[3:5],tc[6:8],tc[9:11])
		tc = '<font color=grey>%s#@%s#:@%s#:@%s' % (tc[:3],tc[3:5],tc[6:8],tc[9:11])
		tc = tc[:3] + tc[3:].replace(':', '<font color=grey>:</font>')
		tc = tc.replace('@','<font color=lightblue>').replace('#','</font>')
		return tc
##		#tc = '01:01:00:10'
##		splat = [tc[:3]]
##		y = 0
##		for x in tc[3:]:
##			if x in ('0',':') and (':0' in splat[y] or ':' in splat[y]):
##				splat[y] += x
##			else:
##				splat.append(x)
##				y += 1
##
##		text = []
##		for chunk in splat:
##			if ':' in chunk:
##				#text.append('<font color=grey>%s</font>' % chunk)
##				text.append(chunk)
##			else:
##				#text.append(chunk)
##				text.append('<font color=lightblue>%s</font>' % chunk)
##
##		return ''.join(text)

class CutMenu(QtGui.QMenu):

	def __init__(self, parent, position):
		super(CutMenu, self).__init__(parent)

		self.selected = parent.getSelected()
		self.single = len(self.selected)==1
		self.first = self.selected and self.selected[0] or {}


		makeAction(self, 'Play Selected',
		           self.play,
		           qicons.film.play_smallArrow_darktheme,
		           enabled=self.first)

		makeAction(self, 'Open Comp Folder',
		           self.folder_open,
		           qicons.folder_open,
		           enabled=self.first)

		makeAction(self, 'Search for renders',
		           self.search_for_renders,
		           qicons.actions.refresh,
		           enabled=self.first)

	def play(self, *x):
		shots = []
		for s in self.selected:
			s = s.sourcedata
			data = {
			    'image_sequence': s['media'],
			    'cut_in': s['version_in'],
			    'cut_out': s['version_out']
			}
		shots.append(data)

		import qshot.programs.rv.play
		playlist = qshot.programs.rv.play.PlayList('pelle2', shots)
		playlist.play()


	def folder_open(self, *x):
		imseq = self.first.sourcedata['media']
		Path(imseq).parent.startfile()


	def search_for_renders(self, *x):
		conform.SHOTS['shots'] = None
		seqnames = [s.sourcedata['seqname'] for s in self.selected]
		seqnames = sorted(set(seqnames))

		bat = Path().tempfile(suffix='.bat')

		cmd = (qshot.ROOT + '/conform_scan_versions.py '
		       '"%s"' % ','.join(seqnames))
		bat.write(cmd)
		bat.startfile()
		print cmd


class CutPage(MiscPage):
	type = 'Cut'
	_column_config = ConformColumns()

	_classes = {
	    'Data': CutPage_Data,
	    'ViewContextMenu': CutMenu,
	}
	#def __init__(self, *args, **kwargs):
	#	super(CutPage, self).__init__(*args, **kwargs)
	#self.	self.load('_init__')

	def _set_toolbar(self):
		self.toolBar = ConformToolbar(None, self.type)
		self.toolBar.play.connect(self.cmd_play)
		self.toolBar.filters_changed.connect(
		    lambda: self.load('filters_changed', -1))

		self.toolBar.reel_combo.currentIndexChanged.connect(
		    lambda i: self.load(caller='combo', num=i))

		self.toolBar.group_by_seq.connect(lambda:
		                self.view().setGrouping('seqname'))

		return self.toolBar


	def load(self, caller='a', num=-1, *args, **kwargs):
		if caller=='Main.reload_page':
			conform.SHOTS['shots'] = None

		self.widget.setCursor(Qt.BusyCursor)
		self.clear()

		if num == -1:
			num = self.toolBar.reel_combo.currentIndex()

		filters = {
		    'ok':        self.toolBar.cb_all.isChecked(),
		    'errors':    self.toolBar.cb_errors.isChecked(),
		    'unfin':     self.toolBar.cb_not_fin.isChecked(),
		    'trim': self.toolBar.cb_head_tail.isChecked(),
		}

		if num==5:
			edlfile = 'ALL'
		else:
			edlfile = EDLFILES[num]

		data = conform.main(edlfile)
		used = {}

		for d in data:
			used.setdefault(d['clip_name'],[])
			used[d['clip_name']].append(d)


		filtered_data = []
		for d in data:
			if not filters['ok'] and d['status'] == 'ok':
				continue
			if not filters['errors'] and d['status'] in ('missing', 'error'):
				continue
			if not filters['trim'] and d['status'] == 'trim':
				continue
			if not filters['unfin'] and d['status'] == 'unfin':
				continue

			d['type'] = 'Cut'
			d['uses'] = len(used[d['clip_name']])

			if not d['media']:
				d['media'] = 'MISSING'

			filtered_data.append(d)

		self._on_data_loaded(filtered_data)

		self.view().header().setSortIndicatorShown(False)

		self.toolBar.set_info(edlfile)
		self.widget.setCursor(Qt.ArrowCursor)


	def cmd_play(self, *x):
		shots = []
		for s in self.view().getSelected():
			s = s.sourcedata
			data = {
			    'image_sequence': s['media'],
			    'cut_in': s['version_in'],
			    'cut_out': s['version_out']
			}
		shots.append(data)

		import qshot.programs.rv.play
		playlist = qshot.programs.rv.play.PlayList('pelle2', shots)
		playlist.play()




class ConformToolbar(toolbar.EntityToolBar):
	__debug = qshot.loggers.register_logger('qgui.toolbars.ConformToolbar').debug

	group_by_seq = QtCore.pyqtSignal()
	play = QtCore.pyqtSignal()
	filters_changed = QtCore.pyqtSignal()

	def add_items(self):
		self.__log.debug('')

		self.layout.addWidget(QtGui.QLabel('Select Reel: '))
		self.reel_combo = QtGui.QComboBox()
		edls = EDLFILES[:]
		edls.insert(5, 'ALL')
		for f in edls:
			if f=='ALL':
				self.reel_combo.addItem(f)
			else:
				self.reel_combo.addItem(f.name)
		self.layout.addWidget(self.reel_combo)

		self.add_spacer(self.layout, 10,1,False)

		self.info = QtGui.QLabel()
		self.layout.addWidget(self.info)

		self.add_spacer(self.layout, 20,1,False)

		self.group_by_seq_button = QtGui.QPushButton('Group by Seq')
		self.layout.addWidget(self.group_by_seq_button)
		self.group_by_seq_button.clicked.connect(lambda x: self.group_by_seq.emit())


		icondir = Path(__file__).parent.parent / 'treeview/ui/icons/view_settings/'
		self.group_by_seq_button.setIcon(
		    qicons.Icon(icondir+'grouping-darkbg.png').getQIcon())


		self.add_spacer(self.layout, 20,1,False)
		self.play_button = QtGui.QPushButton('Play Selected')
		self.play_button.setIcon(qicons.film.play_smallArrow_darktheme.getQIcon())
		self.layout.addWidget(self.play_button)
		self.play_button.clicked.connect(lambda x: self.play.emit())

		self.add_spacer(self.layout, 20,1,False)
		self.layout.addWidget(QtGui.QLabel('Show:  '))

		self.cb_all       = QtGui.QCheckBox('Ok ')
		self.cb_errors    = QtGui.QCheckBox('Errors ')
		self.cb_not_fin   = QtGui.QCheckBox('Not Final ')
		self.cb_head_tail = QtGui.QCheckBox('Head/Tail ')

		for cb in (self.cb_all, self.cb_errors, self.cb_not_fin, self.cb_head_tail):
			self.layout.addWidget(cb)
			cb.setChecked(True)
			cb.clicked.connect(lambda *x: self.filters_changed.emit())

		self.add_spacer(self.layout, 1,1,True)
		helpbutt = QtGui.QPushButton('Help')
		self.layout.addWidget(helpbutt)
		helpbutt.clicked.connect(self.showHelp)

	def showHelp(self, *x):
		class Dialog(QtGui.QDialog):
			def __init__(self, parent):
				assert parent is not None
				QtGui.QDialog.__init__(self, parent)

				self.layout = QtGui.QHBoxLayout(self)
				self.layout.setMargin(0)

				pixmap = QtGui.QPixmap(r'S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\resources\doc\conform.png')
				label = QtGui.QLabel()
				label.setPixmap(pixmap)
				self.layout.addWidget(label)
				self.show()
		Dialog(self)


	def set_info(self, edlfile):
		if edlfile=='ALL':
			self.info.setText('')
		else:
			self.info.setText('%s'\
			        % (Path(edlfile).modified().format('%A %B %d, %H:%M')))


