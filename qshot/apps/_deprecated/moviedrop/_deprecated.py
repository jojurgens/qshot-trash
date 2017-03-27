# moviedrop.py



class Scanner(object):


	def handleDroppedImseq(self, imseq, **kwargs):
		self.__debug(str(imseq))
		#gui = self.parent.gui
# removed dropping movie 
##		if isinstance(imseq, basestring): # does that happen?
##			# probably movie
##			if imseq in self.imseq_dict:
##				print 'Already loaded:', imseq.imseq_path
##				return
##
##			imseq_data = {'imseq_path': imseq,
##			              'name': Path(imseq).stem,
##			              'movie': True}
##			for k in ('_files', 'cut_duration', 'cut_in', 'image_info', 'thumbnail'):
##				imseq_data[k] = None
##
##			try:
##				info = get_movie_info(imseq)
##			except:
##				info = 'error'
##
##			imseq_data['image_info'] = info
##			imseq_data['info'] = info
##
##			self.imseq_dict[imseq] = imseq_data
##			self.imseq_list[imseq] = imseq_data


	def getData_updateView_WTF(self):
		
# removed kwargs handling		
##		kwargs = {}
##		kwargs.update({'shots': self.imseq_list})
##		kwargs.update({'projectname': gui.projectname})
##		#return output_paths.OutputPaths(**kwargs).data

# removed selectionChanged stuff
##		gui.on_selectionChanged()
##
##		if not self.imseq_list:
##			gui.view().clear()
##		else:
##			slectedRows = [x.sourcedata['image_sequence']\
##		                   for x in gui.view().getSelected()\
##		                   if not x.item.isGroupingRow]
		#self.data = []


# removed selectRows and more
##		gui.CONTROLLER.updateView(shotdata)

##			def select_rows_by_id(ids):
##				indexes = []
##				view = gui.CONTROLLER.viewManager.currentView
##				for index in view.getRows(indexes=True):
##					item = index.internalPointer()
##					if item.isGroupingRow:
##						continue
##					image_sequence = item.get('image_sequence')['value']
##					if image_sequence in ids:
##						indexes.append(index)
##				view.selectRows(indexes)
##
##			if slectedRows:
##				select_rows_by_id(slectedRows)

			# restore selection
			# todo: move this to qgrid.controller

		# ugly temp hacking

##		# cheap hack to ensure that boxView refreshes
##		if gui.CONTROLLER.viewManager.currentViewType in ('kuk_boxView', 'boxView', 'all'):
##			gui.CONTROLLER.boxView.hide()
##			gui.CONTROLLER.boxView.show()
##
##		QtGui.QApplication.processEvents()






##			def select_rows_by_id(ids):
##				indexes = []
##				view = gui.CONTROLLER.viewManager.currentView
##				for index in view.getRows(indexes=True):
##					item = index.internalPointer()
##					if item.isGroupingRow:
##						continue
##					image_sequence = item.get('image_sequence')['value']
##					if image_sequence in ids:
##						indexes.append(index)
##				view.selectRows(indexes)
##
##			if slectedRows:
##				select_rows_by_id(slectedRows)


##	def _fix_name_clashes(self, x):
##		# todo: output_paths.output_name doesnt work properly - N:\solan\asset\element
##		return
##		output_names = {}
##		for s in self.shots:
##			output_names.setdefault(s['output_name'], [])
##			output_names[s['output_name']].append(s)
##			if 'imseq_path' not in s:
##				s['imseq_path'] = s['image_sequence'] # hack blaaahhrggh
##
##		for name, movies in output_names.items():
##			if len(movies) > 1:
##				for i, mov in enumerate(sorted(movies, key=lambda x: x['imseq_path'])):
##					parentdir = Path(mov['imseq_path']).parent.name
##					mov['output_name'] = output_paths.output_name('', '%s - %s' % (parentdir,  mov['output_name']))
##
##		output_names = {}
##		for s in self.shots:
##			output_names.setdefault(s['output_name'], [])
##			output_names[s['output_name']].append(s)
##		for name, movies in output_names.items():
##			if len(movies) > 1:
##				for i, mov in enumerate(sorted(movies, key=lambda x: x['imseq_path'])):
##					name, ext = os.path.splitext(mov['output_name'])
##					mov['output_name'] = '%s(%i)%s' % (name, i+1, ext)