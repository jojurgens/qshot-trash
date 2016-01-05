import os
import qshot.icons2 as qicons2
import qshot.gui.menus


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):


##	def doMAyarefDoodDah(self, *x):
##		from qshot.programs.maya import MayaConnection
##		maya = MayaConnection()
##
##		data = [s.sourcedata for s in self.selected]
##		if len(data)>20:
##			# todo: menu error signal
##			raise Exception('Too many items selected')
##		refs = [d['path_ref'] for d in data if d['path_ref']]
####		for d in data:
####			if d['path_ref']:
####				prinxt d['path_ref']
##		maya.send('reference', path=refs)

	def doOpenaba(self, *x):
		data = [s.sourcedata for s in self.selected]
		if len(data)>20:
			# todo: menu error signal
			raise Exception('Too many items selected')
		for d in data:
			if d['path_root']:
				os.startfile(d['path_root'])


	def add_items(self):
		data = self.first.sourcedata
		data = [s.sourcedata for s in self.selected]

		#if data.get('entity_type')=='Asset' and data['path_root']:
		self.makeAction('Open Root Folder',
		                self.doOpenaba,
	                    qicons2.filetype_folder_open,
		                enabled = any([d['path_root'] not in ('',None) for d in data]))

##		self.makeAction('Create Maya Reference',
##		                self.doMAyarefDoodDah,
##	                    qicons2.filetypes.mb.getQIcon(),
##	                    enabled = any([d['path_ref'] not in ('',None) for d in data]))


		self.addSeparator()


