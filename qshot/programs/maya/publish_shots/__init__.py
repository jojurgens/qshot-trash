from .publish_shots import mayaPublish, QSHOT3

if not QSHOT3:
	from .publish_shots_old import mayaPublish, publishCommand # preserver Qscripts backwards compatibility
	from .publish_shots_old import mayaPublish as mayaPublishOld