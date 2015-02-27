from qshot.qt import Qg, Qc, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.gui.pages.sidebar as sidebar
import qshot.entities.shot.page.shot_sidebar as shot_sidebar
import qshot.gui.pages.sidebar_seqlist as sidebar_seqlist
import qshot.entities.project.page.project_sidebar as project_sidebar
import qshot.sql.helpers as sqh
import qshot.config_tasks as cnf_tasks

##STATUSES = [('Rendering',  qicons.shotgun.ip),
##            ('Error',      qicons.shotgun.error),
##            ('To Approval',qicons.shotgun.apr),
##            ('Approved',   qicons.shotgun.rev),
##            ('Test',       qicons.shotgun.firebug_16),
##            ('Obsolete',   qicons.shotgun.na),
##            ('Pur ged',     qicons.shotgun.purged),
##            ('Deleted',    qicons.shotgun.deleted),]


class SideBar(shot_sidebar.SideBar):
	def __init__(self, *args, **kwargs):
		super(SideBar, self).__init__(*args, **kwargs)
		self.layers = {}

	def add_items(self):
		ADD = self.accordion_widget.addItem
		boxes, accordions = self.boxes, self.accordions

		# Sequences
		boxes['seqlist'] = sidebar_seqlist.Box_SeqList(self, self.page_type,
		                                               self._projectname, height=250,
		                                               config_page=self.config_page,
		                                               objectName = self._WIDGETNAMEX+'/seqlist')
		accordions['seqlist'] = ADD('seqlist', 'Sequence', boxes['seqlist'], False)

		# ----------------------------------------------------------------------
		# Step
		steps3 = cnf_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)
		steps3 = [(st.name, st.icon) for st in steps3]

		self.boxes['step'] = sidebar.FilterBox(self, 'step',
		                                       self._WIDGETNAMEX+'/box/step',
		                                       steps3, 130) # used to be 90, with less steps on none-knutsen

		self.accordions['step'] = ADD('step', 'Pipeline Step', self.boxes['step'], False)

		# ----------------------------------------------------------------------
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
					continue
				if 'fx' in lay['layer']:
					if 'fx*' not in layers:
						layers.append('fx*')
					continue
				elif 'custom' in lay['layer']:
					if 'custom*' not in layers:
						layers.append('custom*')
					continue
				else:
					layers.append(lay['layer'])
			if 'main' in layers:
				layers.insert(0, layers.pop(layers.index('main')))

			self.boxes['layer'] = sidebar.FilterBox(self, 'layer',
			                                        self._WIDGETNAMEX+'/box/layer',
			                                        layers, 205)
			self.accordions['layer'] = ADD('layer', 'Render Layer', self.boxes['layer'], False)

		# ----------------------------------------------------------------------
		# status
		statuses = cnf_tasks.get_statuses('Version', self.config_page['projectname'])
		statuses = [(st.name, st.icon) for st in statuses]

		self.boxes['status'] = StatusBox(self, 'status',
		                                 self._WIDGETNAMEX+'/box/status',
		                                 statuses, 140) # used to be 90, with less steps on none-knutsen

		self.accordions['status'] = ADD('status', 'Status', self.boxes['status'], False)
		# ----------------------------------------------------------------------
		# tasks
		"""
parent=None, entity_type='', projectname='', what='',
	             config_page=None, objectName=''
"""
		boxes['tasks'] = sidebar.Box_TaskFilters(self,
		                                entity_type = self.page_type,
		                                projectname = self._projectname,
		                                config_page = self.config_page,
		                                objectName = self.objectName()+'/TaskFilters')
		accordions['tasks'] = ADD('tasks', 'Tasks', boxes['tasks'], False)
		self.accordions['tasks'].setTitle('Shot Tasks')

	def get_filters(self, called_from='?'):
		filters = super(SideBar, self).get_filters(called_from)
		if filters.pop('custom_search_filter', None):
			return filters

		steps = self.boxes['step'].listWidget.selectedItems()
		# needs to be lowercased; shown capitalized in gui
		filters['step'] = [x.text().lower() for x in steps]

		if 'layer' in self.boxes:
			filters['layer'] = [x.text() \
			            for x in self.boxes['layer'].listWidget.selectedItems()]

		if 'status' in self.boxes:
			statuses = [cnf_tasks.STATUSES.get(x.text()).code \
			            for x in self.boxes['status'].listWidget.selectedItems()]
			statuses
			#23796 OMT OMIT
			for i, st in enumerate(statuses):
				if st == 'Omit':
					statuses[i] = 'omt'
			if statuses:
				filters['status'] = statuses
			elif not statuses and hasattr(self.boxes['status'], 'hidePurgedCheckbox')\
			   and self.boxes['status'].hidePurgedCheckbox.isChecked():
				filters['status'] = 'NOT PURGED'

		return filters


class StatusBox(sidebar.FilterBox):
	def build(self):
		super(StatusBox, self).build()
		self.hidePurgedCheckbox = Qg.QCheckBox('Hide purge/omit')
		self.mainLayout.addWidget(self.hidePurgedCheckbox)
		self.hidePurgedCheckbox.clicked.connect(
		    lambda *x: self.signal_box_changed_2015.emit())

	def save_settings(self):
		settings = {'hide_purged': self.hidePurgedCheckbox.isChecked()}
		super(StatusBox, self).save_settings(settings)

	def apply_settings(self):
		super(StatusBox, self).apply_settings()
		settings = self.get_saved_settings()
		if 'hide_purged' in settings:
			qth.setValue(self.hidePurgedCheckbox, settings['hide_purged'], True)


if __name__ == '__main__':
	sidebar._demo(SideBar, {'projectname': 'solan2',
	                        'project': {'code':'solan2','id':409},
	                        'name':'solan2',
	                        'page_type':'Version'},
	              )
