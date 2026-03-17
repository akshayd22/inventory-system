import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import StockItem, Vendor
from ..schemas import StockItemCreate, StockItemResponse, LinkVendorRequest, VendorResponse
from typing import List

router = APIRouter(prefix="/stock", tags=["Stock"])
logger = logging.getLogger(__name__)

@router.post("/", response_model=StockItemResponse)
def create_stock_item(item: StockItemCreate, db: Session = Depends(get_db)):
    db_item = StockItem(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    logger.info("create_stock_item success stock_item_id=%s name=%s", db_item.id, db_item.name)
    return db_item

@router.get("/", response_model=List[StockItemResponse])
def list_stock_items(db: Session = Depends(get_db)):
    return db.query(StockItem).all()

@router.get("/{item_id}", response_model=StockItemResponse)
def get_stock_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(StockItem).filter(StockItem.id == item_id).first()
    if not item:
        logger.warning("get_stock_item not_found stock_item_id=%s", item_id)
        raise HTTPException(status_code=404, detail="Stock item not found")
    return item

# KEY ROUTE: Link a vendor to a stock item
@router.post("/{item_id}/vendors", response_model=StockItemResponse)
def link_vendor_to_item(item_id: int, body: LinkVendorRequest, db: Session = Depends(get_db)):
    item = db.query(StockItem).filter(StockItem.id == item_id).first()
    if not item:
        logger.warning("link_vendor_to_item stock_item_not_found stock_item_id=%s", item_id)
        raise HTTPException(status_code=404, detail="Stock item not found")

    vendor = db.query(Vendor).filter(Vendor.id == body.vendor_id).first()
    if not vendor:
        logger.warning("link_vendor_to_item vendor_not_found vendor_id=%s", body.vendor_id)
        raise HTTPException(status_code=404, detail="Vendor not found")

    if vendor in item.vendors:
        logger.info(
            "link_vendor_to_item already_linked stock_item_id=%s vendor_id=%s",
            item_id,
            body.vendor_id,
        )
        raise HTTPException(status_code=400, detail="Vendor already linked to this item")

    item.vendors.append(vendor)  # SQLAlchemy handles the association table insert
    db.commit()
    db.refresh(item)
    logger.info(
        "link_vendor_to_item success stock_item_id=%s vendor_id=%s",
        item_id,
        body.vendor_id,
    )
    return item

# Get all vendors linked to a stock item
@router.get("/{item_id}/vendors", response_model=List[VendorResponse])
def get_vendors_for_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(StockItem).filter(StockItem.id == item_id).first()
    if not item:
        logger.warning("get_vendors_for_item stock_item_not_found stock_item_id=%s", item_id)
        raise HTTPException(status_code=404, detail="Stock item not found")
    return item.vendors