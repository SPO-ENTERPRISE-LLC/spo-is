from __future__ import annotations

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from services.education.app.db.base import Base


class StudentGroup(Base):
    __tablename__ = "student_groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255))

    students: Mapped[list["Student"]] = relationship(back_populates="group")
    tasks: Mapped[list["Task"]] = relationship(back_populates="group")


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(
        ForeignKey("student_groups.id", ondelete="RESTRICT"), index=True
    )
    corporate_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    surname: Mapped[str] = mapped_column(String(255))
    last_name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    group: Mapped["StudentGroup"] = relationship(back_populates="students")
    submissions: Mapped[list["SubmittedTask"]] = relationship(
        back_populates="student", cascade="all, delete-orphan"
    )
