# 실전 예제 (Real-World Examples)

> Python/FastAPI 프로젝트에서 DDD를 적용한 실제 사례

## 1. 이커머스 플랫폼 예시

### 도메인 모델 구조

```python
# app/domain/contexts/product/entities.py
@dataclass
class Product(Entity):
    """상품 엔티티"""
    
    id: ProductId
    name: str
    description: str
    price: Money
    category: str
    stock: int
    
    def __post_init__(self):
        self.validate()
    
    def validate(self) -> None:
        if self.stock < 0:
            raise InvalidProductError("Stock cannot be negative")
        if self.price.amount <= 0:
            raise InvalidProductError("Price must be positive")
    
    def reduce_stock(self, quantity: int) -> None:
        """재고 차감"""
        if quantity > self.stock:
            raise InsufficientStockError(
                f"Insufficient stock: {self.stock}, requested: {quantity}"
            )
        self.stock -= quantity
        self.mark_as_updated()
    
    def is_in_stock(self, quantity: int) -> bool:
        """재고 여부 확인"""
        return self.stock >= quantity

# app/domain/contexts/order/aggregates.py
class Order(AggregateRoot):
    """주문 애그리거트"""
    
    def __init__(
        self,
        id: OrderId,
        customer_id: UUID,
        items: List[OrderItem]
    ):
        super().__init__(id.value)
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING
        self.created_at = datetime.utcnow()
        
        # 생성 이벤트
        self.add_event(OrderCreatedEvent(
            order_id=self.id.value,
            customer_id=self.customer_id
        ))
    
    def apply_coupon(self, coupon: Coupon) -> None:
        """쿠폰 적용"""
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStatusError("Cannot apply coupon to confirmed order")
        
        if not coupon.is_valid():
            raise InvalidCouponError("Coupon is expired or inactive")
        
        self.applied_coupon = coupon
        self.discount_amount = coupon.calculate_discount(self.calculate_total())
        self.mark_as_updated()

    def calculate_total(self) -> Money:
        total = Money(Decimal(0))
        
        for item in self.items:
            total = total.add(item.calculate_subtotal())
        
        # 할인 적용
        if hasattr(self, 'discount_amount'):
            total = total.subtract(self.discount_amount)
        
        return total
```

### 실제 API 엔드포인트

```python
# app/presentation/api/v1/endpoints/products.py
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List

router = APIRouter(prefix="/products", tags=["products"])

@router.get("", response_model=List[ProductResponse])
async def list_products(
    category: str | None = Query(None, description="카테고리 필터"),
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    in_stock: bool | None = Query(None, description="재고 있는 상품만"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    handler: ListProductsHandler = Depends()
) -> List[ProductResponse]:
    """상품 목록 조회"""
    query = ListProducts(
        category=category,
        min_price=Decimal(str(min_price)) if min_price else None,
        max_price=Decimal(str(max_price)) if max_price else None,
        in_stock=in_stock,
        skip=skip,
        limit=limit
    )
    
    return await handler.handle(query)

@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: str,
    handler: GetProductHandler = Depends()
) -> ProductResponse:
    """상품 상세 조회"""
    query = GetProduct(product_id=UUID(product_id))
    
    return await handler.handle(query)

@router.get("/categories", response_model=List[str])
async def get_categories(
    handler: GetCategoriesHandler = Depends()
) -> List[str]:
    """카테고리 목록 조회"""
    return await handler.handle(GetCategories())

# app/presentation/api/v1/endpoints/orders.py
@router.post("", response_model=OrderResponse, status_code=201)
async def create_order(
    request: OrderCreateRequest,
    current_user: CurrentUser = Depends(get_current_user),
    handler: CreateOrderHandler = Depends()
) -> OrderResponse:
    """주문 생성"""
    # 고객 ID는 현재 로그인한 사용자
    command = CreateOrder(
        order_id=UUID(),
        customer_id=current_user.id,
        items=[item.to_domain() for item in request.items],
        shipping_address=request.shipping_address
    )
    
    order = await handler.handle(command)
    
    return OrderResponse.from_domain(order)

@router.post("/{order_id}/apply-coupon", response_model=OrderResponse)
async def apply_coupon(
    order_id: str,
    request: CouponApplyRequest,
    handler: ApplyCouponHandler = Depends()
) -> OrderResponse:
    """쿠폰 적용"""
    command = ApplyCoupon(
        order_id=UUID(order_id),
        coupon_code=request.coupon_code
    )
    
    order = await handler.handle(command)
    
    return OrderResponse.from_domain(order)
```

## 2. 결제 시스템 예시

### 도메인 모델

```python
# app/domain/contexts/payment/entities.py
@dataclass
class Payment(Entity):
    """결제 엔티티"""
    
    id: PaymentId
    order_id: UUID
    amount: Money
    payment_method: str  # "credit_card", "kakao_pay", "naver_pay"
    status: PaymentStatus
    transaction_id: str | None = None
    
    def __post_init__(self):
        self.validate()
    
    def validate(self) -> None:
        if self.amount.amount <= 0:
            raise InvalidPaymentError("Amount must be positive")
    
    def succeed(self, transaction_id: str) -> None:
        """결제 성공"""
        if self.status != PaymentStatus.PENDING:
            raise InvalidPaymentStatusError(
                f"Cannot succeed payment in {self.status} status"
            )
        
        self.status = PaymentStatus.SUCCEEDED
        self.transaction_id = transaction_id
        self.mark_as_updated()
        
        self.add_event(PaymentSucceededEvent(
            payment_id=self.id.value,
            order_id=self.order_id,
            amount=self.amount.amount,
            transaction_id=transaction_id
        ))
    
    def fail(self, reason: str) -> None:
        """결제 실패"""
        if self.status != PaymentStatus.PENDING:
            raise InvalidPaymentStatusError(
                f"Cannot fail payment in {self.status} status"
            )
        
        self.status = PaymentStatus.FAILED
        self.mark_as_updated()
        
        self.add_event(PaymentFailedEvent(
            payment_id=self.id.value,
            order_id=self.order_id,
            amount=self.amount.amount,
            reason=reason
        ))

# 결제 상태
class PaymentStatus(str, Enum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    REFUNDED = "refunded"
```

### PG 통합

```python
# app/infrastructure/external_services/payment_gateway.py
from abc import ABC, abstractmethod
from typing import Optional

class PaymentGateway(ABC):
    """결제 게이트웨이 인터페이스"""
    
    @abstractmethod
    async def charge(
        self,
        amount: Money,
        payment_method: str,
        payment_details: dict
    ) -> PaymentResult:
        """결제 요청"""
        pass
    
    @abstractmethod
    async def refund(
        self,
        transaction_id: str,
        amount: Money
    ) -> RefundResult:
        """환불 요청"""
        pass
    
    @abstractmethod
    async def get_payment_status(
        self,
        transaction_id: str
    ) -> PaymentStatus:
        """결제 상태 조회"""
        pass

class TossPaymentGateway(PaymentGateway):
    """토스페이먼츠 결제 게이트웨이 구현"""
    
    def __init__(self, api_key: str, secret_key: str):
        self.api_key = api_key
        self.secret_key = secret_key
        self.base_url = "https://api.tosspayments.com"
    
    async def charge(
        self,
        amount: Money,
        payment_method: str,
        payment_details: dict
    ) -> PaymentResult:
        # 토스페이먼츠 API 호출
        headers = {
            "Authorization": f"Basic {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "amount": int(amount.amount),
            "orderId": str(uuid4()),
            "paymentMethodType": payment_method,
            "paymentDetails": payment_details
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/payments",
                json=payload,
                headers=headers
            )
            
            data = response.json()
            
            if response.status_code == 200 and data.get("status") == "SUCCESS":
                return PaymentResult(
                    success=True,
                    transaction_id=data["paymentKey"],
                    transaction_data=data
                )
            else:
                return PaymentResult(
                    success=False,
                    error_code=data.get("code"),
                    error_message=data.get("message")
                )

class NicePayPaymentGateway(PaymentGateway):
    """나이스페이 결제 게이트웨이 구현"""
    
    def __init__(self, merchant_id: str, secret_key: str):
        self.merchant_id = merchant_id
        self.secret_key = secret_key
    
    async def charge(
        self,
        amount: Money,
        payment_method: str,
        payment_details: dict
    ) -> PaymentResult:
        # 나이스페이 API 호출
        # ... 구현 생략
        pass
```

## 3. 알림 시스템 예시

### 도메인 이벤트

```python
# app/domain/contexts/notification/domain_events.py
@dataclass(frozen=True)
class NotificationRequestedEvent(DomainEvent):
    """알림 요청 이벤트"""
    
    recipient_id: UUID
    recipient_type: str  # "user", "admin"
    channel: str  # "email", "sms", "push"
    title: str
    message: str
    priority: str  # "low", "normal", "high"
    
    def __post_init__(self):
        super().__init__(
            aggregate_id=self.recipient_id,
            aggregate_type="Notification",
            event_type="NotificationRequested"
        )
    
    def _get_event_data(self) -> dict:
        return {
            "recipient_id": str(self.recipient_id),
            "recipient_type": self.recipient_type,
            "channel": self.channel,
            "title": self.title,
            "message": self.message,
            "priority": self.priority
        }
```

### 알림 서비스

```python
# app/domain/contexts/notification/services/notification_service.py
class NotificationService:
    """알림 도메인 서비스"""
    
    @staticmethod
    def should_send_notification(
        user: User,
        notification_type: str
    ) -> bool:
        """알림 발송 여부 결정"""
        
        # 사용자 알림 설정 확인
        preferences = user.notification_preferences
        
        if notification_type == "order_created":
            return preferences.order_notifications
        elif notification_type == "promotion":
            return preferences.promotion_notifications
        elif notification_type == "system":
            return preferences.system_notifications
        
        return True

# app/infrastructure/external_services/email_service.py
class EmailService:
    """이메일 발송 서비스"""
    
    def __init__(self, smtp_host: str, smtp_port: int, username: str, password: str):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: str | None = None
    ) -> bool:
        """이메일 발송"""
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = self.username
        message["To"] = to_email
        
        # HTML 컨텐츠
        html_part = MIMEText(html_content, "html", "utf-8")
        message.attach(html_part)
        
        # 텍스트 컨텐츠 (선택)
        if text_content:
            text_part = MIMEText(text_content, "plain", "utf-8")
            message.attach(text_part)
        
        # SMTP 발송
        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(message)
            
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    async def send_order_confirmation(
        self,
        to_email: str,
        order_id: UUID,
        order_items: List[OrderItem],
        total_amount: Money
    ) -> bool:
        """주문 확인 이메일 발송"""
        
        html_content = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                .container {{ max-width: 600px; margin: 0 auto; }}
                .header {{ background-color: #007bff; color: white; padding: 20px; }}
                .content {{ padding: 20px; }}
                .order-item {{ border-bottom: 1px solid #eee; padding: 10px 0; }}
                .total {{ font-size: 18px; font-weight: bold; margin-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>주문 확인</h1>
                </div>
                <div class="content">
                    <p>안녕하세요! 주문이 접수되었습니다.</p>
                    
                    <h2>주문 번호: {order_id}</h2>
                    
                    <h3>주문 상품</h3>
                    {''.join(f'''
                    <div class="order-item">
                        <p>{item.product_name} x {item.quantity}</p>
                        <p>₩{item.subtotal_amount:,.0f}</p>
                    </div>
                    ''' for item in order_items)}
                    
                    <div class="total">
                        <p>총 금액: ₩{total_amount.amount:,.0f}</p>
                    </div>
                    
                    <p>감사합니다!</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        subject = f"[주문 확인] 주문 번호: {order_id}"
        
        return await self.send_email(
            to_email=to_email,
            subject=subject,
            html_content=html_content
        )
```

## 4. 재고 관리 시스템 예시

### 재고 애그리거트

```python
# app/domain/contexts/inventory/aggregates.py
class Stock(AggregateRoot):
    """재고 애그리거트"""
    
    def __init__(
        self,
        id: StockId,
        product_id: UUID,
        quantity: int,
        warehouse_id: UUID
    ):
        super().__init__(id.value)
        self.product_id = product_id
        self.quantity = quantity
        self.warehouse_id = warehouse_id
        self.reserved_quantity = 0
    
    def reserve(self, quantity: int, order_id: UUID) -> None:
        """재고 예약"""
        if self.quantity - self.reserved_quantity < quantity:
            raise InsufficientStockError(
                f"Insufficient stock: available={self.quantity - self.reserved_quantity}, requested={quantity}"
            )
        
        self.reserved_quantity += quantity
        self.reservations[order_id] = quantity
        self.mark_as_updated()
        
        self.add_event(StockReservedEvent(
            stock_id=self.id.value,
            product_id=self.product_id,
            quantity=quantity,
            order_id=order_id
        ))
    
    def release_reservation(self, order_id: UUID) -> None:
        """재고 예약 해제"""
        if order_id not in self.reservations:
            raise ReservationNotFoundError(f"Reservation for order {order_id} not found")
        
        quantity = self.reservations.pop(order_id)
        self.reserved_quantity -= quantity
        self.mark_as_updated()
        
        self.add_event(StockReservationReleasedEvent(
            stock_id=self.id.value,
            product_id=self.product_id,
            quantity=quantity,
            order_id=order_id
        ))
    
    def confirm_reservation(self, order_id: UUID) -> None:
        """재고 예약 확정 (주문 확정 시)"""
        if order_id not in self.reservations:
            raise ReservationNotFoundError(f"Reservation for order {order_id} not found")
        
        quantity = self.reservations.pop(order_id)
        self.quantity -= quantity
        self.reserved_quantity -= quantity
        self.mark_as_updated()
        
        self.add_event(StockDeductedEvent(
            stock_id=self.id.value,
            product_id=self.product_id,
            quantity=quantity,
            order_id=order_id
        ))
    
    def restock(self, quantity: int) -> None:
        """재고 충전"""
        if quantity <= 0:
            raise InvalidRestockQuantityError("Quantity must be positive")
        
        self.quantity += quantity
        self.mark_as_updated()
        
        self.add_event(StockRestockedEvent(
            stock_id=self.id.value,
            product_id=self.product_id,
            quantity=quantity,
            new_quantity=self.quantity
        ))
    
    def get_available_quantity(self) -> int:
        """사용 가능한 재고 수량"""
        return self.quantity - self.reserved_quantity
    
    def is_low_stock(self, threshold: int = 10) -> bool:
        """재고 부족 여부 확인"""
        return self.get_available_quantity() < threshold
```

## 요약

| 시나리오 | 핵심 패턴 | 주요 컴포넌트 |
|----------|------------|----------------|
| **이커머스** | Aggregate, Value Object, Repository | Product, Order, Coupon |
| **결제 시스템** | Domain Service, External Integration | Payment, PaymentGateway |
| **알림 시스템** | Domain Events, Message Bus | NotificationRequested, EmailService |
| **재고 관리** | Aggregate Root, Consistency Rules | Stock, StockReservation |

## 참고 프로젝트

- [minos-python](https://github.com/minos-framework/minos-python) - Python DDD 프레임워크
- [python-ddd](https://github.com/pgorecki/python-ddd) - DDD 예제 구현
- [fastapi-template](https://github.com/p0llopez/fastapi-template) - FastAPI DDD 템플릿
