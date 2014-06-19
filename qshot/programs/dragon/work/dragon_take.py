from qshot import Path
import qshot.programs.dragon.untangle_xml as untangle_xml
import qshot.programs.dragon.paths as take_paths

class DragonTake(object):
	def __init__(self, xml_path):

		from xml.dom import minidom
		xmldoc = minidom.parse(xml_path)

		self.data = untangle_xml.extract(xml_path)
		self.take_xml = Path(xml_path)

		dirs = self.take_xml.parent.dirs()

		#self.name = '{0}_{1}_{2}'.format(*self.take_xml.parent.name.replace('Take_','').split('_'))
		self.name   = self.take_xml.parent.name.replace('Take_','')
		self.take   = self.take_xml.parent
		self.scene  = self.take.parent
		self.X1     = Dir(self.take, self.name+'_X1')
		self.feed   = Dir(self.take, self.name+'_feed')
		self.hq     = Dir(self.take, self.name+'_feed/hq')
		self.backup = Dir(self.take, self.name+'_backup')
		self.thumbnails = Dir(self.take_xml.parent, '.thumbnails')

	def conformed(self):
		self

##		xmldoc.getElementsByTagName('scen:cameraSettings')
##		d = xmldoc.getElementsByTagName('scen:xnote')[0]
##		d.attributes['name']
##		d.childNodes
##		[<DOM Text node "u'\n    '">,
##		 <DOM Element: scen:note at 0x287c760>,
##		 <DOM Text node "u'\n    '">,
##		 <DOM Element: scen:note at 0x287c9b8>,
##		 <DOM Text node "u'\n  '">]

		self

class Dir(Path):
	pass

if __name__=='__main__':
	t = DragonTake(r"C:\Users\joju\q001-0_s001-0.dgn\q001-0_s001-0_Take_0000000001\take.xml")

	t = DragonTake(r"S:\q349.8\xsheets\xsheet_q349.8.dgn\xsheet_q349.8_Take_s001-0\take.xml")
	print t.name
	print t.scene