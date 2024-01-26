SELECT /* hello: 23djk028e */
	tgdef.version  AS "version",
	IF(LENGTH(tg.category)>0, tg.category, tgdef.category_label) AS "category",
	tgdef.code     AS tdef_code,
	tgdef.category AS tgdef_category,
	tgdef.number   AS number,
	tg.code        AS tg_code,
	IF(LENGTH(tg.label)>0, tg.label, tgdef.label) AS "label",
	tgdef.number,
	tg.qshot_type AS taskgroup_type,
	tg.asset_type,
	tg.qshot_type,
	tg.step,
	tg.ended,
	tg.id,
	prj.code AS project_code,
	prj.tb AS project_tb,
	tgdef._thumbnail AS _thumbnail

FROM
	taskgroup AS tg
	LEFT JOIN taskgroupdefault AS tgdef ON  tg.taskgroupdefault_id = tgdef.id
	LEFT JOIN project AS prj  ON  tg.project_id = prj.id
WHERE prj.id=:project_id
ORDER BY tgdef.category, tgdef.label