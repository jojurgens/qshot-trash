import qshot.thumbnail.modify_thumbnail as _modify_thumbnail
import qshot.thumbnail.create_filmstrip as _create_filmstrip
import qshot.thumbnail.create_thumbnail as _create_thumbnail

# The following methods simply route calls on to other functions inside the
# thumbnail package. All calls go through here in order to debug the
# thumbnail code properly, since the whole thing had turned into the a
# complete mess awful mess

def refresh_thumbnails(*args, **kwargs):
	return _modify_thumbnail.refresh_thumbnails2(*args, **kwargs)

def clear_thumbnails(*args, **kwargs):
	return _modify_thumbnail.clear_thumbnails(*args, **kwargs)

def clear_filmstrips(*args, **kwargs):
	return _modify_thumbnail.clear_filmstrips(*args, **kwargs)

def create_filmstrip(*args, **kwargs):
	_create_filmstrip.create(*args, **kwargs)

def create_gallery_thumbnail(**kwargs):
	return _create_thumbnail.create(*args, **kwargs)

def create_asset_thumbnail(**kwargs):
	return _create_thumbnail.create(**kwargs)

def create_from_drop(**kwargs):
	return _create_thumbnail.create(**kwargs)

def filmstrip_montage(*args, **kwargs):
	return _create_filmstrip.filmstrip_montage(*args, **kwargs)

#def _attach_thumbnail_to




##def create_thumbnail(*args, **kwargs):
##	what = kwargs.pop('what')
##	if what == 'note_dropped_attachment':
##		import qshot.thumbnail.entity_types as th25_entity_types
##		return th25_entity_types.save_note_thumbnail_th25(*args, **kwargs)
##
##	elif what == 'note_annotated_attachment':
##		import qshot.thumbnail.entity_types as th25_entity_types
##		return th25_entity_types.save_note_thumbnail_th25(*args, **kwargs)
##
##	elif what in ('gallery_create', 'CreateAsset',
##	              'EntityPage__on_received_drop'):
##		return _create_thumbnail.create(*args, **kwargs)
##	else:
##		raise Exception('fuck faen')