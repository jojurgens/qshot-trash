SELECT /* hello: 2ee21 */
	tgdef.version AS "version",
	tgdef.number as number,

	tgdef.category as default_category,
	tgdef.category_label as default_category_label,
	tg.category,
	IF(LENGTH(tg.category)>0, tg.category, tgdef.category_label) AS "merged_category",

	tgdef.code as default_name,
	tgdef.label as default_label,
	tg.label as label,
	IF(LENGTH(tg.label)>0, tg.label, tgdef.label) AS "merged_label",

	tgdef.code as default_name,
	tg.code,
	tgdef.qshot_type AS default_qshot_type,
	tg.qshot_type,
	tgdef.asset_type AS default_asset_type,
	tg.asset_type,
	tgdef.step       AS default_step,
	tg.step,
	tg.ended,
	tg.id,
	tg.taskwork_count,
	tg.taskwork_total,
	prj.code AS project_code,
	prj.name AS project_name,
	tg.fm , tg.start_date , tg.end_date , tg.ended , tg.errors , tg.billable , tg.errors ,
	tg.project_id , tg.tb , tg.created_at , tg.updated_at , tg.created_by_str , tg.updated_by_str,
	tg.category_override, tg.label_override, tg.custom1, tg.custom2, tg.taskgroupdefault_id
FROM
	taskgroup AS tg
	LEFT JOIN taskgroupdefault AS tgdef ON  tg.taskgroupdefault_id = tgdef.id
	LEFT JOIN project AS prj  ON  tg.project_id = prj.id