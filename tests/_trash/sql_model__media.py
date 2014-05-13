


def test_media():
	if config.UNITTEST_SQLITE:
		m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	name = 'unittest_%s' % randint(10000, 99999)
	name = 'basj2'
	project = m.Project(name)
	for i in range(100):
		shot = m.Shot(name, project=project)
		for i in range(10):
			medias = [
				m.Media(name+'_render.jpg', type='proxy', project=project),
				m.Media(name+'_render.exr', type='fullres', project=project),
				m.Media(name+'_render.mov', type='movie', project=project),
				m.Media(name+'_render.mp4', type='movie_web', project=project)]

			version = m.Version(name+'_render',
				            project = project,
				            shots = [shot],
				            medias = medias)

		project.session.add(shot)
	project.session.commit()
