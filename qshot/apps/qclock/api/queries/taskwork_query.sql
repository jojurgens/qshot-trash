SELECT
    IF ( LENGTH(TaskGroup.category) > 0,
	     TaskGroup.category,
		 TaskGroupDefault.category_label ) AS "taskgroup.category",

	IF ( LENGTH(TaskGroup.label) > 0,
	     TaskGroup.label,
		 TaskGroupDefault.label ) AS "taskgroup.label",

	TaskGroupDefault.number AS "taskgroup.number",
	TaskGroup.id            AS "taskgroup.id",
	TaskGroup.code          AS "taskgroup.code",
	TaskGroup.code2         AS "taskgroup.code2",
	TaskGroup.ended         AS "taskgroup.ended",
	TaskGroup.project_id    AS "taskgroup.project_id",
	TaskGroup.projectname   AS "taskgroup.project",
	TaskGroup.taskgroupdefault_id   AS "taskgroup.taskgroupdefault_id",
	SUBSTRING_INDEX(TaskGroupDefault.category, ' ', 1) AS "taskgroup.category_number",

	TaskWork.created_by_str,
	TaskWork.created_at,
	TaskWork.taskgroup_id,
	TaskWork.taskgroup_name AS tw_cached_tg_name,
	TaskWork.id,
	TaskWork.code,
	TaskWork.name,
	TaskWork.date,
	TaskWork.username,
	TaskWork.step,
	TaskWork.hours,
	TaskWork.comment,
	TaskWork._metadata,
	TaskWork.sync_status,
	TaskWork.sync_errors,
	TaskWork.projectname AS "tw_project",
	TaskWork.updated_at,
	TaskWork.updated_by_str,
	TaskWork.debug,
	TaskWork.status,

	Project.id         AS "project.id",
	Project.code       AS "project.code",
	Project.name       AS "project.name",
	Project.tb         AS "project.tb",
	Project.project_type AS "project.type",
	Project.brand      AS "project.brand",
	Project.department AS "project.department",
	Project.status AS "project.status",

	`User`.id          AS "user.id",
	`User`.tb          AS "user.tb",
	`User`.shortname   AS "user.shortname",

	Task.id            AS "task.id",
	Task.code          AS "task.code",
	Task.step          AS "task.step",
	Task.retired       AS "task.retired",
	Task.status        AS "task.status",
	Task.link_type     AS "task.link_type",
	Task.usernames     AS "task.usernames",
	Task.projectname   AS "task.project",
	Task.project_id    AS "task.project_id",
	Task.taskgroup_id  AS "task.taskgroup_id",

	Task_TgDefault.id AS "task.taskgroupdefault_id",
	Task_TgDefault.number AS "task.number",

	/* some repeats here, but cleanup later...*/
	Task_TGroup.id       AS "task_taskgroup.id",
	Task_TGroup.code     AS "task_taskgroup.code",
	Task_TGroup.code2    AS "task_taskgroup.code2",
	Task_TGroup.taskgroupdefault_id AS "task_taskgroup.taskgroupdefault_id",

	Asset.id           AS "asset.id",
	Asset.code         AS "asset.code",
	Asset.type         AS "asset.type",
	`Sequence`.id      AS "sequence.id",
	`Sequence`.code    AS "sequence.code",
	`Sequence`.title   AS "sequence.title",

	SUBSTRING_INDEX(TaskGroupDefault.category, ' ', 1)   AS "taskgroup.category_number",
	SUBSTRING_INDEX(Task_TgDefault.category, ' ', 1)     AS "task.category_number",

	CASE WHEN Taskwork.project_id       = Task.project_id         THEN true ELSE false END AS "match_project_id",
	CASE WHEN TaskGroupDefault.number   = Task_TgDefault.number   THEN true ELSE false END AS "match_number",

	IF ( LENGTH(Task._thumbnail) > 0,
	     Task._thumbnail,
		 TaskGroupDefault._thumbnail
	) AS "_thumbnail",


	IF(( taskgroup.comment_required = TRUE
		  OR ( taskgroup.comment_required IS NULL
			  AND taskgroupdefault.comment_required = TRUE )
		),
		TRUE, FALSE
	) AS "comment_required",

	IF(( taskgroup.comment_required = TRUE
		  OR ( taskgroup.comment_required IS NULL
			   AND taskgroupdefault.comment_required = TRUE ) )
	   AND taskwork.hours > 0
	   AND ( taskwork.comment = ''
			  OR taskwork.comment IS NULL )
	   AND taskwork.date > '2024-04-30', TRUE, FALSE)
	AS "comment_missing" # perhaps redundant - easier to recalculate this in gui when values change


FROM TaskWork

	LEFT OUTER JOIN Project ON TaskWork.project_id = Project.id
	LEFT OUTER JOIN `User` ON TaskWork.user_id = `User`.id
	LEFT OUTER JOIN Task ON TaskWork.task_id = Task.id
	LEFT OUTER JOIN `Sequence` ON Task.sequence_id = `Sequence`.id
	LEFT OUTER JOIN Asset ON Task.asset_id = Asset.id
	LEFT OUTER JOIN TaskGroup ON Taskwork.taskgroup_id = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
	LEFT OUTER JOIN TaskGroup AS Task_TGroup ON Task.taskgroup_id = Task_TGroup.id
	LEFT OUTER JOIN TaskGroupDefault AS Task_TgDefault ON Task_TGroup.taskgroupdefault_id = Task_TgDefault.id

	/* different formatting:

	LEFT OUTER JOIN Project                            ON TaskWork.project_id             = Project.id
	LEFT OUTER JOIN `User`                             ON TaskWork.user_id                = `User`.id
	LEFT OUTER JOIN Task                               ON TaskWork.task_id                = Task.id
	LEFT OUTER JOIN `Sequence`                         ON Task.sequence_id                = `Sequence`.id
	LEFT OUTER JOIN Asset                              ON Task.asset_id                   = Asset.id
	LEFT OUTER JOIN TaskGroup                          ON Taskwork.taskgroup_id           = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault                   ON TaskGroup.taskgroupdefault_id   = TaskGroupDefault.id
	LEFT OUTER JOIN TaskGroup        AS Task_TGroup    ON Task.taskgroup_id               = Task_TGroup.id
	LEFT OUTER JOIN TaskGroupDefault AS Task_TgDefault ON Task_TGroup.taskgroupdefault_id = Task_TgDefault.id

	LEFT OUTER JOIN Project
		ON TaskWork.project_id = Project.id
	LEFT OUTER JOIN `User`
		ON TaskWork.user_id = `User`.id
	LEFT OUTER JOIN Task
		ON TaskWork.task_id = Task.id
	LEFT OUTER JOIN `Sequence
		ON Task.sequence_id = `Sequence`.id
	LEFT OUTER JOIN Asset
		ON Task.asset_id = Asset.id
	LEFT OUTER JOIN TaskGroup
		ON Taskwork.taskgroup_id = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault
		ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
	LEFT OUTER JOIN TaskGroup AS Task_TGroup
		ON Task.taskgroup_id = Task_TGroup.id
	LEFT OUTER JOIN TaskGroupDefault AS Task_TgDefault
		ON Task_TGroup.taskgroupdefault_id = Task_TgDefault.id

	*/

WHERE
	TaskWork.retired = FALSE
	AND TaskWork.date >= :start_date
	AND TaskWork.date <= :end_date
	AND `User`.id = :user_id
GROUP BY taskwork.id, TaskWork.user_id
ORDER BY TaskWork.code DESC