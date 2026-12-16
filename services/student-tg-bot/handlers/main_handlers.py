from pathlib import Path
from typing import final

from httpx import HTTPStatusError, RequestError

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from http_client.auth import (
    check_user_authentication,
    create_user_session,
    delete_user_session,
    get_corporate_id_by_user_id,
    get_user_id_by_telegram,
)
from http_client.education import (
    download_file,
    get_student_name,
    get_task_data,
    get_work_data,
    submit_task,
    upload_file,
)
from keyboards.inline_keyboard import (
    back_to_tasks_menu,
    download_menu,
    get_tasks_menu,
    main_menu,
    profile_menu,
    tasks_menu, back_to_task_description, back_to_task_selection,
)
from service.file_service import document_to_binary


@final
class Upload(StatesGroup):
    waiting_file = State()
    task_id = State()


@final
class Text(StatesGroup):
    login = State()
    password = State()


main_router = Router()


async def start_message(message: Message) -> None:
    await message.answer(text="Бот по загрузке лаб", reply_markup=await main_menu())


@main_router.message(CommandStart())
async def authentication_user(message: Message, state: FSMContext) -> None:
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
    await state.set_state(Text.login)


@main_router.message(Text.login, F.text)
async def handle_login(message: Message, state: FSMContext) -> None:
    login: str | None = message.text
    if login is None:
        await message.answer("Логин не может быть пустым. Введите его заново")
        await state.set_state(Text.login)
        return
    else:
        await state.update_data(login=login)
        await message.answer("Введите ваш пароль")
        await state.set_state(Text.password)


@main_router.callback_query(F.data == "send_file_lesson_menu")
async def send_file_menu(callback: CallbackQuery) -> None:
    telegram_id: int = callback.from_user.id
    await callback.message.edit_text(
        text="Задачи", reply_markup=await tasks_menu(telegram_id)
    )


@main_router.callback_query(F.data == "get_file_lesson_menu")
async def get_file_menu(callback: CallbackQuery) -> None:
    telegram_id: int = callback.from_user.id
    if callback.message.text:
        await callback.message.edit_text(
            text="Задания от преподавателя", reply_markup=await get_tasks_menu(telegram_id)
        )
    else:
        await callback.message.answer(
            text="Задания от преподавателя", reply_markup=await get_tasks_menu(telegram_id)
        )


@main_router.callback_query(F.data == "main_menu")
async def output_main_menu(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        text="Бот для загрузке лаб", reply_markup=await main_menu()
    )


@main_router.message(Text.password, F.text)
async def handle_user_password(message: Message, state: FSMContext) -> None:
    telegram_id: str = str(message.from_user.id)

    user_password: str | None = message.text
    if user_password is None:
        await message.answer("Пароль не должен быть пустым. Введите его заново")
        await state.set_state(Text.password)

    state_data: dict[str, str] = await state.get_data()
    login: str = state_data.get("login")

    try:
        is_authenticated = await check_user_authentication(telegram_id)
        if not is_authenticated:
            resp = await create_user_session(telegram_id, login, user_password)
            if resp.status_code in (201, 409):
                await message.answer("Вы успешно вошли!")
            elif resp.status_code == 401:
                await message.answer("Неверный пароль. Введите его заново")
                await state.set_state(Text.password)
                return
            else:
                await message.answer(
                    "Не удалось войти. Попробуйте позже или начните заново: /start"
                )
                return
    except RequestError:
        await message.answer("Сервис авторизации недоступен. Попробуйте позже.")
        return

    await state.clear()
    await start_message(message)


@main_router.callback_query(F.data == "get_user_profile")
async def get_user_profile(callback: CallbackQuery) -> None:
    telegram_id: int = callback.from_user.id
    user_id = await get_user_id_by_telegram(telegram_id)
    corporate_id = await get_corporate_id_by_user_id(user_id)
    student_name, student_surname, student_last_name = await get_student_name(
        corporate_id,
    )
    user_group: str = corporate_id[1:-2].replace("s", "с")
    await callback.message.edit_text(
        text=f"ФИО: {student_name} {student_surname} {student_last_name}\nВаша группа : {user_group}",
        reply_markup=await profile_menu(),
    )


@main_router.callback_query(F.data.startswith("task_"))
async def handle_task_data(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    task_id: int = int(callback.data.split("_")[-1])
    await state.update_data(task_id=task_id)
    work_id, created_at, starts_at, ends_at = await get_task_data(task_id)
    work_name, work_description, file_id = await get_work_data(work_id)
    await callback.message.edit_text(
        text=f"Выбрано задание: {work_name}\n"
      f"Описание: {work_description}\n"
     f"Начало: {str(starts_at)}\n"
     f"Конец: {str(ends_at)}",
        reply_markup=await download_menu(),
    )


@main_router.callback_query(F.data.startswith("get_task_"))
async def get_handle_task_data(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    task_id: int = int(callback.data.split("_")[-1])
    await state.update_data(task_id=task_id)
    work_id, created_at, starts_at, ends_at = await get_task_data(task_id)
    work_name, work_description, file_id = await get_work_data(work_id)
    await callback.message.edit_text(
        text=f"Выбрано задание: {work_name}(Task={task_id})\n"
             f"Описание: {work_description}\n"
             f"Начало: {starts_at}\n"
             f"Конец: {ends_at}",
    )
    raw_bytes = await download_file(file_id)
    file_obj = BufferedInputFile(file=raw_bytes, filename=work_name + ".docx")
    await callback.message.answer_document(document=file_obj, reply_markup=await back_to_task_selection())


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
    state_data = await state.get_data()
    task_id: int = state_data["task_id"]
    await callback.message.delete()
    await callback.message.answer(
        text="Отправьте файл", reply_markup=await back_to_task_description(task_id)
    )
    await state.set_state(Upload.waiting_file)


@main_router.message(Upload.waiting_file)
async def upload_file_from_user(message: Message, state: FSMContext) -> None:
    telegram_id: int = message.from_user.id
    state_data = await state.get_data()
    task_id: int = state_data["task_id"]
    path = Path(__file__).parent.parent / "tmp"
    path.mkdir(parents=True, exist_ok=True)
    file_path: Path | None = None
    try:
        if not message.document or message.document.mime_type != "application/pdf":
            await message.answer("Неверный формат. Загрузите документ в формате .pdf",
                                 reply_markup=await back_to_task_description(task_id))
            return
        user_id = await get_user_id_by_telegram(telegram_id)
        corporate_id = await get_corporate_id_by_user_id(user_id)
        file = await message.bot.get_file(message.document.file_id)
        file_path = path / file.file_unique_id
        await message.bot.download_file(file.file_path, destination=file_path)
        binary_data = await document_to_binary(file_path)
        file_id = await upload_file(
            binary_data,
            filename=message.document.file_name or "upload",
            content_type=message.document.mime_type or "application/octet-stream",
        )
        await submit_task(task_id, corporate_id, file_id, submitted_by_user_id=user_id)
    except HTTPStatusError as exc:
        if exc.response.status_code == 409:
            await message.answer("Задание уже сдано")
            await start_message(message)
        else:
            await message.answer("Не удалось сдать задание. Попробуйте ещё раз", reply_markup=await back_to_task_description(task_id))
        return
    except RequestError:
        await message.answer("Сервис недоступен")
        return
    finally:
        if file_path is not None:
            file_path.unlink(missing_ok=True)
    await state.clear()
    await message.answer("Файл загружен")
    await start_message(message)
