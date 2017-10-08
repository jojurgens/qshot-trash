class ProjectPaths_Properties_mixin(object):

	@property
	def config(self):
		return self.get('config')

	@property
	def asset(self):
		return self.get('asset')

	@property
	def documents(self):
		return self.get('documents')

	@property
	def dailies(self):
		return self.get('dailies')

	@property
	def animatic(self):
		return self.get('animatic')

	@property
	def storyboard(self):
		return self.get('storyboard')

	@property
	def element(self):
		return self.get('element')

	@property
	def footage(self):
		return self.get('footage')

	@property
	def online(self):
		return self.get('online')

	@property
	def preproduction(self):
		return self.get('preproduction')

	@property
	def promotion(self):
		return self.get('promotion')

	@property
	def publish(self):
		return self.get('publish')

	@property
	def xml_dir(self):
		return self.get('xml_dir')

	@property
	def xml(self):
		return self.get('xml')

	@property
	def transfer(self):
		return self.get('transfer')

	@property
	def seqdir(self):
		return self.get('seqdir')

	@property
	def shot_root(self):
		return self.get('shot_root')

	@property
	def shotdir(self):
		return self.get('shotdir')

	@property
	def animdir(self):
		return self.get('animdir')

	@property
	def lightdir(self):
		return self.get('lightdir')

	@property
	def compdir(self):
		return self.get('compdir')

	@property
	def compfile(self):
		return self.get('compfile')

	@property
	def platedir(self):
		return self.get('platedir')

	@property
	def comp_template_project(self):
		return self.get('comp_template_project')

	@property
	def comp_template_seq(self):
		return self.get('comp_template_seq')

	@property
	def editproject_sequence(self):
		return self.get('editproject_sequence')

	@property
	def editorial_sequence(self):
		return self.get('editorial_sequence')

	@property
	def audiodir(self):
		return self.get('audiodir')

	@property
	def audio_sequence(self):
		return self.get('audio_sequence')

	@property
	def audio_shot(self):
		return self.get('audio_shot')

	@property
	def output_layout(self):
		return self.get('output_layout')

	@property
	def output_block(self):
		return self.get('output_block')

	@property
	def output_anim(self):
		return self.get('output_anim')

	@property
	def output_render(self):
		return self.get('output_render')

	@property
	def output_comp(self):
		return self.get('output_comp')

	@property
	def image_sequence_animatic(self):
		return self.get('image_sequence_animatic')

	@property
	def image_sequence_layout(self):
		return self.get('image_sequence_layout')

	@property
	def image_sequence_block(self):
		return self.get('image_sequence_block')

	@property
	def image_sequence_anim(self):
		return self.get('image_sequence_anim')

	@property
	def image_sequence_sim(self):
		return self.get('image_sequence_sim')

	@property
	def image_sequence(self):
		return self.get('image_sequence')

	@property
	def image_sequence_light(self):
		return self.get('image_sequence_light')

	@property
	def image_sequence_render(self):
		return self.get('image_sequence_render')

	@property
	def image_sequence_comp(self):
		return self.get('image_sequence_comp')

	@property
	def playblast_temp(self):
		return self.get('playblast_temp')

	@property
	def movie_sequence(self):
		return self.get('movie_sequence')

	@property
	def movie_shotdir(self):
		return self.get('movie_shotdir')

	@property
	def movie_shot(self):
		return self.get('movie_shot')


class Output_PropertiesMixin(object):

	@property
	def render(self):
		return self.get_dir(step='render')
	@property
	def render_version(self):
		return self.get_version(step='render')

	@property
	def cache_anim(self):
		return self.get_dir(step='cache_anim')
	@property
	def cache_anim_version(self):
		return self.get_version(step='cache_anim')

	@property
	def water(self):
		return self.get_dir(step='water')
	@property
	def water_version(self):
		return self.get_version(step='water')

	@property
	def sim(self):
		return self.get_dir(step='sim')
	@property
	def sim_version(self):
		return self.get_version(step='sim')

	@property
	def fx(self):
		return self.get_dir(step='fx')
	@property
	def fx_version(self):
		return self.get_version(step='fx')

	@property
	def comp(self):
		return self.get_dir(step='comp')
	@property
	def comp_version(self):
		return self.get_version(step='comp')