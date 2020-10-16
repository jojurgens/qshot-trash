import qshot
from qshot import Path
from qshot.sql.model import Asset

import qshot.loggers2
LOG = qshot.loggers2.getLogger(qshot.loggers2.getLogName(__file__))

class DragDropToAsset(qshot.Command):
	""" Handle dropping asset folders, Maya files etc on asset"""

	def __init__(self, parent, asset_id, dropped, lazy=False):
		LOG.info('DragDropToAsset %s - %s' % (asset_id, dropped))
		self.parent = parent
		self.set_path_root = False
		self.set_path_ref = False
		self.asset = None
		self.asset_id = asset_id
		self.dropped = dropped

		self.popArgs = {'message': "Added '%s' to asset '%s'",
		                'timeout': 10000,
		                'closable': True,
		                'undoable': True,
		                'undo_callback': self.undo}
		if not lazy:
			self.main()

	def main(self):
		dropped = self.dropped
		if not Path(dropped[0]).isdir()\
		   and not any([dropped[0].endswith(x)
		                for x in ('.ma','.mb','.blend','.obj','.ztl')]):
			LOG.nag('Dropped file is not a 3d file - abort')
			return False

		LOG.nag('Handle dropped file')
		asset = self.get_asset(self.asset_id)
		if Path(dropped[0]).isdir():
			self.set_path_root = True
			asset.path_root = Path(dropped[0])
			self.popArgs['message'] = self.popArgs['message'] \
			    % (asset.path_root.name, asset.code)
		else:
			self.set_path_ref = True
			asset.path_ref = Path(dropped[0]).name

			if not asset.path_root:
				self.set_path_root = True
				asset.path_root = Path(dropped[0]).parent

			self.popArgs['message'] = self.popArgs['message'] \
			    % (asset.path_ref, asset.code)

		self.asset.commit()
		self.showPopupThing(self.popArgs)
		self.reloadGrid('_on_received_drop', select_rows=[self.asset_id])
		return True

	def undo(self):
		if self.set_path_root:
			self.asset.path_root = ''
		if self.set_path_ref:
			self.asset.path_ref = ''
		self.asset.commit()
		self.reloadGrid('_on_received_drop_undo')

	def get_asset(self, id):
		self.asset = Asset.find_one(Asset.id==id)
		return self.asset

	def reloadGrid(self, message, **kwargs): # move to new Command
		self.parent.reloadGrid(message, **kwargs)

	def showPopupThing(self, args): # move to new Command
		self.parent.widget.signal_command.emit('showPopupThing', args)

class SlateDrop(object):
