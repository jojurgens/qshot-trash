class CutList(object):

	def apply_overrides(self):#, offset_global_apply, offset_global_value):
		self._log.debug('')
		args = self.args
		print 'CutList.apply_overrides', str(args)

		if not self.PROJECT['code']=='solan':
			self.set_startframe_local()#**self.args)
			self.rename_shots() # hmmm

##		# if solan and blah blah blah
##		# auto override banana galore
##		self.set_image_sequence('imseq', args['imageplanes_create'],
##		                        args['imseq_use_editdir'], args['imseq_use_shotdir'])

		self.overrides = self.get_overrides()


	def get_editdir_paths(self, seqname, shotname, cut_in):
		self._log.debug2('')
		if not self.edit_paths:
			get_edit_paths = projectpaths.Paths().get_edit_paths
			self.edit_paths = get_edit_paths(#placeholder_strings = True,
			                                 projectname = self.PROJECT['code'],
			                                 project_type = 'feature',
			                                 projectdir = 'N:/' + self.PROJECT['code'], # duck me
			                                 seq_based = True,
			                                 cut_in = '#',
			                                 seqname = 'SEQ_NAME',
			                                 shotname = 'SHOT_NAME',
			                                 step = 'animatic',
			                                 imseq_separator = '_')

		ppaths = self.edit_paths.replace([('SEQ_NAME',seqname),
		                                  ('SHOT_NAME', seqname),
		                                  ('#', str(cut_in).zfill(self.padding))],
		                                 return_dict = True)

		return ppaths

	def set_image_sequence(self, key, do_it, use_editdir=True, use_shotdir=False):
		'''Attempts to figure out which image sequence to use, based on EditPaths
		settings. If edit project already uses image sequences, we'll just use that.

		cut_in------------------------><--------------------------cut_out
		head_in---> <-------source_in    source_out--------> <---tail_out
		            <-------edit_in      edit_out----------> <---tail_out
		|----------|----------------------------------------|-----------|
		|          |                                        |           |
		|----------|----------------------------------------|-----------|
		'''
		self._log.debug2('')
		def is_imseq(pth):
			# Check if already using image sequence in Premiere.
			# (Not in FinalCut. For obvious reasons. How pathetic)
			ext = Path(pth).ext[1:].lower()
			return ext in ('jpg', 'png')

		if not do_it and key=='clip':
			# I think we're restoring to original here. How is this called?
			for s in self.shots:
				s['clip'] = s['clip_orig']
		else:
			seqName = self.get_seqname()

			for s in self.shots:
				clip = Path(s['clip'])
				edit_paths = self.get_editdir_paths(seqName, s['name'], s['cut_in_orig'])# apply override on imseq?

				if self.PROJECT['code']=='solan2':
					seqname = s['name'].split('_')[0]
					shotname = s['name']
					num = s['edit_in']
					imseq = r'N:\solan2\editorial\animatic\animatic2\{seqname}\{shotname}\{shotname}.{num:05d}.jpg'
					imseq = imseq.format(**locals())
				else:
					imseq = edit_paths['image_sequence']

				s[key] = imseq
				s['image_sequence'] = imseq
				s['clip'] = imseq
				s['clip_orig'] = imseq
				s['thumbnail'] = imseq


		self.overrides = self.get_overrides()





class CutListController(object):
	def cmd_setSeqName(self):
		# todo: Why is this triggered multiple times?
		self._log.info('OLSEN HACK')
		#name = 'q002.0' # olsenbanden
		#if self.CUTLIST.seqname == name:
		#	return
		self.CUTLIST.seqname = str(name)
##		#if hasattr(self.CUTLIST, 'shots_renamed'):
		self.cmd_rename_shots()


	def cmd_set_audio_offset(self, selectedOnly=False):
		self._log.info('')
		self.assertShots()
		shots = selectedOnly and self.getSelectedShots() or self.getEnabledShots()

		set_audio_offset(shots)

		self.updateView()
		#self.box_rv.play(shots, audio_export=True)

	def updateData(self, what, value):
		# ...

		if what=='imageplanes_create':
			#self.CUTLIST.set_imageplanes_create(self.checkBox_imageplanes_create.isChecked())
			print 'imageplanes_create not implemented'

		elif what=='imseq_use_editdir':
			#self.cmd_set_image_sequence(**options)
			print 'cmd_set_image_sequence not implemented'

		elif what=='imseq_use_shotdir':
			#self.cmd_set_image_sequence(**options)
			print 'cmd_set_image_sequence not implemented'


	def cmd_play(self, selectedOnly=False, audioOffset=None):
		self._log.debug('')
		seqname = self.CUTLIST.get_seqname()
		paths = self.CUTLIST.edit_paths.replace([('SEQ_NAME', seqname)])

		gaps = 0
		if audioOffset is None:
			audioOffset = qth.getValue(self.option__play_offsets)
		if audioOffset:
			gaps = 2
		elif qth.getValue(self.option__gaps_apply):
			# Get gap options from rv tab. This is overridden if playing heads & tails
			gaps = qth.getValue(self.option__gap)

		shots = self.get_rv_shotdata(selectedOnly, audioOffset)

		# TEMP HACK 2013
		audio = r'N:\%s\editorial\sequences\SEQ\audio\SEQ_v001.wav' % self.PROJECT
		audio = audio.replace('SEQ', seqname)

		for s in shots:
			s['audio'] = audio
		self.box_rv.play(shots, audio, gaps, outfps=24, rv32=audioOffset, audioOffset=audioOffset)



	def get_rv_shotdata(self, selectedOnly, audioOffset=False):
		self._log.debug('')
		shots = selectedOnly and self.getSelectedShots() or self.getEnabledShots()
		# Use original imseq frame numbers, not offset ones
		# TODO: All the ways of managing frame numbers, with animatic vs real edit
		shots = [s.copy() for s in shots]

		for s in shots:
			if not s['audio']:
				editPaths = self.CUTLIST.edit_paths
				s['audio'] = editPaths.audio.replace('.wav', '_BEEP.wav')

		if audioOffset:
			# use ofset numbers instead of real number
			for s  in shots:
				s['cut_in'] = s['audio_in']
				s['cut_out'] = s['audio_out']
		else:
			for s  in shots:
				s['cut_in'] = s['cut_in_orig']
				s['cut_out'] = s['cut_out_orig']
		return shots


class CutListGui:
	def __makeAccordions(self):
		self._log.debug2('')
		from qtlib.accordion.accordionwidget import AccordionWidget
		self.gui.accordions = {}
		for groupBox in ('sequenceName', 'commands', 'frameOffset',
		                 'tracks', 'mayaOptions'):
			box = getattr(self, 'groupBox_'+groupBox)
			boxWidth = box.width()
			boxHeight = box.height()
			accordion = AccordionWidget(self.gui.centralwidget)
			accordion.addItem(groupBox, box)
			#accordion.setMinimumWidth(200)
			accordion.setMinimumWidth(boxWidth)
			accordion.setMaximumWidth(boxWidth)
			accordion.setMinimumHeight(boxHeight+20)
			accordion.setMaximumHeight(boxHeight+20)
			accordion.setVerticalScrollBarPolicy(qc.Qt.ScrollBarAlwaysOff)
			accordion.setHorizontalScrollBarPolicy(qc.Qt.ScrollBarAlwaysOff)
			self.gui.verticalLayout_9.addWidget(accordion)
			self.gui.accordions[groupBox] = accordion

			box.setFlat(True)
			box.setTitle('')



	def setDefaults(self):
		self._log.debug2('')
		# temp hack: frame overrides and shit
		boxes = ('options__offset_apply options__offset_minimum_apply '
		         'options__offset_start_on_hundred').split(' ')
		for b in boxes:
			box = getattr(self.gui, b)
			box.blockSignals(True)
			box.setChecked(self.PROJECT['code'] in ('pelle2', 'knutsen',
			                                        'elias', 'olsenbanden2016'))
			box.blockSignals(False)



	def onRowClicked(self, index):
		self._log.debug2('')
		if index == self.VIEW._lastClicked:
			return # Stop when firing multiple times. Why does it?
		self.VIEW._lastClicked = index

		data = index.internalPointer().itemData
		data = dict([(cell['name'], cell['value_display']) for cell in data])

		print ('CutListGui.onRowClicked: '
			   '%(name)s - local time: %(cut_in)s-%(cut_out)s, '
			   'global time: %(edit_in)s-%(edit_out)s')  % data


	def initBottomBar(self):
		return
##		toolBar = self.window.bottomBar = self.gui.toolBar = qg.QToolBar(self.window)
		self.window.addToolBar(qc.Qt.BottomToolBarArea, toolBar)
		self.gui.toolBar.setMaximumHeight(30)
		self.gui.toolBar.setMovable(False)
		self.gui.toolBar.setFloatable(False)

		checkBox_auto = qg.QCheckBox()
		checkBox_auto.setText('Auto Set Range')
		self.gui.toolBar.addWidget(checkBox_auto)

		button = qg.QPushButton()
		button.setText(' Set Range to All ')
		self.gui.toolBar.addWidget(button)

	def showAll(self):
		self._log.debug2('')
		self.VIEW.updateView(self.gui._data, groupBy=None, sortBy='cut_order')
		self.showAllAction.setDisabled(True)



##	def getColumnOrder(self, columnOrder=None):
##		self._log.debug2('')
####		print 'columnOrder',columnOrder
##		CONFIG.columns = columnOrder or self._columnOrder[:]
##		if not self.CUTLIST:
##			return CONFIG.columns
##		all_keys = sorted(self.CUTLIST.shots[0].keys())
##		CONFIG.columns.extend([k for k in all_keys if k not in CONFIG.columns])
##		return CONFIG.columns


##	def initSlots(self):
##		self._log.debug2('')
##		super(CutListGui, self).initSlots()
##
##		self.gui.action_Publish.triggered.connect(self.cmd_publish)
##		self.gui.action_Collect_Thumbnails.triggered.connect(self.cmd_collectThumbs)
##
##		self.gui.action_Export_All_Shots.triggered.connect(lambda x:self.cmd_convert(False))
##		self.gui.action_Export_Selected_Shots.triggered.connect(lambda x:self.cmd_convert(True))



QtGui = QtGui
class ProgressBarWin(QtGui.QDialog):
	def __init__(self, parent=None, app=None):
		super(ProgressBarWin, self).__init__(parent)
		self.app = QtGui.QApplication.instance()

		self.text = QtGui.QLabel('Starting')

		self.progressbar = QtGui.QProgressBar()
		self.progressbar.setMinimum(1)
		self.progressbar.setMaximum(100)

		mainLayout = QtGui.QVBoxLayout()
		mainLayout.addWidget(self.progressbar)
		mainLayout.addWidget(self.text)#, 1, 0)

		self.setLayout(mainLayout)
		self.setWindowTitle("Processing")
		self.show()
		self.app.processEvents()

	def update(self, text, progress=10):
		self.text.setText(text)
		self.progressbar.setValue(progress)
		print progress, text
		self.app.processEvents()




class ProgressDialog(object):
	def __init__(self, parent=None, app=None):
		#super(ProgressBarWin, self).__init__(parent)
		self.app = QtGui.QApplication.instance()

		progress = QtGui.QProgressDialog("Processing", "Cancel", 0, 100, parent)
		progress.setWindowModality(QtCore.Qt.WindowModal)
		progress.setAutoReset(True)
		progress.setAutoClose(True)
		progress.setMinimum(0)
		progress.setMaximum(0)
		#progress.setCancelButton(0)
		progress.resize(200, 100)
		progress.setWindowTitle('Doing bunch of stuff')
		progress.show()
		self.app.processEvents()
		self.pbar = progress

	def hide(self):
		self.pbar.hide()

	def show(self):
		self.pbar.show()

	def update(self, text, progress=10):
		#self.pbar.setValue(progress)
		self.pbar.setLabelText(text)
		print progress, text
		self.app.processEvents()



def set_audio_offset(shots): # q20 gap 50 WHATHE FUCK

	gap_before = 0
	for i, s in enumerate(shots):
		if i < len(shots)-1:
			next_shot = shots[i+1]
		else:
			next_shot = {'cut_in_orig': None}

		in_ = s['cut_in_orig'] #= s['cut_in']# source_in
		out = s['cut_out_orig']#= s['cut_out']# source_out

		if gap_before:
			s['audio_in'] = s['cut_in_orig'] - gap_before - 1

		if next_shot['cut_in_orig'] and (next_shot['cut_in'] - s['cut_out']) > 1:
			gap = float(next_shot['cut_in'] - s['cut_out'])
			gap = int(gap / 2) - 1
		else:
			gap = 0
		s['audio_out'] = s['cut_out_orig'] + gap - 1

		s['audio_offset'] = '%s, %s' % (gap_before, gap)
		#'orig: %s-%s; new: %s-%s; pre/post: %s/%s -- %s==%s'\
##	      % (s['cut_in_orig'], s['cut_out_orig'], s['audio_in'], s['audio_out'], gap_before, gap,
##	        s['cut_out_orig']+gap+gap_before,
##		    s['cut_out_orig']+gap+gap_before==next_shot['cut_in_orig'])

		if i < len(shots)-1 and next_shot['cut_in']-s['cut_out']>1: # if there's a gap
			# push gap onto next shot
			gap_before = shots[i+1]['cut_in'] - s['cut_out'] - 1

			gap_before = gap_before - gap - 2

	#for s in shots:
	#	print s['duration_summary']
	return shots