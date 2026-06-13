from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class CaseEvidence(Base):
    __tablename__ = "case_evidence"

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(Integer)
    file_name = Column(String)
    file_path = Column(String)
    file_type = Column(String, nullable=True)
    file_size_bytes = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class FaqItems(Base):
    __tablename__ = "faq_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    question = Column(String)
    answer = Column(String)
    category = Column(String)
    display_order = Column(Integer)
    is_default_open = Column(Integer)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GhostingCases(Base):
    __tablename__ = "ghosting_cases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    submitter_name = Column(String)
    submitter_role = Column(String)
    company_name = Column(String)
    company_email = Column(String)
    role_hired_for = Column(String)
    city = Column(String)
    industry = Column(String)
    estimated_cost_inr = Column(Float, nullable=True)
    days_lost = Column(Integer, nullable=True)
    what_happened = Column(String)
    status = Column(String)
    is_verified = Column(Integer)
    case_reference = Column(String, nullable=True)
    published_quote = Column(String, nullable=True)
    linkedin_verified = Column(Integer)
    gst_verified = Column(Integer)
    moderated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    published_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ModerationLog(Base):
    __tablename__ = "moderation_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(Integer)
    moderator_user_id = Column(Integer, nullable=True)
    action = Column(String)
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class StatAggregates(Base):
    __tablename__ = "stat_aggregates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stat_key = Column(String)
    stat_label = Column(String)
    stat_value = Column(Float)
    display_prefix = Column(String, nullable=True)
    display_suffix = Column(String, nullable=True)
    display_order = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TimelineMilestones(Base):
    __tablename__ = "timeline_milestones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    day_number = Column(Integer)
    label = Column(String)
    phase_state = Column(String)
    display_order = Column(Integer)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


