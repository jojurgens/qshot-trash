def task_join_linked_status():
	"""
	SELECT `Task`.id, `Task`.created_by_str, `Task`.updated_by_str, `Task`.created_at, `Task`.updated_at, `Task`.retired, `Task`.projectname, `Task`._thumbnail, `Task`._thumbnail2, `Task`.code, `Task`.step, `Task`.status, `Task`.status_changed, `Task`.status_changed_by, `Task`.usernames, `Task`.start_date, `Task`.due_date, `Task`.bid_days, `Task`.days_adjust, `Task`.worked, `Task`.remaining, `Task`.priority, `Task`.link_type, `Task`.asset_type, `Task`.custom_task, `Task`.master_task, `Task`.`int1`, `Task`._note_count, `Task`._metadata, `Task`.updated_by_id, `Task`.created_by_id, `Task`.project_id, `Task`.sequence_id, `Task`.scene_id, `Task`.shot_id, `Task`.asset_id 
	FROM `Task`
		INNER JOIN `Shot` ON `Shot`.id = `Task`.shot_id 
	WHERE `Task`.retired = false
		AND (`Task`.status = ''
			OR `Task`.status IS NULL)
		AND `Task`.project_id = 1003
		AND `Shot`.status != 'omt'
		ORDER BY `Task`.code, `Task`.status
	"""
	task_query1 = (Task.query(Task)
		                  .filter(Task.project_id==PROJECT_ID,
		                        or_(Task.status=='', Task.status==None))
		                  .join(Task.shot)
		                  .filter(Shot.status!='omt')
		                  .order_by(Task.code, Task.status))
	# --------------------------------------------------------------------------
	
	task_query = (Task.query(Task)
		                  .filter(or_(Task.status=='', Task.status==None))
		                  .order_by(Task.code, Task.status))
	if ENTITY_IDS:
		col = getattr(Task, ENTITY_TYPE.lower()+'_id')
		task_query = task_query.filter(col.in_(ENTITY_IDS))
	else:
		task_query = task_query.filter(Task.project_id==PROJECT_ID)
	
	join_col = getattr(Task, ENTITY_TYPE.lower())
	task_query = task_query.join(join_col)
	
	rel_status_col = getattr(TABLES[ENTITY_TYPE], 'status', None)
	if rel_status_col is not None:
		task_query = task_query.filter(rel_status_col!='omt')
	
	print_query(task_query)
	tasks = tasks.all()