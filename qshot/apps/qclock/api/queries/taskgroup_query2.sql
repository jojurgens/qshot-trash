SELECT /* hello: 2ee21 */
	tgdef.version AS "version", /* tgdef.version and tgdef.version as version are stupid diuplicateds
	tgdef.number AS number,
	tgdef.category_number AS category_number,
	IF(LENGTH(tg.category)>0, tg.category, tgdef.category_label) AS "category",
	/*
	tgdef.code AS default_name,
	tgdef.label AS default_label,
	tg.label AS label,
	*/
	IF(LENGTH(tg.label)>0, tg.label, tgdef.label) AS "label",

	/* TGCOLCLEAN tgdef.code       AS default_name, */
	tg.code,
	/*
	 TGCOLCLEAN tgdef.step       AS default_step,
	*/
	tg.qshot_type,
	tg.asset_type,
	tg.step,
	tg.ended,
	tg.id,
	tg.taskwork_count,
	tg.taskwork_total,
	prj.code        AS project_code,
	prj.name        AS project_name,
	prj.department  AS project_department,
	prj.tb          AS project_tb,
	tg.fm,
	tg.start_date, tg.end_date, tg.ended, tg.errors, tg.billable, tg.errors,
	tg.project_id, tg.tb, tg.created_at, tg.updated_at, tg.created_by_str,
	tg.updated_by_str,

	tgdef.id                  AS "tgdef.id"             ,
	tgdef.code                AS "tgdef.code"           ,
	tgdef.code                AS "tgdef_code"           , /* stupid compatibility */
	tgdef.label               AS "tgdef.label"          ,
	tgdef.category            AS "tgdef.category"       ,
	tgdef.category_number     AS "tgdef.category_number",
	tgdef.category_label      AS "tgdef.category_label" ,
	tgdef.number              AS "tgdef.number"         ,
	tgdef.version             AS "tgdef.version"        ,
	tgdef.fm                  AS "tgdef.fm"             ,
	tgdef.qvisten_custom      AS "tgdef.qvisten_custom" ,
	tgdef.description         AS "tgdef.description"    ,
	tgdef.qshot_type          AS "tgdef.qshot_type"     ,
	tgdef.asset_type          AS "tgdef.asset_type"     ,
	tgdef.step                AS "tgdef.step"           ,
	tgdef.important           AS "tgdef.important"      ,
	tgdef.taskgroup_count     AS "tgdef.taskgroup_count"

FROM
	taskgroup AS tg
	LEFT JOIN taskgroupdefault AS tgdef ON  tg.taskgroupdefault_id = tgdef.id
	LEFT JOIN project AS prj  ON  tg.project_id = prj.id