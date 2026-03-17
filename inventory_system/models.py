from sqlalchemy import Column, Integer, String, ForeignKey, Table, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

# This is association table  - its what makes many to many work
# It has no class, just a table object

stock_vendor = Table(
    "stock_vendor",
    Base.metadata,
    Column("stock_item_id", Integer, ForeignKey("stock_items.id"), primary_key=True),
    Column("vendor_id", Integer, ForeignKey("vendors.id"), primary_key=True),
)

class StockItem(Base):
    __tablename__ = "stock_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String)
    quantity = Column(Integer, default=0)

    # This creates the python relationship - SQLAlchemy handle the JOIN
    # secondary=stock_vendor tells it to use the association table
    vendors = relationship("Vendor", secondary=stock_vendor, back_populates="stock_items")
    orders = relationship("PurchaseOrder", back_populates="stock_item")

class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    contact_email = Column(String, unique=True, nullable=False)

    stock_items = relationship("StockItem", secondary=stock_vendor, back_populates="vendors")
    orders = relationship("PurchaseOrder", back_populates="vendor")

class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id = Column(Integer, primary_key=True, index=True)
    stock_item_id = Column(Integer, ForeignKey("stock_items.id"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    status = Column(String, default="Pending") # pending, approved, delivered
    created_at = Column(DateTime, default=datetime.utcnow)

    stock_item = relationship("StockItem", back_populates="orders")
    vendor = relationship("Vendor", back_populates="orders")
    