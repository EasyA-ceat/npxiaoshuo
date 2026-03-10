from coze_coding_dev_sdk.database import Base

from sqlalchemy import BigInteger, Boolean, Column, DateTime, Double, ForeignKey, Integer, Numeric, PrimaryKeyConstraint, String, Table, Text, text
from sqlalchemy.dialects.postgresql import OID
from typing import Optional
import datetime

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

class HealthCheck(Base):
    __tablename__ = 'health_check'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='health_check_pkey'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    updated_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True), server_default=text('now()'))


t_pg_stat_statements = Table(
    'pg_stat_statements', Base.metadata,
    Column('userid', OID),
    Column('dbid', OID),
    Column('toplevel', Boolean),
    Column('queryid', BigInteger),
    Column('query', Text),
    Column('plans', BigInteger),
    Column('total_plan_time', Double(53)),
    Column('min_plan_time', Double(53)),
    Column('max_plan_time', Double(53)),
    Column('mean_plan_time', Double(53)),
    Column('stddev_plan_time', Double(53)),
    Column('calls', BigInteger),
    Column('total_exec_time', Double(53)),
    Column('min_exec_time', Double(53)),
    Column('max_exec_time', Double(53)),
    Column('mean_exec_time', Double(53)),
    Column('stddev_exec_time', Double(53)),
    Column('rows', BigInteger),
    Column('shared_blks_hit', BigInteger),
    Column('shared_blks_read', BigInteger),
    Column('shared_blks_dirtied', BigInteger),
    Column('shared_blks_written', BigInteger),
    Column('local_blks_hit', BigInteger),
    Column('local_blks_read', BigInteger),
    Column('local_blks_dirtied', BigInteger),
    Column('local_blks_written', BigInteger),
    Column('temp_blks_read', BigInteger),
    Column('temp_blks_written', BigInteger),
    Column('shared_blk_read_time', Double(53)),
    Column('shared_blk_write_time', Double(53)),
    Column('local_blk_read_time', Double(53)),
    Column('local_blk_write_time', Double(53)),
    Column('temp_blk_read_time', Double(53)),
    Column('temp_blk_write_time', Double(53)),
    Column('wal_records', BigInteger),
    Column('wal_fpi', BigInteger),
    Column('wal_bytes', Numeric),
    Column('jit_functions', BigInteger),
    Column('jit_generation_time', Double(53)),
    Column('jit_inlining_count', BigInteger),
    Column('jit_inlining_time', Double(53)),
    Column('jit_optimization_count', BigInteger),
    Column('jit_optimization_time', Double(53)),
    Column('jit_emission_count', BigInteger),
    Column('jit_emission_time', Double(53)),
    Column('jit_deform_count', BigInteger),
    Column('jit_deform_time', Double(53)),
    Column('stats_since', DateTime(True)),
    Column('minmax_stats_since', DateTime(True))
)


t_pg_stat_statements_info = Table(
    'pg_stat_statements_info', Base.metadata,
    Column('dealloc', BigInteger),
    Column('stats_reset', DateTime(True))
)


class NovelCharacter(Base):
    __tablename__ = 'novel_characters'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='novel_characters_pkey'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, comment="角色名称")
    role_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="角色类型（主角/配角/反派）")
    personality: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="性格特点")
    appearance: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="外貌描述")
    background: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="背景故事")
    relationships: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="人物关系")
    tags: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="标签")
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), server_default=text('now()'), nullable=False)
    updated_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True), onupdate=func.now(), nullable=True)


class NovelOutline(Base):
    __tablename__ = 'novel_outlines'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='novel_outlines_pkey'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False, comment="小说标题")
    genre: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="小说类型（如：古言/现言/总裁/重生）")
    theme: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="小说主题")
    main_plot: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="主线剧情")
    sub_plots: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="支线剧情")
    total_chapters: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, default=2000, comment="总章节数")
    words_per_chapter: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, default=2500, comment="每章字数")
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="备注")
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), server_default=text('now()'), nullable=False)
    updated_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True), onupdate=func.now(), nullable=True)


class NovelChapter(Base):
    __tablename__ = 'novel_chapters'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='novel_chapters_pkey'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    outline_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("novel_outlines.id"), nullable=True, comment="大纲ID")
    chapter_number: Mapped[int] = mapped_column(Integer, nullable=False, comment="章节号")
    title: Mapped[str] = mapped_column(String(500), nullable=False, comment="章节标题")
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="章节摘要")
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="章节内容")
    word_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="实际字数")
    status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, default="draft", comment="状态（draft/completed/published）")
    file_key: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="对象存储key")
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), server_default=text('now()'), nullable=False)
    updated_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime(True), onupdate=func.now(), nullable=True)
