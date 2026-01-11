from pydantic import BaseModel, Field


class Bond(BaseModel):
    """Bond model"""
    name: str = Field(..., description="Bond name")
    ticker: str = Field(..., description="Ticker")
    figi: str = Field(..., description="FIGI identifier")
    current_price: float = Field(..., description="Current price")
    nominal: int = Field(..., description="Nominal value")
    aci: float = Field(..., description="ACI (Accrued Coupon Interest)")
    maturity_date: str = Field(..., description="Maturity date")
    coupon_quantity: int = Field(..., description="Number of coupons")
    coupon_value: float = Field(..., description="Coupon value")
    annual_yield_pct: float = Field(..., description="Annual yield in percent")
    months_to_maturity: float = Field(..., description="Months to maturity")
    credit_rating: str = Field(..., description="Credit rating")
    
    @property
    def price_percent_of_nominal(self) -> float:
        return round(self.current_price / self.nominal * 100, 2)
    
    @property
    def total_coupons(self) -> float:
        return round(self.coupon_quantity * self.coupon_value, 2)
    
    def to_excel_row(self, row_number: int) -> list:
        """Convert bond to Excel row format with all fields."""
        return [
            row_number,
            self.ticker,
            self.name,
            self.annual_yield_pct,
            self.maturity_date,
            self.months_to_maturity,
            round(self.current_price, 2),
            self.price_percent_of_nominal,
            self.nominal,
            round(self.aci, 2),
            self.coupon_quantity,
            round(self.coupon_value, 2),
            self.total_coupons,
            self.credit_rating,
            self.figi
        ]
    
    class Config:
        frozen = False

