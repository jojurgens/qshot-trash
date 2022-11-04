from __future__ import print_function
import os, sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------


import qshot.core
import qshot
from qshot import Path
from qshot.projectpaths.projectpaths import ProjectPaths
from qshot import loggers2
LOG = loggers2.getLogger(__name__)

class QcutApp(qshot.core.Application):
	__id__ = ('qScripts','QCut_%s%sb' \
	           % (qshot.__version__, ('', '_maya')['maya' in sys.executable]))
	id_2018 = ['QcutApp', qshot.__id2__]

	def __init__(self, controller=None):
		super(QcutApp, self).__init__()


	def _after_build(self, controller):
		if controller:
			self.controller = controller
			self.window = controller.window
			self.PROJECT = None
		else:
			self.controller, self.window, self.PROJECT = None,None,None


	def get_xmls(self, first_empty=True, name_only=False):
		LOG.info('')
##		sequences = []
##		pth = self.paths()
##		if not pth.xml_dir.exists():
##			return []
##		for xml in pth.xml_dir.listdir('*.xml'):
##			#if name_only:
##			sequences.append(xml)
##			#else:
##			#	#sequences.append(xml.stem)
##		sequences.insert(0, '')
##		return sequences
		import_dir = Path(os.path.expandvars(os.getenv('EDITORIAL_IMPORTDIR')))
		if not import_dir.exists():
			raise OSError(('Could not find xml import folder %s. Make sure that '
			               'the EDITORIAL_IMPORTDIR environment variable is set correctly')
			              % import_dir)
		dirs = Path(import_dir).dirs()
##		if self.PROJECT['code']=='sabeltann':
##			dirs = Path(r'N:\sabeltann\editorial\qshot_import\animatic3.5').dirs()
##		elif self.PROJECT['code']=='knutsen2':
##			dirs = Path(r'N:\knutsen2\editorial\qshot_import\animatic01').dirs()
##		elif self.PROJECT['code']=='reven':
##			dirs = Path(r'N:\reven\editorial\qshot_import\animatic02').dirs()
##		else:
##			dirs = Path(os.getenv('PROJECTDIR')+r'\editorial\qshot_import').dirs()
		LOG.info('Look for edls in %s' % ', '.join(dirs))
		sequences = []
		for dr in dirs:
			xml = dr.files('*.xml')
			if xml:
				sequences.extend(xml)
		LOG.info('Found %i sequences' %len(sequences))
		return sequences

	def register_widget(self, *args, **kwargs):
		print('Deprecated method called: App.register_widget()')

	def paths(self):#, seqname, shotname, cut_in):
		ppaths = ProjectPaths(self.PROJECT['code'],
		                      projectdir = self.PROJECT['path_root'],
		                      project_type = self.PROJECT['project_type'])
		return ppaths

##		get_edit_paths = projectpaths.Paths().get_edit_paths
##		paths = get_edit_paths(#placeholder_strings = True,
##		                       projectname = project['code'],
##		                       project_type = 'feature',
##		                       projectdir = os.getenv('PRO23232JECTDIR')
##		                       seq_based = True,
##		                       cut_in = '#',
##		                       seqname = 'SEQ_NAME',
##		                       shotname = 'SHOT_NAME',
##		                       step = 'animatic',
##		                       imseq_separator = '_')
##
##		paths = paths.replace([('SEQ_NAME',seqname),
##			                   ('SHOT_NAME', seqname),
##			                   ('#', str(cut_in).zfill(self.padding))],
##			                   return_dict = True)
##
##		return paths


if __name__=='__main__':
	app = QcutApp(None)
	app.PROJECT = {'code': u'kutoppen',
	               'config': {'': 337637643764L,
	                          'HIERO_PATH': u'C:\\qvisten_pipeline\\qshot-dev\\qshot\\programs\\hiero',
	                          'NUKE_PATH': u'S:/pipeline/qscripts/qscripts_current/qscripts/apps/nuke',
	                          'animals': [u'aardvark,alligator,anteater,antelope,ape,armadillo,ass,baboon,badger,bat,bear,bear,beaver,bighorn,bison,boar,buffalo,bull,bunny,burro,camel,canary,cat,chameleon,chamois,cheetah,chimpanzee,chinchilla,chipmunk,cow,coyote,crocodile,crow,deer,dingo,doe,dog,donkey,dromedary,duckbill,elephant,elk,fawn,ferret,finch,fish,fox,frog,gazelle,giraffe,gnu,goat,gopher,gorilla,grizzly_bear,groundhog,guanaco,guinea_pig,hamster,hare,hedgehog,hippopotamus,hog,horse,hyena,ibex,iguana,impala,jackal,jaguar,jerboa,kangaroo,kid,kitten,koala,koodoo,lamb,lemur,leopard,lion,lizard,llama,lovebird,lynx,mandrill,mare,mink,mole,mongoose,monkey,moose,mountain_goat,mouse,mule,musk_deer,musk_ox,muskrat,mustang,mynah_bird,newt,ocelot,opossum,orangutan,otter,ox,panda,panther,parakeet,parrot,peccary,pig,platypus,polar,pony,porcupine,porpoise,prairie_dog,puma,puppy,rabbit,raccoon,ram,rat,reindeer,reptile,rhinoceros,salamander,seal,sheep,silver_fox,skunk,sloth,snake,springbok,squirrel,stallion,steer,tapir,tiger,toad,turtle,walrus,warthog,waterbuck,weasel,whale,wildcat,wolf,wolverine,wombat,woodchuck'],
	                          'archive': u'R:/',
	                          'archive_unc': u'\\\\qarchive01\\archive',
	                          'asset_subtypes': u'bolle',
	                          'commercial': u'P:/',
	                          'commercial_unc': u'\\\\qfile02',
	                          'default_page': u'Shot',
	                          'edit_submenus': u'0',
	                          'feature': u'N:/',
	                          'feature_unc': u'\\\\qfile02',
	                          'ffmpeg': [u'C:/qvisten_pipeline/programfiles/video/ffmpeg/ffmpeg_2012-02-23_git-b6ff81d-64bit'],
	                          'ffmpeg_server': [u'S:/pipeline/programfiles/video/ffmpeg/ffmpeg_2012-02-23_git-b6ff81d-64bit'],
	                          'flick': False,
	                          'frodePref': u'1',
	                          'imagemagick': [u'C:/qvisten_pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1'],
	                          'imagemagick_server': [u'S:/pipeline/programfiles/graphics/ImageMagick-6.7.6-OpenEXR-1.6.1'],
	                          'list': [u'\xe6\xf8\xe5,1,2,3,2.5,True,False,None,lalala'],
	                          'local_pipeline_folder': u'C:/qvisten_pipeline',
	                          'mediainfo': [u'S:\\pipeline\\programfiles\\video\\MediaInfo_0.7.48'],
	                          'pipeline': u'S:/',
	                          'pipeline_unc': u'\\\\qfile02\\pipeline',
	                          'project_statuses': [u'Pitch,Active,On Hold,Done,Cleanup,Ready to Archive,Archive,Test'],
	                          'project_techniques': [u'3d,2d Digital,2d hand Drawn,Editorial,Misc,Stop Motion'],
	                          'project_types': [u'Commercial,Design,Feature Film,Illustration,Misc,Music Video,Short Film,Promotion,Reversioning,Stills,Tv Series,Web/App'],
	                          'python': u'C:/python26/python.exe',
	                          'python_version': u'2.6',
	                          'pythondir': u'C:/python26/',
	                          'qube_reservations_arnold': u'host.processors=1+,global.arnold=1',
	                          'qube_reservations_ass': u'host.processors=1+',
	                          'qube_reservations_nuke': u'host.processors=1+,global.nuke=1',
	                          'qube_reservations_rvio': u'host.processors=1+,global.rvio=1',
	                          'rendertemp': u'\\\\qtemp\\rendertemP',
	                          'rv': [u'c:/qvisten_pipeline/programfiles/rv'],
	                          'rv3_server': [u'S:/pipeline/programfiles/rv/rv-win64-x86-3.12.20'],
	                          'rv_play_audio': True,
	                          'rv_play_format': u'proxy',
	                          'rv_play_fullscreen': True,
	                          'rv_play_quicktime_in_rv': True,
	                          'rv_play_take_version': u'1k',
	                          'selectionMenu': [u'Project,Asset,Sequence,Shot,Version,Take,Assetfile,Take,Movie']},
	               'entity_type': 'Project',
	               'fps': 25L,
	               'id': 1160L,
	               'name': u'Olsenbanden 2016',
	               'path_root': u'P:/kutoppen',
	               'project_type': u'Commercial',
	               'status': u'Active',
	               'technique': u'3d'}
	xmls = app.get_xmls()
