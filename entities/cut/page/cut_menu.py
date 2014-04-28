from qshot.qt import QtGui, QtCore, Qt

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

		raise Exception('Decrepated')
##		import qshot.programs.rv.play
##		playlist = qshot.programs.rv.play.PlayList('pelle2', shots)
##		playlist.play()


	def folder_open(self, *x):
		imseq = self.first.sourcedata['media']
		Path(imseq).parent.startfile()


	def search_for_renders(self, *x):
		conform.SHOTS['shots'] = None
		seqnames = [s.sourcedata['seqname'] for s in self.selected]
		seqnames = sorted(set(seqnames))

		bat = Path().tempfile(suffix='.bat')

		cmd = (qshot.rootdir + '/conform_scan_versions.py '
		       '"%s"' % ','.join(seqnames))
		bat.write(cmd)
		bat.startfile()
		print cmd