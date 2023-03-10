
SELECT
	IF (LENGTH(TaskGroup.category) > 0,
		TaskGroup.category,
		TaskGroupDefault.category_label)
		AS "taskgroup.category",
	IF (LENGTH(TaskGroup.label) > 0,
		TaskGroup.label,
		TaskGroupDefault.label)
		AS "taskgroup.label",
	TaskGroupDefault.number AS "taskgroup.number",
	TaskGroup.id            AS "taskgroup.id",
	TaskGroup.start_date    AS "taskgroup.start_date",
	TaskGroup.end_date      AS "taskgroup.end_date",
	TaskGroup.ended         AS "taskgroup.ended",
	TaskGroup.tb            AS "taskgroup.tb",

	TaskWork.created_by_str,
	TaskWork.updated_by_str,
	TaskWork.taskgroup_id,
	TaskWork.id,
	TaskWork.code,
	TaskWork.name,
	TaskWork.date,
	TaskWork.username,
	TaskWork.step,
	TaskWork.hours,
	TaskWork.comment,
	TaskWork._metadata,

	Project.id         AS "project.id",
	Project.code       AS "project.code",
	Project.name       AS "project.name",
	Project.tb         AS "project.tb",
	Project.fm         AS "project.fm",
	Project.start_date AS "project.start_date",
	Project.due_date   AS "project.due_date",

	User.id            AS "user.id",
	User.tb            AS "user.tb",
	User.shortname     AS "user.shortname",

	Task.id            AS "task.id",
	Task._thumbnail    AS "task.thumbnail",
	Task.code          AS "task.code",
	Task.step          AS "task.step",
	Task.retired       AS "task.retired",
	Task.status        AS "task.status",
	Task.bid_days      AS "task.bid_days",
	Task.days_adjust   AS "task.days_adjust",
	Task.worked        AS "task.worked",
	Task.remaining     AS "task.remaining",
	Task.link_type     AS "task.link_type",

	Sequence.id        AS "sequence.id",
	Sequence.code      AS "sequence.code",

	Asset.id           AS "asset.id",
	Asset.code         AS "asset.code",
	Asset.type         AS "asset.type"

FROM TaskWork
	LEFT OUTER JOIN Project          ON Taskwork.project_id           = Project.id
	LEFT OUTER JOIN User             ON Taskwork.user_id              = User.id
	LEFT OUTER JOIN Task             ON Taskwork.task_id              = Task.id
	LEFT OUTER JOIN Sequence         ON Task.sequence_id              = Sequence.id
	LEFT OUTER JOIN Asset            ON Task.asset_id                 = Asset.id
	LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id         = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id

WHERE TaskWork.retired = 0
	AND TaskWork.date >= '2023-02-01'
	AND TaskWork.date <  '2023-02-66'
	AND User.shortname = 'jo'

ORDER BY TaskWork.date