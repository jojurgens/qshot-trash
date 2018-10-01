

def bulk_create_assets(project, xassets, assert_unique = True,
                        add_to_session = None, commit = True,
                        error_callback=None):
	# TODO: Not sure if add_to_session works correcvtly
	_log.notice('create ASSET')
	if add_to_session is False and commit is True:
		raise qshot.exc.ArgumentError("add_to_session is False and commit is True")
	if commit:
		add_to_session = True

	if not error_callback:
		def error_callback(error):
			raise Exception(error)

	asset_codes = [x.get('code') for x in xassets]
	if any([x is None for x in asset_codes]):
		error_callback('Name missing on some assets')

	if len(xassets) != len(set(asset_codes)):
		import collections
		dupes = set([x for x in asset_codes if asset_codes.count(x) > 1])
		error_callback('Duplicate asset names: %s' % dupes)

	project = _base.resolve('Project', project)
	querystr = ("SELECT code FROM Asset where project_id=%i AND retired=0 AND code IN ('%s')"
	            % (project.id, "','".join(asset_codes)))
	dupes = db.execute(querystr)

	if len(dupes)==1:
		error_callback("An asset named '%s' already exists" % dupes[0]['code'])
	elif len(dupes) > 1:
		error_callback("Assets named '%s' already exists" % '","'.join(asset_codes))

	db_assets = []
	for data in xassets:
		ass = m.Asset()
		db_assets.append(ass)
		if add_to_session:
			ass.project = project
		#db_assets.
		columns = m.Asset.columns()
		for k, v in data.items():
			if k in columns:
				ass[k] = v
			else:
				print "Warning: No column named '%s' exists on table Asset" % k
		print ass

	if commit or add_to_session:
		[ass.add_to_session() for ass in db_assets]
	if commit:
		m.Asset.commit()
		AssetCache.clear()

	return db_assets