

	def setRowColor(self, shot, color, **kwargs):
		return
		if LOG_ALL: self.__debug('')
		row = [row for row in self.data() \
		       if row['image_sequence']['value'] == shot['image_sequence']]
		#for r in self.data()])
		if row:
			for c in row[0]:
				# oh but for CHRIST sake - refactor this p[iece of shit
				if c in ('_ROWNUM','_SOURCE_DATA'):
					continue
				if isinstance(row[c], dict): # refactor refactor refactor
					row[c]['backgroundColor'] = color
			#self.data().setColor(row[0]['_ROWNUM'], row, 'backgroundColor')
	"""
		def setRowColor(self, i, row, color):
		if LOG_ALL: self.__debug('')
		for c in row:
			# oh but for CHRIST sake - refactor this p[iece of shit
			if c in ('_ROWNUM','_SOURCE_DATA'):
				continue
			if isinstance(row[c], dict): # refactor refactor refactor
				row[c]['backgroundColor'] = color
		self.data().setColor(i, row, 'backgroundColor')
	"""




##class DjViewThread(_ThreadBase):
##	def __init__(self, parent, imseq):
##		super(DjViewThread, self).__init__(parent)
##		self.__debug('')
##		self.seqname = seqname
##
##	def run(self):
##		self.__debug('')
##		import qshot.gui.datatypes.qube_render as qube
##		jobs = qube.pelle_render_info(self.seqname)
##		self.__signal('emit data_loaded - %s jobs' % len(jobs))
##		self.data_loaded.emit(jobs)

##class ExportThread(object):
##
##
##	# --------------------------------------------------------------------------
##
##	def __thread_events(self, shot):
##		1
##
##	def onJobStart(self, i):
##		return
##		self.__debug('')
##		row = self.current_jobs[i] # needs to be signalled from the Export class or something
##		row['status']['value_display'] = 'Working'
##		self.setRowColor(i, row, 'darkGreen')
##		self.model().layoutChanged.emit()
##
##	def onJobDone(self, i):
##		return
##		self.__debug('')
##		row = self.current_jobs[i]['_row__DATA_shitalooba']
##		row['status']['value_display'] = 'Done'
##		self.setRowColor(i, row, 'darkBlue')
##		self.model().layoutChanged.emit()
##
##	def onJobFailed(self, i):
##		return
##		self.__debug('')
##		row = self.current_jobs[i]['_row__DATA_shitalooba']
##		row['status']['value_display'] = 'Failed'
##		self.setRowColor(i, row, 'darkRed')
##		self.model().layoutChanged.emit()
##
##	def onJobCancelled(self, i):
##		return
##		self.__debug('')
##		row = self.current_jobs[i]['_row__DATA_shitalooba']
##		row['status']['value_display'] = 'Cancelled'
##		self.setRowColor(i, row, 'darkYellow')
##		self.model().layoutChanged.emit()
##		self.whenDone()
##
##	def onLicenseError(self, i):
##		return
##		self.__debug('')
##		row = self.current_jobs[i]['_row__DATA_shitalooba']
##		row['status']['value_display'] = 'No License'
##		self.model().layoutChanged.emit()
##
##	def whenDone(self):
##		#self.gui.buttonBox.setEnabled(True)
##		if self.rthreads[-1]:
##			self.__debug('quit and delete thread')
##			self.rthreads[-1].quit()
##			self.rthreads[-1] = None
##		else:
##			self.__debug('thread is dead already')