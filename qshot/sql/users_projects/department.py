from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import relationship
from sqlalchemy import Column, String, Boolean, Integer, DateTime

from .. import base

"""
CREATE TABLE `qa_departments` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `created` timestamp NULL DEFAULT current_timestamp(),
  `modified` timestamp NULL DEFAULT NULL ON UPDATE current_timestamp(),
  `name` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `company_id` int(11) DEFAULT NULL,
  `department_selected` int(11) DEFAULT NULL,
  `description` varchar(200) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `code` varchar(16) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `label_no` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `label_en` varchar(32) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  `order` int(11) DEFAULT NULL,
  `icon_id` int(11) DEFAULT NULL,
  `colour` varchar(16) COLLATE utf8mb4_danish_ci DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=112 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_danish_ci;
"""

class Department(base.EntityBase, base.DeclarativeBase):#, mixin.QprojectMixin):

    __tablename__ = "Department"

    users = association_proxy(
        'positions',
        'user' + '' + '' + 'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXX', # where is this attr?
        creator=lambda u: Role(user=u)
    )

    positions = relationship(
        "Position",
        back_populates = "department",
        cascade = 'all, delete-orphan',
        primaryjoin = 'Department.id==Position.department_id'
    )

    code = Column(String(128))
    order = Column(Integer)
    fm = Column(Integer)
    sync_date = Column(DateTime)