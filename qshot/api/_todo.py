##"""
##LinkedAssetsTab
##get assets by shot or seq
##
##	def load(self, data):
##		from qshot.sql.model import Asset,Shot,Sequence
##		if self.linked_entity_type=='Sequence':
##			if data[0]['entity_type'] == 'Shot':
##				ids = [x['sequence_id'] for x in data]
##				ids = list(set(ids))
##			else:
##				ids = [x['id'] for x in data]
##
##			assets = Asset.query(joinedload=['tasks'])\
##				.filter(Asset.sequences.any(Sequence.id.in_(ids))).all()
##		else:
##			ids = [d['id'] for d in data]
##			assets = Asset.query(joinedload=['tasks'])\
##				.filter(Asset.shots.any(Shot.id.in_(ids))).all()
##
##		# no, you twat
##		##self.content.loadManager.megaLoad(
##		##    [[self.linked_entity_type.lower()+'_id','is',ids]])
##"""