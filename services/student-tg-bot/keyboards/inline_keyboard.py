from aiogram.utils.keyboard import (
    InlineKeyboardBuilder,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)


async def main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Профиль", callback_data="get_user_profile")],
            [
                InlineKeyboardButton(
                    text="Отправить файл", callback_data="send_file_lesson_menu"
                )
            ],
            [
                InlineKeyboardButton(
                    text="Загрузить файл задания от преподавателя",
                    callback_data="get_file_lesson_menu",
                )
            ],
            [InlineKeyboardButton(text="Выйти из аккаунта", callback_data="sign_out")],
        ]
    )


async def profile_menu() -> InlineKeyboardMarkup:
    ikb = InlineKeyboardBuilder()
    ikb.add(InlineKeyboardButton(text="Назад", callback_data="main_menu"))
    ikb.adjust(1)
    return ikb.as_markup()


async def profile_menu() -> InlineKeyboardMarkup:
    ikb = InlineKeyboardBuilder()
    ikb.add(InlineKeyboardButton(text="Назад", callback_data="main_menu"))
    ikb.adjust(1)
    return ikb.as_markup()


async def tasks_menu(tasks: list[dict[str, Any]]) -> InlineKeyboardMarkup:
    ikb = InlineKeyboardBuilder()
    for task in tasks:
        ikb.add(
            InlineKeyboardButton(
                text=f"Task id={task['id']}",
                callback_data=f"task_{task['id']}",
            )
        )

    ikb.add(InlineKeyboardButton(text="Назад", callback_data="main_menu"))
    ikb.adjust(1)
    return ikb.as_markup()

async def download_menu(task_id: int) -> InlineKeyboardMarkup:
    ikb = InlineKeyboardBuilder()
    ikb.add(InlineKeyboardButton(text="Загрузить работу", callback_data="get_file"))
    ikb.add(InlineKeyboardButton(text="Отмена", callback_data="send_file_lesson_menu"))
    ikb.adjust(1)

    return ikb.as_markup()
