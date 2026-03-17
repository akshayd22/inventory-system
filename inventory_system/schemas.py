from enum import Enum
from pydantic import BaseModel, EmailStr, conint
from typing import List, Optional
from datetime import datetime

# --- Stock Schemas ---
class StockItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    quantity: conint(ge=0) = 0

# --- Vendor Schemas ---
class VendorCreate(BaseModel):
    name: str
    contact_email: EmailStr

class VendorResponse(BaseModel):
    id: int
    name: str
    contact_email: Optional[EmailStr] = None

    class Config:
        from_attributes = True

class StockItemResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    quantity: conint(ge=0)
    vendors: Optional[List[VendorResponse]] = None

    class Config:
        from_attributes = True # allows converting SQLAlchemy objects to this schema

# --- Link Schemas ---
class LinkVendorRequest(BaseModel):
    vendor_id: int # which vendor to link to the stock item

# --- Order Schemas ---
class OrderStatus(str, Enum):
    pending = "Pending"
    approved = "Approved"
    delivered = "Delivered"

class PurchaseOrderCreate(BaseModel):
    stock_item_id: int
    vendor_id: int
    quantity: conint(gt=0)
    status: OrderStatus = OrderStatus.pending

    class Config:
        from_attributes = True

class PurchaseOrderResponse(BaseModel):
    id: int
    stock_item_id: int
    vendor_id: int
    quantity: conint(gt=0)
    status: OrderStatus
    created_at: datetime

    class Config:
        from_attributes = True

        