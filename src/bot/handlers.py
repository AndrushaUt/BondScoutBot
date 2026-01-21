import logging
import asyncio
import os
import time
import tempfile
import threading
from datetime import datetime

from aiogram import Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, FSInputFile
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

from src.models.bond import Bond
from src.services.bonds_finder import find_bonds
from src.services.user_tokens import UserTokenManager
from src.core.config import Config

logger = logging.getLogger(__name__)

token_manager = UserTokenManager(storage_file=Config.USER_TOKENS_FILE, encryption_enabled=True)


def format_bond_message(bond: Bond) -> str:
    message = f"📊 *{bond.ticker}*\n"
    message += f"_{bond.name}_\n\n"
    message += f"💰 Yield: *{bond.annual_yield_pct}%* per annum\n"
    message += f"📅 Maturity: {bond.maturity_date} ({bond.months_to_maturity} months)\n"
    message += f"💵 Price: {bond.current_price:.2f} ₽ ({bond.price_percent_of_nominal}% of nominal)\n"
    message += f"🎫 Nominal: {bond.nominal} ₽\n"
    message += f"💸 ACI: {bond.aci:.2f} ₽\n"
    message += f"🔢 Coupons: {bond.coupon_quantity} × {bond.coupon_value:.2f} ₽\n"
    message += f"⭐ Rating: {bond.credit_rating}\n"
    message += f"🔑 FIGI: `{bond.figi}`\n"
    return message


def create_excel_file(bonds: list[Bond]) -> str:
    """Create Excel file with bonds data.
    Formats headers, applies styling, auto-adjusts column widths.
    Returns path to temporary file that should be deleted after use.
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "Bonds"
    
    headers = [
        "№", "Ticker", "Name", "Yield, %", "Maturity", 
        "Months to maturity", "Price, ₽", "% of nominal", 
        "Nominal, ₽", "ACI, ₽", "Coupons", "Coupon, ₽", 
        "Total coupons, ₽", "Rating", "FIGI"
    ]
    
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    header_alignment = Alignment(horizontal="center", vertical="center")
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_alignment
    
    for row_num, bond in enumerate(bonds, 2):
        row_data = bond.to_excel_row(row_num - 1)
        for col_num, value in enumerate(row_data, 1):
            ws.cell(row=row_num, column=col_num, value=value)
    
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except Exception:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    temp_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.xlsx', delete=False)
    wb.save(temp_file.name)
    temp_file.close()
    
    return temp_file.name


def register_handlers(dp: Dispatcher) -> None:
    
    @dp.message(Command("start"))
    async def cmd_start(message: Message) -> None:
        user_id = message.from_user.id
        has_token = token_manager.has_token(user_id)
        
        welcome_message = (
            "Hello! I'm a bot for searching bonds via Tinkoff Invest API.\n\n"
            "*Available commands:*\n"
            "/settoken - set Tinkoff Invest API token\n"
            "/find - find suitable bonds\n"
            "/deletetoken - delete your token\n"
            "/help - show help\n\n"
        )
        
        if has_token:
            welcome_message += "Your token is set, you can use /find"
        else:
            welcome_message += (
                "*First set your token*\n"
                "Use /settoken command\n\n"
                "How to get token:\n"
                "1. Open Tinkoff Investments app\n"
                "2. Settings → Trading settings\n"
                "3. Create token with read permissions"
            )
        
        await message.answer(welcome_message, parse_mode='Markdown')

    @dp.message(Command("help"))
    async def cmd_help(message: Message) -> None:
        help_text = (
            "*Commands:*\n"
            "/start - start bot\n"
            "/settoken - set Tinkoff API token\n"
            "/find - find suitable bonds\n"
            "/deletetoken - delete your token\n"
            "/help - show this help\n\n"
            "*Bond selection criteria:*\n"
            "• Maturity: 1-2 years\n"
            "• Currency: RUB only\n"
            "• Coupon: fixed only\n"
            "• No amortization & call options\n"
            "• Min yield (depends on maturity):\n"
            "  - up to 1y: 16.1%\n"
            "  - 1-1.25y: 15.65%\n"
            "  - 1.25-1.5y: 15.23%\n"
            "  - 1.5y+: 15.0%\n\n"
            "*Yield calculation:*\n"
            "Broker commission 0.3% and tax 13% included\n\n"
            "*Security:*\n"
            "Token stored locally, read-only access"
        )
        await message.answer(help_text, parse_mode='Markdown')

    @dp.message(Command("settoken"))
    async def cmd_set_token(message: Message) -> None:
        user_id = message.from_user.id
        
        try:
            await message.delete()
        except Exception:
            pass
        
        parts = message.text.split(maxsplit=1)
        
        if len(parts) < 2:
            await message.answer(
                "*How to set token:*\n\n"
                "Send command: `/settoken your_token_here`\n\n"
                "Get token from Tinkoff app:\n"
                "Settings → Trading settings → API tokens\n\n"
                "Note: message will be auto-deleted for security",
                parse_mode='Markdown'
            )
            return
        
        token = parts[1].strip()
        
        if len(token) < 20:
            await message.answer("Token too short", parse_mode='Markdown')
            return
        
        if token_manager.set_token(user_id, token):
            logger.info(f"Token set for user {user_id}")
            await message.answer(
                "*Token saved*\n\nUse /find to search bonds",
                parse_mode='Markdown'
            )
        else:
            await message.answer("Error saving token", parse_mode='Markdown')

    @dp.message(Command("deletetoken"))
    async def cmd_delete_token(message: Message) -> None:
        user_id = message.from_user.id
        
        if not token_manager.has_token(user_id):
            await message.answer("No saved token")
            return
        
        if token_manager.delete_token(user_id):
            logger.info(f"Token deleted for user {user_id}")
            await message.answer("Token deleted")
        else:
            await message.answer("Error deleting token")

    @dp.message(Command("find"))
    async def cmd_find_bonds(message: Message) -> None:
        """Search bonds using user's Tinkoff token.
        Shows progress updates, sends top-10 results and Excel file with all bonds.
        """
        user_id = message.from_user.id
        
        if not token_manager.has_token(user_id):
            await message.answer(
                "Token not set. Use /settoken first",
                parse_mode='Markdown'
            )
            return
        
        user_token = token_manager.get_token(user_id)
        
        status_message = await message.answer("Searching bonds...")
        
        last_update_time = [0]
        main_loop = asyncio.get_running_loop()
        
        async def update_status(text: str) -> None:
            try:
                await status_message.edit_text(text)
            except Exception:
                pass
        
        def progress_callback(processed: int, found: int, total: int, waiting: bool) -> None:
            current_time = time.time()
            
            if waiting or (current_time - last_update_time[0] > 3):
                last_update_time[0] = current_time
                
                status_text = f"Searching...\n\n"
                status_text += f"Processed: {processed}/{total}\n"
                status_text += f"Found: {found}"
                
                try:
                    asyncio.run_coroutine_threadsafe(
                        update_status(status_text),
                        main_loop
                    )
                except Exception as e:
                    logger.error(f"Error updating progress: {e}")
        
        # Create stop event for graceful interruption
        stop_event = threading.Event()
        
        try:
            loop = asyncio.get_running_loop()
            find_task = loop.run_in_executor(None, find_bonds, user_token, progress_callback, stop_event)
            bonds = await find_task
            
            try:
                await status_message.delete()
            except Exception:
                pass
            
            if not bonds:
                await message.answer("No suitable bonds found")
                return
            
            await message.answer(f"Found {len(bonds)} bonds\nTop 10 by yield:")
            
            for i, bond in enumerate(bonds[:10], 1):
                bond_message = f"*{i}.* {format_bond_message(bond)}"
                await message.answer(bond_message, parse_mode='Markdown')
            
            if len(bonds) > 10:
                await message.answer(f"Showing top 10 of {len(bonds)} bonds")
            
            try:
                excel_file_path = create_excel_file(bonds)
                file_name = f"bonds_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                document = FSInputFile(excel_file_path, filename=file_name)
                await message.answer_document(
                    document=document,
                    caption=f"All {len(bonds)} bonds"
                )
                os.unlink(excel_file_path)
            except Exception as e:
                logger.error(f"Excel error: {e}")
                await message.answer("Failed to create Excel file")
        
        except asyncio.CancelledError:
            logger.info(f"Bond search cancelled for user {user_id}")
            stop_event.set()
            try:
                await status_message.edit_text("Search cancelled (bot restarting)")
            except Exception:
                pass

            await asyncio.sleep(1)
            raise
                
        except Exception as e:
            logger.error(f"Bond search failed for user {user_id}: {e}")
            error_str = str(e).lower()
            if 'unauthenticated' in error_str or 'unauthorized' in error_str or 'token' in error_str:
                await message.answer("Token invalid or expired\nUse /deletetoken and set new token")
            else:
                await message.answer(f"Error: {str(e)}")

