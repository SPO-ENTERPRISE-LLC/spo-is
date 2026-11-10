import asyncio
import re
from typing import Any, final
from uuid import UUID

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from http_client.auth import (
    check_user_authentication,
    check_user_profile,
    create_user,
    create_user_session,
    delete_user_session,
    get_user_id_by_telegram, get_corporate_id,
)
from http_client.education import (
    get_groups,
    get_student_name,
    get_task_data,
    get_work_data,
    get_works_by_subject_id,
    init_student,
    upload_file, get_group_id_by_corporate, get_tasks_by_group_id,
)
from keyboards.inline_keyboard import (
    download_menu,
    item_menu,
    main_menu,
    profile_menu,
    tasks_menu,
)

EDUCATION_URL = "http://127.0.0.1:8000"


@final
class Upload(StatesGroup):
    """http://127.0.0.1:8001
    FSM states for receiving file uploads from the user
    """

    waiting_subject_id = State()
    waiting_task_id = State()
    waiting_user_id = State()
    waiting_file = State()


@final
class Text(StatesGroup):
    """
    FSM states for creating a Student entity (group + ID)
    """

    corporate_id = State()
    password = State()


main_router = Router()


async def start_message(message: Message) -> None:
    """
    Handle the start message and show the main menu
    """
    await message.answer(text="Бот по загрузке лаб", reply_markup=await main_menu())


@main_router.message(CommandStart())
async def authentication_user(message: Message, state: FSMContext) -> None:
    """
    Handle the /start command and check user authentication

    :param message: incoming message from telegram by /start
    :return: None
    """
    telegram_id: str = str(message.from_user.id)

    is_authorized = await check_user_authentication(telegram_id)
    if is_authorized:
        await message.answer("Вы уже авторизованы!")
        await start_message(message)
        return
    await message.answer(
        "Введите ваш логин. Он должен быть в следующем формате : для 52-го студента группы 09с34 это p09s3452"
    )
    print(f"Статус авторизации для {telegram_id} : {is_authorized}")  # Полезный лог
    await state.set_state(Text.corporate_id)


@main_router.message(Text.corporate_id, F.text)
async def handle_corporate_id(message: Message, state: FSMContext) -> None:
    """
    Validate the selected login and advance the user to the corporate ID step.


    :param callback:
    :param state:
    :return: None
    """
    corporate_id: str | None = message.text
    if corporate_id is None:
        await message.answer("Логин не может быть пустым. Введите его заново")
        await state.set_state(Text.corporate_id)
    reg: str = r"p\d\ds\d\d\d\d"
    groups: list[dict[str, Any]] = await get_groups()
    user_group: str = corporate_id[1:-2].replace("s", "c")
    if not re.match(reg, corporate_id) or all(
        user_group not in group["name"] for group in groups
    ):
        await message.answer("Логин неверный. Введите его заново")
        await state.set_state(Text.corporate_id)
    else:
        await state.update_data(corporate_id=corporate_id)
        await message.answer("Введите ваш пароль")
        await state.set_state(Text.password)


# TODO:
@main_router.callback_query(F.data == "send_file_lesson_menu")
async def send_file_menu(callback: CallbackQuery) -> None:
    telegram_id: int = callback.message.from_user.id
    user_id: UUID = await get_user_id_by_telegram(telegram_id)
    corporate_id = await get_corporate_id(user_id)
    group_id: int = await get_group_id_by_corporate(corporate_id)
    tasks = await get_tasks_by_group_id(group_id)
    await callback.message.edit_text(text="Задачи", reply_markup=await tasks_menu(tasks)) # TODO: на этом остановился.
    # надо все удалить, пересоздать пользователя, сессию,
    # создать пользователя в БД и все протестировать


# TODO:
@main_router.callback_query(F.data == "get_file_lesson_menu")
async def get_file_menu(callback: CallbackQuery, state: FSMContext) -> None:
    telegram_id: int = callback.message.from_user.id
    user_id: UUID = await get_user_id_by_telegram(telegram_id)
    corporate_id = await get_corporate_id(user_id)
    group_id: int = await get_group_id_by_corporate(corporate_id)
    tasks = await get_tasks_by_group_id(group_id)
    await callback.message.edit_text(text="Задания от преподавателя", reply_markup=await tasks_menu(tasks)) # Другая клава


@main_router.callback_query(F.data == "main_menu")
async def output_main_menu(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        text="Бот по загрузке лаб", reply_markup=await main_menu()
    )


@main_router.message(Text.waiting_user_password, F.text)
async def edit_user_password(message: Message, state: FSMContext) -> None:
    """
    Receive the corporate id, register the user and route to the main menu.

    :return: None
    """

    telegram_id: str = str(message.from_user.id)

    print("функция ожидания ввода id от пользователя")

    user_password: str = message.text
    if user_password is None:
        await message.answer("Пароль не должен быть пустым. Введите его заново")
        await state.set_state(Text.waiting_user_password)

    state_data: dict[str, str] = await state.get_data()
    user_login: str = state_data.get("waiting_user_login")

    is_authenticated = await check_user_authentication(telegram_id)
    if is_authenticated == False:
        # NOTE: возможно пригодится сохранять сессию в State()
        print(telegram_id, user_login, user_password)
        # NOTE: пользователь должен инициализироваться один раз(для тестирования)

        await create_user(
            telegram_id, corporate_id, user_password
        )  # NOTE: потом убрать
        await init_student(corporate_id)

        await create_user_session(telegram_id, corporate_id, user_password)
        await message.answer("Вы вошли в аккаунт!")
        await start_message(message)
    else:
        await start_message(message)

    await state.clear()


# Not implemented
@main_router.callback_query(F.data == "get_user_profile")
async def get_user_profile(callback: CallbackQuery) -> None:
    """
    Output user's profile(id and group)

    :return: None
    :note: Calls check_user_profile(), which returns Student.id and Student group name.
    """
    corporate_id: int = callback.from_user.id
    user_login: str | None = await check_user_profile(str(corporate_id))
    student_name, student_surname, student_last_name = await get_student_name(
        corporate_id,
    )
    if user_login is None:
        await callback.message.answer(text="Логин неверный!")
        return
    else:
        user_group: str = user_login[1:-2].replace("s", "с")
        await callback.message.edit_text(
            text=f"ФИО: {student_name} {student_surname} {student_last_name}\nВаша группа : {user_group}",
            reply_markup=await profile_menu(),
        )


# Education
@main_router.callback_query(F.data.startswith("subject_"))
async def get_subject_tasks(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    subject_id: int = int(callback.data.split("_")[-1])
    user_telegram_id: int = callback.from_user.id

    tasks: list[dict[str, Any]] = await get_tasks_by_subject_id(
        subject_id, user_telegram_id
    )

    await state.update_data(waiting_subject_id=subject_id)

    await callback.message.edit_text(
        text="Список работ", reply_markup=await tasks_menu(tasks)
    )


# Education
@main_router.callback_query(F.data.startswith("task_"))
async def get_tasks_data(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    state_data: dict[str, int] = await state.get_data()
    subject_id: int = state_data.get("waiting_subject_id")
    task_id: int = int(callback.data.split("_")[-1])
    user_telegram_id: int = callback.from_user.id
    task_description, task_starts_at, task_ends_at = zip(
        await get_task_data_by_task_id(task_id, subject_id, user_telegram_id)
    )

    await callback.message.edit_text(
        text=f"Описание: {task_description}\n"
        f"Начало: {task_starts_at}\n"
        f"Конец: {task_ends_at}",
        reply_markup=await download_menu(subject_id),
    )

    await state.update_data(waiting_task_id=task_id)
    await state.update_data(waiting_user_id=user_telegram_id)


@main_router.callback_query(F.data == "sign_out")
async def sign_out_handler(callback: CallbackQuery) -> None:
    await callback.answer()
    telegram_id: str = str(callback.from_user.id)
    await delete_user_session(telegram_id)

    await callback.message.edit_text(
        text="Вы вышли из аккаунта.\nДля входа используйте /start"
    )


@main_router.callback_query(F.data == "get_file")
async def cmd_upload(callback: CallbackQuery, state: FSMContext) -> None:
    """
    Prompt the user to send a file and enter the file-upload FSM state.

    :return: None
    """

    await callback.message.delete()
    await callback.message.answer(text="Отправьте файл")
    await state.set_state(Upload.waiting_file)


@main_router.message(Upload.waiting_file, F.document)
async def upload_file_from_user(message: Message, state: FSMContext) -> None:
    """
    Receive a file from the user and persist it via ``add_work``


    :return: None
    :note: Calls add_work(), that converts document into binary form and insert it into the database.

    """
    file = await message.bot.get_file(message.document.file_id)
    # await message.bot.download_file(file.file_path, destination=file_path)

    file_id: int = await upload_file(file)
    # TODO: пересмотреть при тестировании
    await asyncio.sleep(3)

    await message.answer("Файл загружен")
    await start_message(message)
