

class ColorConfList(list):
	pass
class ColorConfText(str):
	pass

class ColorConfInt(int):
	def __new__(cls, value, hello=''):
		return int.__new__(cls, value)
	def __init__(self, value, hello=''):
		self.hello = hello