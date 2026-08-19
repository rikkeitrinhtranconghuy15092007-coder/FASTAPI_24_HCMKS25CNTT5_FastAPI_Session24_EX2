from enum import Enum
from typing import List, Optional
from fastapi import FastAPI, Header, HTTPException, Depends, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel



class UserRole(str, Enum):
    DISPATCHER = "DISPATCHER"
    DRIVER = "DRIVER"
    CUSTOMER_SUPPORT = "CUSTOMER_SUPPORT"


app = FastAPI(title="FlashMove Logistics Backend API")



ALLOWED_ORIGINS = [
    "https://driver.flashmove.io",
    "https://hub.flashmove.io"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type", "X-Role-Identity"],
)



class RoleGuard:
    """
    Lớp bảo vệ / Dependency kiểm tra quyền hạn tập trung cho từng Endpoint.
    Bóc tách header X-Role-Identity, kiểm tra tính hợp lệ và trả về 403 Forbidden nếu không đủ quyền.
    """
    def __init__(self, allowed_roles: List[UserRole]):
        self.allowed_roles = allowed_roles

    def __call__(self, x_role_identity: Optional[str] = Header(None, alias="X-Role-Identity")):

        if not x_role_identity:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"status": "Rejected", "reason": "Unauthorized action for this role"}
            )

        role_value = x_role_identity.strip().upper()


        if role_value not in [r.value for r in self.allowed_roles]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"status": "Rejected", "reason": "Unauthorized action for this role"}
            )

        return role_value



class AssignOrderPayload(BaseModel):
    order_id: str
    driver_id: str

class UpdateStatusPayload(BaseModel):
    order_id: str
    status: str




# 1. POST /api/v1/orders/assign (Chỉ DISPATCHER)
@app.post(
    "/api/v1/orders/assign",
    dependencies=[Depends(RoleGuard([UserRole.DISPATCHER]))]
)
async def assign_order(payload: AssignOrderPayload):
    return {
        "status": "Success",
        "message": f"Đã gán đơn hàng {payload.order_id} cho tài xế {payload.driver_id} thành công.",
        "assigned_by": "DISPATCHER"
    }


@app.patch(
    "/api/v1/orders/status",
    dependencies=[Depends(RoleGuard([UserRole.DISPATCHER, UserRole.DRIVER]))]
)
async def update_order_status(payload: UpdateStatusPayload):
    return {
        "status": "Success",
        "message": f"Cập nhật trạng thái đơn hàng {payload.order_id} thành '{payload.status}' thành công."
    }



@app.get(
    "/api/v1/orders/track",
    dependencies=[Depends(RoleGuard([UserRole.DISPATCHER, UserRole.DRIVER, UserRole.CUSTOMER_SUPPORT]))]
)
async def track_order(order_id: str = "ORD-999"):
    return {
        "status": "Success",
        "order_id": order_id,
        "current_status": "DELIVERING",
        "location": {"lat": 10.7769, "lng": 106.7009},
        "driver_info": {"driver_id": "DRV-102", "name": "Nguyễn Văn A"}
    }