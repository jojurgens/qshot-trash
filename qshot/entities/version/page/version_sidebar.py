import qshot.icons2 as qicons
import qshot.gui.pages.sidebar as sidebar
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.entities.project.page.project_sidebar as project_sidebar
import qshot.sql.helpers as sqh
import qshot.config_tasks as cnf_tasks

STATUSES = [('Rendering',  qicons.shotgun.ip),
            ('Error',      qicons.shotgun.error),
            ('To Approval',qicons.shotgun.apr),
            ('Approved',   qicons.shotgun.rev),
            ('Test',       qicons.shotgun.firebug_16),
            ('Obsolete',   qicons.shotgun.na),
            ('Purged',     qicons.shotgun.purged),
            ('Deleted',    qicons.shotgun.deleted),]


class SideBar(shot_sidebar.SideBar):
	def __init__(self, *args, **kwargs):
		super(SideBar, self).__init__(*args, **kwargs)
		self.layers = {}

	def add_items(self):
		ADD = self.accordion_widget.addItem
		boxes, accordions = self.boxes, self.accordions

		# Sequences
		boxes['seqlist'] = shot_sidebar.Box_SeqList(self, self.page_type,
		                                            self._projectname, height=250,
		                                            config_page=self.config_page)
		accordions['seqlist'] = ADD('seqlist', 'Sequence', boxes['seqlist'], False)

		# Step
		steps3 = cnf_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)
		steps3 = [(st.name, st.icon) for st in steps3]

		self.boxes['step'] = sidebar.FilterBox(self, 'step',
		                                       self._WIDGETNAMEX+'/box/step',
		                                       steps3, 130) # used to be 90, with less steps on none-knutsen

		self.accordions['step'] = ADD('step', 'Pipeline Step', self.boxes['step'], False)


		# Layers
		if any([x[0]=='Render' for x in steps3]):
			query = ("SELECT layer FROM Version WHERE project_id='%i' "
				     "AND layer IS NOT NULL AND layer!='' AND retired=0 "
				     "GROUP BY layer ORDER BY layer") % self.config_page['project']['id']
			all_layers = sqh.execute(query)

			layers = []
			for lay in all_layers:
				if 'fix' in lay['layer']:
					if 'fix*' not in layers:
						layers.append('fix*')
				elif 'custom' in lay['layer']:
					if 'custom*' not in layers:
						layers.append('custom*')
				else:
					layers.append(lay['layer'])
			if 'main' in layers:
				layers.insert(0, layers.pop(layers.index('main')))

			self.boxes['layer'] = sidebar.FilterBox(self, 'layer',
			                                        self._WIDGETNAMEX+'/box/layer',
			                                        layers, 205)
			self.accordions['layer'] = ADD('layer', 'Render Layer', self.boxes['layer'], False)

		#self.boxes['step'].listWidget.signal_selection_changed.connect(
			#self._emit_filters_changed)
		#self.accordions['step'].clear_selection.connect(
			#self.boxes['step'].listWidget.clearSelection)

##		# ----------------------------------------------------------------------
##		# layer
##		projectname = self.config_page['projectname']
##		if projectname not in self.layers:
##			layers = sqh.execute(("SELECT layer from `Version` "
##			                      "WHERE projectname='%s' and retired!=1 "
##			                      "GROUP BY layer ORDER BY layer")%projectname)
##			self.layers[projectname] = [(l, None) for l in layers.values() if l]
##
##		self.boxes['layer'] = sidebar.FilterBox(self, 'layer', self.layers[projectname], 90)
##		acc = self.accordion_widget.addItem('Layer', self.boxes['layer'], False)
##
##		# ----------------------------------------------------------------------

		# status
##		self.boxes['status'] = sidebar.FilterBox(self, 'status',
##		                                         self._WIDGETNAMEX+'/box/status',
##		                                         STATUSES, 155)
##		acc = ADD('status', 'Status', self.boxes['status'], False)
##		self.accordions['status'] = acc
##		#self.accordions['status'].hide()

		# Render
##		self.boxes['render_status'] = shot_sidebar.Box_VersionFilters(self, self.page_type, self._projectname)
##		self.accordions['render_status'] = \
##			self.accordion_widget.addItem('Render', self.boxes['render_status'], True)
##		self.accordions['render_status'].hide()

		boxes['tasks'] = shot_sidebar.sidebar.Box_TaskFilters(self, self.page_type, self._projectname)
		accordions['tasks'] = ADD('tasks', 'Tasks', boxes['tasks'], False)


##		for name in ('step','layer'):
##			if name in self.boxes:
##				self.boxes[name].signal_box_changed_2015.connect(
##					self._emit_filters_changed)
##				self.accordions[name].clear_selection.connect(
##					self.boxes[name].listWidget.clearSelection)


##		for name in ('seqlist', 'tasks'):
##			accordions[name].clear_selection.connect(
##		            lambda: boxes[name].content.clear_selection())
##		self.boxes['seqlist'].content.entitylist_selection_changed.connect(self._emit_filters_changed)
##		self.boxes['tasks'].content.taskfilters_changed.connect(self._emit_filters_changed)

		#super(SideBar, self).add_items(seqlist_height=200)

		#self.box_seqlist_accordionItem.setTitle('kuk')
		#self.boxes['seqlist'].setMaximumHeight(200)
		#self.boxes['seqlist'].content.setMaximumHeight(100)
		self.accordions['tasks'].setTitle('Shot Tasks')
##		self.accordions['step'].clear_selection.connect(
##	        lambda: self.box_seqlist.content.clear_selection())
##
##		self.box_taskfilters_accordionItem.clear_selection.connect(
##	        lambda: self.box_taskfilters.content.clear_selection())
##
##		self.box_seqlist.content.entitylist_selection_changed.connect(
##		    lambda x: self.sidebar_filters_changed.emit())
##
##		self.box_taskfilters.content.taskfilters_changed.connect(
##		    lambda: self._emit_signal(self.sidebar_filters_changed))


	def get_filters(self, called_from='?'):
		filters = super(SideBar, self).get_filters(called_from)
		if filters.pop('custom_search_filter', None):
			return filters

		selected = self.boxes['step'].listWidget.selectedItems()
		# needs to be lowercased; shown capitalized in gui
		filters['step'] = [x.text().lower() for x in selected]

		if 'layer' in self.boxes:
			selected = self.boxes['layer'].listWidget.selectedItems()
			filters['layer'] = [x.text() for x in selected]

		return filters

##class LayerBox(sidebar.FilterBox):
##	pass
if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Version'},
	              )
