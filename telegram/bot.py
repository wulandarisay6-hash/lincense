import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from sqlalchemy import select
from backend.app.config import settings
from backend.app.database.session import AsyncSessionLocal
from backend.app.models.user import User
from backend.app.services import auth_service, device_service

# Setup Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BANNER = """
╔══════════════════════════════════════════╗
║       NEXUS CONTROL ULTIMATE             ║
║       Version: 1.0.0                     ║
║       Backend: Connected                 ║
║       Database: Connected                ║
║       Telegram: Connected                ║
║       WebSocket: Ready                   ║
║       Device Management: Active          ║
╚══════════════════════════════════════════╝
"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    msg = (
        f"`{BANNER}`\n"
        f"Selamat datang, *{user.first_name}*!\n\n"
        "Gunakan perintah berikut:\n"
        "🔹 /link `<email>` `<password>` - Tautkan akun NEXUS\n"
        "🔹 /devices - Lihat daftar perangkat\n"
        "🔹 /pair - Buat pairing code baru\n"
        "🔹 /help - Bantuan"
    )
    await update.message.reply_text(msg, parse_mode='Markdown')

async def link_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) != 2:
        await update.message.reply_text("⚠️ Format salah. Gunakan: `/link <email> <password>`", parse_mode='Markdown')
        return
    
    email, password = context.args
    chat_id = update.effective_chat.id

    async with AsyncSessionLocal() as db:
        user = await auth_service.authenticate(db, email, password)
        if not user:
            await update.message.reply_text("❌ Login gagal. Periksa email dan password.")
            return
        
        user.telegram_chat_id = chat_id
        await db.commit()
        await update.message.reply_text(f"✅ Akun Telegram berhasil ditautkan ke NEXUS.\nUser: *{user.username}*", parse_mode='Markdown')

async def list_devices(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.telegram_chat_id == chat_id))
        user = result.scalar_one_or_none()
        
        if not user:
            await update.message.reply_text("⚠️ Akun belum ditautkan. Gunakan `/link <email> <password>`", parse_mode='Markdown')
            return
        
        devices = await device_service.list_devices(db, user.id)
        if not devices:
            await update.message.reply_text("📭 Belum ada perangkat yang terhubung.")
            return
        
        msg = "📱 *Daftar Perangkat:*\n\n"
        for d in devices:
            status = "🟢 Online" if d.is_online else "🔴 Offline"
            msg += f"▪️ *{d.name}* ({d.model or 'Unknown'})\n   Status: {status}\n   ID: `{d.id}`\n\n"
        await update.message.reply_text(msg, parse_mode='Markdown')

async def pair_device(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.telegram_chat_id == chat_id))
        user = result.scalar_one_or_none()
        
        if not user:
            await update.message.reply_text("⚠️ Akun belum ditautkan. Gunakan `/link <email> <password>`", parse_mode='Markdown')
            return
        
        pc = await device_service.create_pairing_code(db, user.id)
        await db.commit()
        await update.message.reply_text(
            f"🔑 *Pairing Code:* `{pc.code}`\n\n"
            "Masukkan kode ini ke aplikasi Android NEXUS Anda.\n"
            f"Berlaku hingga: {pc.expires_at.strftime('%H:%M:%S')}",
            parse_mode='Markdown'
        )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "🤖 *NEXUS Bot Commands*\n\n"
        "/start - Tampilkan banner & status\n"
        "/link `<email> <password>` - Tautkan akun NEXUS\n"
        "/devices - Lihat daftar perangkat\n"
        "/pair - Buat pairing code baru\n"
        "/help - Bantuan ini\n"
    )
    await update.message.reply_text(help_text, parse_mode='Markdown')

def main():
    if not settings.TELEGRAM_BOT_TOKEN:
        print("❌ ERROR: TELEGRAM_BOT_TOKEN belum diisi di file .env")
        return

    logger.info("Memulai NEXUS Telegram Bot...")
    app = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("link", link_account))
    app.add_handler(CommandHandler("devices", list_devices))
    app.add_handler(CommandHandler("pair", pair_device))
    app.add_handler(CommandHandler("help", help_command))

    logger.info("Bot berjalan. Tekan CTRL+C untuk berhenti.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
