import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import PurchaseOrder, StockItem, Vendor
from ..schemas import OrderStatus, PurchaseOrderCreate, PurchaseOrderResponse
from typing import List

router = APIRouter(prefix="/orders", tags=["Orders"])
logger = logging.getLogger(__name__)

@router.post("/", response_model=PurchaseOrderResponse)
def create_order(order: PurchaseOrderCreate, db: Session = Depends(get_db)):
    # Step 1: Check the stock item exists
    item = db.query(StockItem).filter(StockItem.id == order.stock_item_id).first()
    if not item:
        logger.warning("create_order stock_item_not_found stock_item_id=%s", order.stock_item_id)
        raise HTTPException(status_code=404, detail="Stock item not found")

    # Step 2: Check the vendor exists
    vendor = db.query(Vendor).filter(Vendor.id == order.vendor_id).first()
    if not vendor:
        logger.warning("create_order vendor_not_found vendor_id=%s", order.vendor_id)
        raise HTTPException(status_code=404, detail="Vendor not found")

    # Step 3: THE KEY CHECK — vendor must be linked to this specific item
    if vendor not in item.vendors:
        logger.warning(
            "create_order vendor_not_linked stock_item_id=%s vendor_id=%s",
            order.stock_item_id,
            order.vendor_id,
        )
        raise HTTPException(
            status_code=400,
            detail=f"Vendor '{vendor.name}' is not approved for item '{item.name}'. Link them first."
        )

    # Step 4: Create the order
    db_order = PurchaseOrder(**order.model_dump(exclude_unset=True))
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    logger.info(
        "create_order success order_id=%s stock_item_id=%s vendor_id=%s quantity=%s",
        db_order.id,
        db_order.stock_item_id,
        db_order.vendor_id,
        db_order.quantity,
    )
    return db_order

@router.get("/", response_model=List[PurchaseOrderResponse])
def list_orders(db: Session = Depends(get_db)):
    return db.query(PurchaseOrder).all()

@router.patch("/{order_id}/status")
def update_order_status(order_id: int, status: OrderStatus, db: Session = Depends(get_db)):
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == order_id).first()
    if not order:
        logger.warning("update_order_status order_not_found order_id=%s", order_id)
        raise HTTPException(status_code=404, detail="Order not found")
    order.status = status.value
    db.commit()
    logger.info("update_order_status success order_id=%s status=%s", order_id, status.value)
    return {"message": f"Order {order_id} status updated to {status.value}"}