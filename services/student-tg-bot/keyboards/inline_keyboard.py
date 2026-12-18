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


async def tasks_menu(telegram_id: int) -> InlineKeyboardMarkup:
    from http_client.auth import get_corporate_id_by_user_id, get_user_id_by_telegram
    from http_client.education import get_group_id_by_corporate, get_tasks_by_group_id

    ikb = InlineKeyboardBuilder()
    user_id: str = await get_user_id_by_telegram(telegram_id)
    corporate_id = await get_corporate_id_by_user_id(user_id)
    group_id: int = await get_group_id_by_corporate(corporate_id)
    tasks = await get_tasks_by_group_id(group_id)
    for task in tasks:
        ikb.add(
            InlineKeyboardButton(
                text=f"{task['work_name']}",
                callback_data=f"task_{task['id']}",
            )
        )

    ikb.add(InlineKeyboardButton(text="Назад", callback_data="main_menu"))
    ikb.adjust(1)
    return ikb.as_markup()


async def get_tasks_menu(telegram_id: int) -> InlineKeyboardMarkup:
    from http_client.auth import get_corporate_id_by_user_id, get_user_id_by_telegram
    from http_client.education import get_group_id_by_corporate, get_tasks_by_group_id

    ikb = InlineKeyboardBuilder()
    user_id: str = await get_user_id_by_telegram(telegram_id)
    corporate_id = await get_corporate_id_by_user_id(user_id)
    group_id: int = await get_group_id_by_corporate(corporate_id)
    tasks = await get_tasks_by_group_id(group_id)
    for task in tasks:
        ikb.add(
            InlineKeyboardButton(
                text=f"{task['work_name']}",
                callback_data=f"get_task_{task['id']}",
            )
        )

    ikb.add(InlineKeyboardButton(text="Назад", callback_data="main_menu"))
    ikb.adjust(1)
    return ikb.as_markup()


async def download_menu() -> InlineKeyboardMarkup:
    ikb = InlineKeyboardBuilder()
    ikb.add(InlineKeyboardButton(text="Загрузить работу", callback_data="get_file"))
    ikb.add(InlineKeyboardButton(text="Отмена", callback_data="send_file_lesson_menu"))
    ikb.adjust(1)

    return ikb.as_markup()


async def back_to_tasks_menu() -> InlineKeyboardMarkup:
    ikb = InlineKeyboardBuilder()
    ikb.add(
        InlineKeyboardButton(
            text="К выбору заданий", callback_data="send_file_lesson_menu"
        )
    )
    return ikb.as_markup()


async def back_to_task_description(task_id: int) -> InlineKeyboardMarkup:
    ikb = InlineKeyboardBuilder()
    ikb.add(
        InlineKeyboardButton(
            text="К описанию задания", callback_data=f"task_{task_id}"
        )
    )
    return ikb.as_markup()


async def back_to_task_selection() -> InlineKeyboardMarkup:
    ikb = InlineKeyboardBuilder()
    ikb.add(
        InlineKeyboardButton(
            text="К выбору заданий", callback_data="get_file_lesson_menu"
        )
    )
    return ikb.as_markup()