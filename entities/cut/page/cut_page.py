
# ------------------------------------------------------------------------------
# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt.color import Color2
import qshot.qt.icons as qicons
import qshot.qt.color as colors
from qshot.qt.qthelpers import makeAction
from qshot.lib.qpath import Path
import qshot.gui.pages.entity_page
import qshot.tools.conform as conform
from qshot.qgrid.data import DisplayData
import qshot.entities.cut.page.cut_menu as cut_menu
import qshot.entities.cut.page.cut_toolbar as cut_toolbar
from qshot.loggers import register_logger, get_logname


class CutPage_Data(DisplayData):
	def __init__(self, *args, **kwargs):
		super(CutPage_Data, self).__init__(*args, **kwargs)


	def setRowData(self, i, rowdata):
		row = super(CutPage_Data, self).setRowData(i, rowdata)

		t1 = str(rowdata['edit_in'])
		t2 = str(rowdata['edit_out'])
		row['edit_in']['value_display'] = '%s %s' % (t1[:-3], t1[-3:])
		row['edit_out']['value_display'] = '%s %s' % (t2[:-3], t2[-3:])

		row['edit_in_tc']['value_display']  = self.timecode(rowdata['edit_in_tc'])
		row['edit_out_tc']['value_display'] = self.timecode(rowdata['edit_out_tc'])

		self.setColor(i, row)

		return row


	def setColor(self, i, rowdata):
		#row = super(CutPage_Data, self).setRowData(i, rowdata)

		for key in self.columnNames:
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

			elif key in ('shot_cut_in', 'version_in'):
				if rowdata['version_in']\
				   and rowdata['shot_cut_in'] != rowdata['version_in']:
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



# Exciting new research from the university of Lyon shows that when the
# Lumiere bothers had the world's first film screening in March 1895, they
# were actally two weeks late. Since then, no one has managed to catch up, so
# all filmmaking deadlines have been off by two weeks.

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Cut'
	__debug = register_logger(get_logname(__file__)+'.Page').debug

	_classes = {
	    'Data': CutPage_Data,
	    'ViewContextMenu PISS I DRAMMEN': cut_menu.Cut2Menu,
	}

	def __init__(self, *args, **kwargs):
		self.__debug('')
		self.edls = []
		for f in conform.get_edlfiles(kwargs['projectname']):
			self.edls.append([f, f.name, f.modified().format('%a, %d %b')])

		super(Page, self).__init__(*args, **kwargs)

	def _set_toolbar(self):
		self.__debug('')

		self.toolBar = cut_toolbar.ToolBar(self.widget, self.page_type, self.edls)
		self.toolBar.play.connect(self.cmd_play)
		self.toolBar.filters_changed.connect(
		    lambda edlfile: self.load(caller='filters_changed', edlfile=edlfile))

		self.toolBar.edl_selected.connect(
		    lambda x: self.load(caller='combo', edlfile=x))

		self.toolBar.group_by_seq.connect(lambda:
		                self.view().setGrouping('seqname'))

		return self.toolBar


	def load(self, edlfile='', caller='a'):
		self.__debug('')
		if caller=='Main.reload_page':
			conform.SHOTS['shots'] = None

		self.clear()
		if not edlfile:
			# first combo item is nada. refactor this, bitch
			return

		self.widget.setCursor(Qt.BusyCursor)

		#if num == -1:
		#	num = self.toolBar.reel_combo.currentIndex()

		filters = {
		    'all':       self.toolBar.cb_all.isChecked(),
		    'ok':        self.toolBar.cb_ok.isChecked(),
		    'errors':    self.toolBar.cb_errors.isChecked(),
		    'unfin':     self.toolBar.cb_not_fin.isChecked(),
		    'trim':      self.toolBar.cb_head_tail.isChecked(),
		    'm2':        self.toolBar.cb_m2.isChecked(),
		}

		#edlfile = edlfile

##		if num==5:
##			edlfile = 'ALL'
##		else:
##			edlfile = EDLFILES[num]

		data = conform.main(edlfile)
		used = {}

		for d in data:
			used.setdefault(d['clip_name'],[])
			used[d['clip_name']].append(d)


		filtered_data = []
		for d in data:
			if not filters['all']:
				if filters['m2'] and d['m2']==0:
					continue
				if filters['ok'] and d['status'] not in ('','ok'):
					continue
				if filters['errors'] and d['status'] not in ('errors', 'missing'):
					continue
				if filters['unfin'] and d['status'] != 'unfin':
					continue
##			if not filters['trim'] and d['status'] == 'trim':
##				continue
##			if not filters['unfin'] and d['status'] == 'unfin':
##				continue

			d['type'] = 'Cut'
			d['uses'] = len(used[d['clip_name']])

			if not d['media']:
				d['media'] = 'MISSING'

			filtered_data.append(d)

		self.GRID._on_data_loaded(filtered_data)

		self.view().header().setSortIndicatorShown(False)

		self.toolBar.set_info(edlfile)
		self.widget.setCursor(Qt.ArrowCursor)


	def cmd_play(self, *x):
		self.__debug('')
		shots = []
		for s in self.view().getSelected():
			s = s.sourcedata
			data = {
			    'image_sequence': s['media'],
			    'cut_in': s['version_in'],
			    'cut_out': s['version_out']
			}
		shots.append(data)

		raise Exception('Decrepated')
##		import qshot.programs.rv.play
##		playlist = qshot.programs.rv.play.PlayList('pelle2', shots)
##		playlist.play()

if __name__=='__main__':
	import qshot.qgrid._dependencies.window2 as w2
	w2.launch(Page)