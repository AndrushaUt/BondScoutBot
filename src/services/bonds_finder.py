import datetime
import calendar
import time
import logging
import os
import threading
from typing import Callable
from dateutil.relativedelta import relativedelta
from tinkoff.invest import Client, InstrumentStatus
from tinkoff.invest.schemas import GetBondEventsRequest, EventType
from tinkoff.invest.exceptions import RequestError
from grpc import StatusCode

from src.models.bond import Bond

os.environ['GRPC_DNS_RESOLVER'] = 'native'
logger = logging.getLogger(__name__)
logging.getLogger('tinkoff.invest').setLevel(logging.WARNING)

BROKER_COMMISSION = 1.003
TAX_COEFFICIENT = 0.87
REQUEST_DELAY = 0.1

RISK_LEVEL_MAP = {
    0: "Unspecified",
    1: "Low",
    2: "Moderate",
    3: "High",
}

def format_credit_rating(rating: any) -> str:
    """Convert bond rating to human-readable format.
    Handles RiskLevel enum, string ratings, and agency ratings (Moody's, S&P, Fitch).
    """
    if rating is None:
        return "No data"
    
    rating_str = str(rating)
    
    if "RISK_LEVEL_UNSPECIFIED" in rating_str or rating == 0:
        return "Unspecified"
    elif "RISK_LEVEL_LOW" in rating_str or rating == 1:
        return "Low risk"
    elif "RISK_LEVEL_MODERATE" in rating_str or rating == 2:
        return "Moderate risk"
    elif "RISK_LEVEL_HIGH" in rating_str or rating == 3:
        return "High risk"
    
    if isinstance(rating, str) and rating and rating != "None":
        return rating
    
    try:
        if hasattr(rating, 'value'):
            risk_value = rating.value
        else:
            risk_value = int(rating)
        return RISK_LEVEL_MAP.get(risk_value, "No data")
    except (ValueError, AttributeError):
        return "No data"

def check_yield_threshold(months_to_maturity: float, annual_yield_pct: float) -> bool:
    years_to_maturity = months_to_maturity / 12
    
    if years_to_maturity <= 1.0:
        min_yield = 16.1
    elif 1.0 < years_to_maturity <= 1.25:
        min_yield = 15.65
    elif 1.25 < years_to_maturity <= 1.5:
        min_yield = 15.23
    elif 1.5 < years_to_maturity <= 1.75:
        min_yield = 15.0
    else:
        min_yield = 15.0
    
    return min_yield <= annual_yield_pct

def find_bonds(
    token: str, 
    progress_callback: Callable[[int, int, int, bool], None] | None = None,
    stop_event: threading.Event | None = None
) -> list[Bond]:
    """Search bonds via Tinkoff Invest API using specified criteria.
    
    Filters bonds by maturity (1-2 years), currency (RUB), fixed coupon,
    no amortization, no call options. Calculates yield including commission and tax.
    
    Args:
        token: Tinkoff Invest API token
        progress_callback: Optional callback(processed, found, total, waiting) for progress updates
        stop_event: Optional threading.Event to stop search gracefully
    
    Returns:
        List of Bond objects sorted by yield descending
    """
    found_bonds: list[Bond] = []
    now = datetime.datetime.now()
    processed_count = 0
    
    min_maturity = now + relativedelta(years=1)
    max_maturity = now + relativedelta(years=2)
    
    with Client(token) as client:
        bonds = client.instruments.bonds(instrument_status=InstrumentStatus.INSTRUMENT_STATUS_ALL)
        total_bonds = len(bonds.instruments)
        
        for bond in bonds.instruments:
            if stop_event and stop_event.is_set():
                logger.info("Bond search interrupted by stop signal")
                break
            if bond.maturity_date:
                maturity_date = bond.maturity_date.replace(tzinfo=None)
                if min_maturity <= maturity_date <= max_maturity:
                    try:
                        processed_count += 1
                        
                        if progress_callback and processed_count % 10 == 0:
                            progress_callback(processed_count, len(found_bonds), total_bonds, False)
                        
                        if bond.nominal.currency != 'rub':
                            continue

                        bond_info = client.instruments.bond_by(id_type=1, id=bond.figi)
                        
                        if bond_info.instrument.floating_coupon_flag:
                            continue
                        
                        if bond_info.instrument.amortization_flag:
                            continue
                        
                        credit_rating = bond_info.instrument.risk_level if hasattr(bond_info.instrument, 'risk_level') else None
                        if not credit_rating and hasattr(bond_info.instrument, 'rating_moody'):
                            credit_rating = bond_info.instrument.rating_moody
                        if not credit_rating and hasattr(bond_info.instrument, 'rating_sp'):
                            credit_rating = bond_info.instrument.rating_sp
                        if not credit_rating and hasattr(bond_info.instrument, 'rating_fitch'):
                            credit_rating = bond_info.instrument.rating_fitch

                        request_for_offers = GetBondEventsRequest(from_=now, to=max_maturity, instrument_id=bond.uid)
                        bond_offers = client.instruments.get_bond_events(request_for_offers)
                        
                        has_offers = False
                        for event in bond_offers.events:
                            if event.event_type == EventType.EVENT_TYPE_CALL:
                                has_offers = True
                                break
                        
                        if has_offers:
                            continue
                        
                        time.sleep(REQUEST_DELAY)
                        
                        last_price_request = client.market_data.get_last_prices(figi=[bond.figi])
                        if last_price_request.last_prices:
                            last_price = last_price_request.last_prices[0].price
                            last_price = (last_price.units + last_price.nano / 1e9) * bond.nominal.units / 100
                            if last_price <= 0:
                                continue
                        else:
                            continue
                        
                        coupons = client.instruments.get_bond_coupons(
                            figi=bond.figi,
                            from_=now,
                            to=max_maturity
                        )
                        
                        coupon_quantity = len(coupons.events)
                        
                        coupon_value_float = 0.0
                        if coupons.events:
                            coupon_value = coupons.events[0].pay_one_bond
                            coupon_value_float = coupon_value.units + coupon_value.nano / 1e9
                        else:
                            continue
                        
                        months_to_maturity = (maturity_date.year - now.year) * 12 + maturity_date.month - now.month

                        days_in_current_month = calendar.monthrange(now.year, now.month)[1]

                        if maturity_date.day < now.day:
                            months_to_maturity -= 1
                            days_left_in_current = days_in_current_month - now.day
                            months_to_maturity += (days_left_in_current + maturity_date.day) / days_in_current_month
                        else:
                            months_to_maturity += (maturity_date.day - now.day) / days_in_current_month
                        
                        aci_value = bond.aci_value.units + bond.aci_value.nano / 1e9
                        nominal = bond.nominal.units
                        annual_yield = (nominal - last_price + coupon_quantity * coupon_value_float) / (BROKER_COMMISSION * (last_price + aci_value)) * TAX_COEFFICIENT / months_to_maturity * 12
                        annual_yield_pct = round(annual_yield * 100, 2)
                        
                        if not check_yield_threshold(months_to_maturity, annual_yield_pct):
                            continue
                        
                        bond_item = Bond(
                            name=bond.name,
                            ticker=bond.ticker,
                            figi=bond.figi,
                            current_price=last_price,
                            nominal=bond.nominal.units,
                            aci=aci_value,
                            maturity_date=maturity_date.strftime('%Y-%m-%d'),
                            coupon_quantity=coupon_quantity,
                            coupon_value=coupon_value_float,
                            annual_yield_pct=annual_yield_pct,
                            months_to_maturity=round(months_to_maturity, 1),
                            credit_rating=format_credit_rating(credit_rating)
                        )
                        found_bonds.append(bond_item)
                        logger.info(f"Found bond: {bond.ticker} - {annual_yield_pct}%")
                        
                        if progress_callback:
                            progress_callback(processed_count, len(found_bonds), total_bonds, False)
                        
                    except AttributeError as e:
                        logger.error(f"Attribute error processing bond {bond.name}: {e}")
                    except RequestError as e:
                        if e.code == StatusCode.RESOURCE_EXHAUSTED:
                            logger.warning("API rate limit exceeded. Waiting 60 seconds...")
                            
                            if progress_callback:
                                progress_callback(processed_count, len(found_bonds), total_bonds, True)
                            
                            if stop_event:
                                if stop_event.wait(60):
                                    logger.info("Search interrupted during rate limit wait")
                                    break
                            else:
                                time.sleep(60)
                        else:
                            logger.error(f"API error processing bond {bond.name}: {e}")
                    except Exception as e:
                        logger.error(f"Unexpected error processing bond {bond.name}: {e}")
    
    found_bonds.sort(key=lambda x: x.annual_yield_pct, reverse=True)
    return found_bonds

