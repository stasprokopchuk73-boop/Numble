from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router()

HELP = (
    "Привіт! Я допоможу створювати події в календарі.\n\n"
    "Скоро ти зможеш писати мені вільним текстом, наприклад:\n"
    "«міт з Олею про бюджет завтра о 15:00, ola@gmail.com, зроби Meet»\n\n"
    "Команди:\n/help — ця підказка\n/whoami — твій Telegram ID"
)


@router.message(Command("start", "help"))
async def cmd_help(message: Message) -> None:
    await message.answer(HELP)


@router.message(Command("whoami"))
async def cmd_whoami(message: Message) -> None:
    await message.answer(f"Твій Telegram ID: {message.from_user.id}")
