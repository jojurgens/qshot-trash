

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __threads():pass

	def _on_found_imseq(self, shotname, imseq, emit_layoutChanged=True): # todo: move UP ^
		self.__debug('')

		row = self.data().find_one('code', shotname)
		row['image_sequence_info'].inject(imseq)
		row['image_sequence'].inject(imseq)
		return

		# signalled by ImseqThread for each imseq that is found.
		# Adds the imseq path to TreeView.Data *and* shotlist

##		if loggers.annoying_logging['gui.threads.ImseqThread']:
##			self.__signal('')
		if self.type=='Take':
			imseq, imseq_info = imseq['HACK']
		else:
			imseq = imseq[0] # passed inside list, to preserve object
			imseq_info = imseq.info

		# solan imseq takes hacking
		if self.projectname=='solan' and '_VERSION' in imseq:
			imseq = ''

		# update view's data
		# TODO: refactor, extract row get?
		# solamn thumbnail thread has similar
		rows = [(i,s) for i, s in enumerate(self.data())\
	              if s['name']['value']==shotname]
		if not rows:
			return
		else:
			rownum, row = rows[0]
		del(rows, i, s)

		for k in ('value', 'value_display', 'value_edit', 'value_sort'):
			row['image_sequence'][k] = imseq
		row['image_sequence_info'] = imseq_info

		# todo: solan/pelle specific
		if '%' in imseq and not imseq_info['missing']:
			# beta hack
			try:
				# hm, this or cut in/out. audio gonna be wrong
				imseq_realpath = imseq % imseq_info.get('framerange',
					        imseq_info.get('VERSION_framerange'))[0]
			except:# solan takes BETA HACK
				try:
					imseq_realpath = str(imseq) % imseq_info['framerange'][0]
				except:
					imseq_realpath = 'ERROR-3939'

			row['image_sequence']['value_display'] = imseq

		if 'imseq_status' in row:
			row['imseq_status'].update({
		        'value': imseq_info,
		        'value_display': imseq_info['status']
		    })

		if imseq_info.get('modified_str'):
			row['_SOURCE_DATA']['image_sequence_info'] = imseq_info['modified_str']
			row['image_sequence_info'].update({
			    'value': imseq_info['modified_str'],
			    'value_display': '%s\n%s old' % (imseq_info['modified_str'],
			                                     imseq_info['modified_age'])
			})

		# CHANGE THIS TO NEW STYLE
		#self.data().setTooltip(rownum, row)
		#self.data().setText_imseq_html(row)

		if emit_layoutChanged and self.projectname!='solan':
			self._emit_layoutChanged()

		# update original shotlist
		if str(shotname) not in self.SHOTLIST.named:
			# todo: cancel old thread
			# most likely, this is from and old thread and no longer interesting
			print 'Cancel outdated thread callback', str(shotname)
			return

		self.SHOTLIST.named[str(shotname)].update({
	        'image_sequence': unicode(imseq),
	        'image_sequence_info': imseq_info
	    })

		if self.projectname=='solan':
			import qshot.solan.solan_imseqs
			if CONFIG.reload_scripts: reload(qshot.solan.solan_imseqs)
			return qshot.solan.solan_imseqs.solan_Shot__on_found_image_sequence(
			    self, row, imseq, imseq_info, emit_layoutChanged)

		return row

	def has_thumbnails(self):
		return any([c['datatype']=='image' for c in self.columns()])

	def _use_thumbnailthread(self):
		if self.projectname=='solan':
			return False
		return CONFIG.THUMBNAIL_THREAD


	def _run_thumbnail_thread(self):
		if not CONFIG.RUN_THUMBNAIL_THREAD:
			return
		thumbnails = []
		self.SHOTLIST.get_thumbnails()
		for i, row in enumerate(self.data()):
			# why the fuck doesn't this work?:
			thumbnails.append([row['name']['value'], self.SHOTLIST[i].thumbnail])
			#row['thumbnail']['value'] = ''

		self.thread_stop('load_thumbnails') # to page load
		self.thread_stop('refresh_thumbnails')

		def on_loaded_thumbnail(shot, thumbnail):
			shot, thumbnail = str(shot), str(thumbnail)
			rows = self.data().find('name', shot)

			if self.type=='Shot' and shot.split('_')[0] != self.seqname:
				self.__debug('thumbnail thread mismatch: %s/%s'\
				             % (self.seqname, Path(thumbnail).name))

			if rows:
				rows[0]['thumbnail']['value'] = str(thumbnail)
				self._emit_layoutChanged()

		thread1 = self.threads.run_load_thumbnails(thumbnails)
		thread1.loaded_thumbnail_pixmap.connect(on_loaded_thumbnail)