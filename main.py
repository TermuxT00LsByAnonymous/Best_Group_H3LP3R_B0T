import os
import logging
from aiogram import Bot, Dispatcher, types, executor
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ChatType
from aiogram.contrib.fsm_storage.memory import MemoryStorage

# Configure logging
logging.basicConfig(level=logging.INFO)

# Initialize bot and dispatcher
BOT_TOKEN = os.getenv("BOT_TOKEN", "7695746024:AAHDNILCdjdZxqgMl1gusAZndcnw--a_EQw")
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)

# Owner IDs
OWNER_IDS = [7851997598, 7788135096, 7383542259]
FORCE_JOIN_CHANNEL = "@TERMUXTOOLSHUB"
PREMIUM_CHANNEL = "https://t.me/+9Gv0_xP2XvMxYjI0"

# Inline keyboards
def get_start_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("➕ Add me to group", url=f"https://t.me/{bot.get_me().username}?startgroup=true"),
        InlineKeyboardButton("📢 Channel", url="https://t.me/EshaLinsk1"),
        InlineKeyboardButton("💎 Buy Premium", url=PREMIUM_CHANNEL),
        InlineKeyboardButton("🌐 Languages", callback_data="languages")
    )
    return keyboard

def get_language_keyboard():
    keyboard = InlineKeyboardMarkup(row_width=3)
    keyboard.add(
        InlineKeyboardButton("🇺🇸 English", callback_data="lang_en"),
        InlineKeyboardButton("🇮🇳 Hindi", callback_data="lang_hi"),
        InlineKeyboardButton("🇵🇰 Urdu", callback_data="lang_ur"),
        InlineKeyboardButton("🇹🇷 Turkish", callback_data="lang_tr"),
        InlineKeyboardButton("🇷🇺 Russian", callback_data="lang_ru"),
        InlineKeyboardButton("🔙 Back", callback_data="back_to_start")
    )
    return keyboard

# Start command
@dp.message_handler(commands=['start', 'help'], chat_type=ChatType.PRIVATE)
async def send_welcome(message: types.Message):
    await message.reply(
        f"🤖 Welcome to Smart Group CleanerBot!\n\n"
        f"• 🗑️ Auto message delete\n"
        f"• 🚫 Advanced link protection\n"
        f"• 👑 Admin safe mode\n"
        f"• 🔒 Password protection system\n\n"
        f"Add me to your group and use /setup to configure!",
        reply_markup=get_start_keyboard()
    )

# MyID command
@dp.message_handler(commands=['myid'])
async def show_my_id(message: types.Message):
    user = message.from_user
    await message.reply(
        f"📋 Your Profile Info:\n\n"
        f"• 👤 Name: {user.first_name} {user.last_name or ''}\n"
        f"• 🆔 ID: {user.id}\n"
        f"• 🌐 Language: {user.language_code or 'Not set'}\n"
        f"• 📝 Username: @{user.username or 'None'}"
    )

# Buy Premium command
@dp.message_handler(commands=['buypremium'])
async def buy_premium(message: types.Message):
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton("💎 Buy Premium Now", url=PREMIUM_CHANNEL))
    
    await message.reply(
        "💎 Get Premium Features:\n\n"
        "• Unlimited auto-delete\n"
        "• Priority support\n"
        "• Advanced protection\n"
        "• Custom commands\n\n"
        "Click below to join premium channel:",
        reply_markup=keyboard
    )

# Setup command for groups
@dp.message_handler(commands=['setup'], chat_type=[ChatType.GROUP, ChatType.SUPERGROUP])
async def setup_group(message: types.Message):
    # Check if user is admin
    if not await is_admin(message):
        return await message.reply("❌ Only admins can setup the bot!")
    
    # Force join check
    if not await check_force_join(message.from_user.id):
        keyboard = InlineKeyboardMarkup()
        keyboard.add(InlineKeyboardButton("📢 Join Channel", url=f"https://t.me/{FORCE_JOIN_CHANNEL}"))
        keyboard.add(InlineKeyboardButton("✅ I've Joined", callback_data="check_join"))
        
        return await message.reply(
            "📢 Please join our channel first to use this bot!\n\n"
            f"Join: {FORCE_JOIN_CHANNEL}",
            reply_markup=keyboard
        )
    
    await message.reply(
        "✅ Bot setup completed!\n\n"
        "Available commands:\n"
        "• /myid - Show your info\n"
        "• /buypremium - Buy premium\n"
        "• /setup - Configure bot\n\n"
        "Use these commands in your group!",
        reply_markup=get_start_keyboard()
    )

# Callback query handler
@dp.callback_query_handler(lambda c: True)
async def handle_callback(callback_query: types.CallbackQuery):
    data = callback_query.data
    
    if data == "languages":
        await callback_query.message.edit_text(
            "🌐 Select Language:",
            reply_markup=get_language_keyboard()
        )
    elif data == "back_to_start":
        await callback_query.message.edit_text(
            "🤖 Welcome to Smart Group CleanerBot!",
            reply_markup=get_start_keyboard()
        )
    elif data.startswith("lang_"):
        await callback_query.answer(f"Language set to {data[5:].upper()}!")
    elif data == "check_join":
        if await check_force_join(callback_query.from_user.id):
            await callback_query.message.edit_text("✅ Thanks for joining! Now use /setup again.")
        else:
            await callback_query.answer("❌ You haven't joined the channel yet!", show_alert=True)

# Helper functions
async def is_admin(message: types.Message):
    member = await bot.get_chat_member(message.chat.id, message.from_user.id)
    return member.is_chat_admin()

async def check_force_join(user_id):
    try:
        member = await bot.get_chat_member(FORCE_JOIN_CHANNEL, user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)