from qshot import Path
import qshot.sql.model as m

if 1:
	def _onFileListClicked(self, view, itemData):
		self._log.debug('')
		publishPage, panel = None, None

		if self.panelVisible('explorer'):
			panel = self.getPanel('explorer')
			if not itemData:
				panel.hide_widgets()
			else:
				panel.chdir(Path(self.context.filepath).parent)
				panel.show_widgets()

		if self.panelVisible('publishEvents'):
			panel = self.getTab('publishEvents')
			publishPage = panel.content
			panel.clear()

			if not itemData:
				panel.clear()

		if not itemData:
			self.APP.clear_context()
			return

		sourceData = itemData[0]['sourcedata']
		self.APP.set_context(**sourceData['context_data'])

		if sourceData['id'] is None \
		   or isinstance(sourceData['id'], basestring):
			# imaginary file that doesnt actually exist yet, and so won't have any PublishEvents
			return
		# quickfix with SqlAlchemy
		# projfile_id = projectfile.sourcedata['id']
		projectfile_db = m.ProjectFile.find_one(m.ProjectFile.id==sourceData['id'])

		# Get ALL the PublishEvents on given file. This is completely stupid,
		# since normally we only want the LATEST event, but fuckit
		publishevents = projectfile_db.publish_events

		# infinite recurse on extract() - fuck it
		publishevents = [x.__dict__.copy() for x in publishevents]
		for x in publishevents:
			x['entity_type'] = 'PublishEvent'

		#-----------------------------------------------------------------------
		""" HACKY CODE ALERT"""
		# `code` column is replaced with a number counting from newest record and down
		# worst hack of the week, to get sorting to work
		shatapp = dict((x['created_at'], x) for x in publishevents)
		dates = sorted(shatapp.keys())
		#dates.reverse()
		files2 = []
		for i, d in enumerate(dates):
			x = shatapp[d]
			x['_CODE'] = x['code']
			x['code'] = i
			files2.append(x)
		files2.reverse()
		#publishevents =
		#-----------------------------------------------------------------------

		if publishPage:
			publishPage.GRID._afterLoad(files2, emit_selection_changed=True,
			                            caller='FileStructure Page.load')