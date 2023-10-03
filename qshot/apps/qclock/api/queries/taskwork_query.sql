SELECT
    IF ( LENGTH(TaskGroup.category) > 0,
	     TaskGroup.category,
		 TaskGroupDefault.category_label ) AS "taskgroup.category",

	IF ( LENGTH(TaskGroup.label) > 0,
	     TaskGroup.label,
		 TaskGroupDefault.label ) AS "taskgroup.label",

	TaskGroupDefault.number AS "taskgroup.number",
	TaskGroup.id            AS "taskgroup.id",
	TaskGroup.ended         AS "taskgroup.ended",
	TaskGroup.project_id    AS "taskgroup.project_id",
	TaskGroup.projectname   AS "taskgroup.project",
	SUBSTRING_INDEX(TaskGroupDefault.category, ' ', 1) as "taskgroup.category_number",

	TaskWork.created_by_str,
	TaskWork.created_at,
	TaskWork.taskgroup_id,
	TaskWork.taskgroup_name,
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
	TaskWork.projectname as "tw_project",
	TaskWork.project_id  as "tw_project_id",
	TaskWork.updated_at,
	TaskWork.updated_by_str,

	Project.id         AS "project.id",
	Project.code       AS "project.code",
	Project.name       AS "project.name",
	Project.fm         AS "project.fm",
	Project.project_type AS "project.type",
	Project.brand      AS "project.brand",
	Project.department AS "project.department",
	Project.status AS "project.status",

	User.id            AS "user.id",
	User.tb            AS "user.tb",
	User.shortname     AS "user.shortname",

	Task.id            AS "task.id",
	Task._thumbnail    AS "task.thumbnail",
	Task.code          AS "task.code",
	Task.step          AS "task.step",
	Task.retired       AS "task.retired",
	Task.status        AS "task.status",
	Task.link_type     AS "task.link_type",
	Task.usernames     AS "task.usernames",
	Task.projectname   AS "task.project",
	Task.project_id    AS "task.project_id",
	Task.taskgroup_id  AS "task.taskgroup_id",

	Sequence.id        AS "sequence.id",
	Sequence.code      AS "sequence.code",
	Sequence.title     AS "sequence.title",

	Asset.id           AS "asset.id",
	Asset.code         AS "asset.code",
	Asset.type         AS "asset.type"

FROM TaskWork
	LEFT OUTER JOIN Project          ON TaskWork.project_id = Project.id
	LEFT OUTER JOIN User             ON TaskWork.user_id    = User.id
	LEFT OUTER JOIN Task             ON TaskWork.task_id    = Task.id
	LEFT OUTER JOIN Sequence         ON Task.sequence_id    = Sequence.id
	LEFT OUTER JOIN Asset            ON Task.asset_id       = Asset.id
	LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
WHERE
	TaskWork.retired = FALSE
	AND TaskWork.date >= :start_date
	AND TaskWork.date <= :end_date
	AND User.id = :user_id
GROUP BY taskwork.id
ORDER BY TaskWork.code DESC