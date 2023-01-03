import qshot

class ProjectPaths_Deprecated(object):

	@property
	def config(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('config')

	@property
	def asset(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('asset')

	@property
	def documents(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('documents')

	@property
	def dailies(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('dailies')

	@property
	def animatic(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('animatic')

	@property
	def storyboard(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('storyboard')

	@property
	def element(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('element')

	@property
	def footage(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('footage')

	@property
	def online(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('online')

	@property
	def preproduction(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('preproduction')

	@property
	def promotion(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('promotion')

	@property
	def publish(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('publish')

	@property
	def xml_dir(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('xml_dir')

	@property
	def xml(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('xml')

	@property
	def transfer(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('transfer')

	@property
	def seqdir(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('seqdir')

	@property
	def shot_root(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('shot_root')

	@property
	def shotdir(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('shotdir')

	@property
	def animdir(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('animdir')

	@property
	def lightdir(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('lightdir')

	@property
	def compdir(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('compdir')

	@property
	def compfile(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('compfile')

	@property
	def platedir(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('platedir')

	@property
	def comp_template_project(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('comp_template_project')

	@property
	def comp_template_seq(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('comp_template_seq')

	@property
	def editproject_sequence(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('editproject_sequence')

	@property
	def editorial_sequence(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('editorial_sequence')

	@property
	def audiodir(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('audiodir')

	@property
	def audio_sequence(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('audio_sequence')

	@property
	def audio_shot(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('audio_shot')

	@property
	def output_layout(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('output_layout')

	@property
	def output_block(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('output_block')

	@property
	def output_anim(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('output_anim')

	@property
	def output_render(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('output_render')

	@property
	def output_comp(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('output_comp')

	@property
	def image_sequence_animatic(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('image_sequence_animatic')

	@property
	def image_sequence_layout(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('image_sequence_layout')

	@property
	def image_sequence_block(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('image_sequence_block')

	@property
	def image_sequence_anim(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('image_sequence_anim')

	@property
	def image_sequence_sim(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('image_sequence_sim')

	@property
	def image_sequence(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('image_sequence')

	@property
	def image_sequence_light(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('image_sequence_light')

	@property
	def image_sequence_render(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('image_sequence_render')

	@property
	def image_sequence_comp(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('image_sequence_comp')

	@property
	def playblast_temp(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('playblast_temp')

	@property
	def movie_sequence(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('movie_sequence')

	@property
	def movie_shotdir(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('movie_shotdir')

	@property
	def movie_shot(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get('movie_shot')


class Output_PropertiesMixin(object):

	@property
	def render(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_dir(step='render')
	@property
	def render_version(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_version(step='render')

	@property
	def cache_anim(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_dir(step='cache_anim')
	@property
	def cache_anim_version(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_version(step='cache_anim')

	@property
	def water(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_dir(step='water')
	@property
	def water_version(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_version(step='water')

	@property
	def sim(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_dir(step='sim')
	@property
	def sim_version(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_version(step='sim')

	@property
	def fx(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_dir(step='fx')
	@property
	def fx_version(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_version(step='fx')

	@property
	def comp(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_dir(step='comp')
	@property
	def comp_version(self):
		qshot.RAISE_HELL('ProjectPaths.property')
		return self.get_version(step='comp')