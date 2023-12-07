from random import randint
import qshot


class AssetVariant(qshot.sdict):
	def __init__(self, *args, **kwargs):
		super(AssetVariant, self).__init__(*args, **kwargs)
		self.is_public = None
		self.is_master = None
		self.is_file = True
		self.is_dir = False
		self.exists = kwargs.get('exists')
		if self.id is None:
			self.id = randint(-9999999999, -1000000000)

	def __repr__(self):
		return '<%s %s>' % (self.__class__.__name__, self.name)


class AssetMissingVariant(AssetVariant):
	def __init__(self, *args, **kwargs):
		super(AssetVariant, self).__init__(*args, **kwargs)