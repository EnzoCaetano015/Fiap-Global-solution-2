```python
from datetime import date

from sqlalchemy import CheckConstraint, Date, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ...core.database import Base


class Source(Base):
    __tablename__ = 'sources'
    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(Text)
    collected_on: Mapped[date] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(Text)


class Unit(Base):
    __tablename__ = 'units'
    __table_args__ = (CheckConstraint("type IN ('CRAS', 'CREAS', 'CENTRO_POP')"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    type: Mapped[str] = mapped_column(String(20), index=True)
    description: Mapped[str | None] = mapped_column(Text)
    address: Mapped[str | None] = mapped_column(Text)
    district: Mapped[str | None] = mapped_column(String(100), index=True)
    phone: Mapped[str | None] = mapped_column(String(200))
    email: Mapped[str | None] = mapped_column(String(200))
    opening_hours: Mapped[str | None] = mapped_column(String(200))
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    source_id: Mapped[int] = mapped_column(ForeignKey('sources.id'))
    source_url: Mapped[str] = mapped_column(Text)
    verified_on: Mapped[date | None] = mapped_column(Date)


class DatasetState(Base):
    """Only a reviewed import may mark the catalog as loaded."""
    __tablename__ = 'dataset_state'
    id: Mapped[int] = mapped_column(primary_key=True)
    loaded_on: Mapped[date] = mapped_column(Date)
```
