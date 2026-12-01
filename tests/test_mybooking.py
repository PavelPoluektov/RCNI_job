import pytest
import time
from datetime import datetime, timedelta
from playwright.sync_api import Page, expect


# Вычисляем значения один раз перед тестом
now = datetime.now()
data = now.date().strftime('%Y-%m-%d')
@pytest.mark.parametrize("room, cnt, name, email, data, time_start, time_stop", [
    pytest.param("small", "4", "Иван", "jon@com.ru", data, (now + timedelta(hours=1)).strftime("%H:%M"), (now + timedelta(hours=1) + timedelta(minutes=30)).strftime("%H:%M"), id="positive"),
    pytest.param("medium", "10", "Иван", "jon@com.ru", data, (now + timedelta(hours=1)).strftime("%H:%M"), (now + timedelta(hours=2)).strftime("%H:%M"), id="positive"),
    pytest.param("large", "20", "Иван", "jon@com.ru", data, (now + timedelta(hours=1)).strftime("%H:%M"), (now + timedelta(hours=5)).strftime("%H:%M"), id="positive"),
])
def test_successful_booking(page: Page, base_url: str, room, cnt, name, email, data, time_start, time_stop):
    response = page.goto(base_url, wait_until="networkidle", timeout=60000)
    assert response is not None and response.ok, "Demo page did not load successfully"
    expect(page.get_by_role("button", name="Забронировать")).to_be_visible()
    # заполнение поля комната
    page.get_by_label("Переговорная * Выберите комнату Малая · до 4 человек Средняя · до 10").select_option(room)
    expect(page.get_by_label("Переговорная * Выберите комнату Малая · до 4 человек Средняя · до 10")).to_have_value(room)
    # заполнение поля дата
    page.locator("#date").fill(data)
    expect(page.locator("#date")).to_have_value(data)
    # время начала бронирования
    page.locator("#start-time").fill(time_start)
    expect(page.locator("#start-time")).to_have_value(time_start)
    # время конеца брони
    page.locator("#end-time").fill(time_stop)
    expect(page.locator("#end-time")).to_have_value(time_stop)
    # количество участников
    page.locator("#participants").fill(cnt)
    expect(page.locator("#participants")).to_have_value(cnt)
    # имя
    page.locator("#name").fill(name)
    expect(page.locator("#name")).to_have_value(name)
    # почта
    page.locator("#email").fill(email)
    expect(page.locator("#email")).to_have_value(email)
    # проверка на бронирование
    page.get_by_role("button", name="Забронировать").click()
    match room:
        case "small":
            expect(page.get_by_text("Бронирование создано.Малая,")).to_be_visible()
            #assert page.get_by_text("Бронирование создано.Малая,"), "НЕ Создана Малая комната"
        case "medium":
            expect(page.get_by_text("Бронирование создано.Средняя,")).to_be_visible()
            #assert page.get_by_text("Бронирование создано.Средняя,"), "НЕ Создана Средняя комната"
        case "large":
            expect(page.get_by_text("Бронирование создано.Большая,")).to_be_visible()
            #assert page.get_by_text("Бронирование создано.Большая,"), "НЕ Создана Большая комната"

    time.sleep(10)


@pytest.mark.parametrize("room, cnt, name, email, data, time_start, time_stop", [
    pytest.param("large", "20", "Иван", "jon@com.ru", data, (now + timedelta(hours=2)).strftime("%H:%M"),  (now + timedelta(hours=1)).strftime("%H:%M"), id="negative"),
])
def test_successful_notbooking(page: Page, base_url: str, room, cnt, name, email, data, time_start, time_stop):
    """ Не происходит бронирования если время конца бронирования меньше времени начала"""

    # Открытие страницы
    response = page.goto(base_url, wait_until="networkidle", timeout=60000)
    assert response is not None and response.ok, "Demo page did not load successfully"

    # Проверка кнопки забронировать
    btn = page.get_by_role("button", name="Забронировать")
    expect(btn).to_be_visible()

    # Заполнение поля комната
    room_label = "Переговорная * Выберите комнату Малая · до 4 человек Средняя · до 10"
    page.get_by_label(room_label).select_option(room)
    expect(page.get_by_label(room_label)).to_have_value(room)

    # Заполнение поля дата
    date_field = page.locator("#date")
    date_field.fill(data)
    expect(date_field).to_have_value(data)

    # Время начала бронирования
    start_time_field = page.locator("#start-time")
    start_time_field.fill(time_start)
    expect(start_time_field).to_have_value(time_start)

    # Время конца бронирования
    end_time_field = page.locator("#end-time")
    end_time_field.fill(time_stop)
    expect(end_time_field).to_have_value(time_stop)

    # Количество участников
    participants_field = page.locator("#participants")
    participants_field.fill(cnt)
    expect(participants_field).to_have_value(cnt)

    # Имя
    name_field = page.locator("#name")
    name_field.fill(name)
    expect(name_field).to_have_value(name)

    # Почта
    email_field = page.locator("#email")
    email_field.fill(email)
    expect(email_field).to_have_value(email)

    # Клик по кнопке бронирования
    btn.click()

    # Проверка: не должно появиться сообщение "Бронирование создано"
    msg = page.get_by_text("Бронирование создано")
    expect(msg).to_be_hidden()

@pytest.mark.parametrize("room, cnt, name, email, data, time_start, time_stop", [
    pytest.param("small", "4", "Иван", "jon@com.ru", (now - timedelta(days=1)).strftime("%Y-%m-%d"), (now + timedelta(hours=1)).strftime("%H:%M"), (now + timedelta(hours=2)).strftime("%H:%M"), id=" in past day"),
    pytest.param("small", "4", "Иван", "jon@com.ru", data, (now + timedelta(hours=2)).strftime("%H:%M"), (now + timedelta(hours=1)).strftime("%H:%M"), id=" start after stop"),
    pytest.param("small", "4", "Иван", "jon@com.ru", data, (now + timedelta(hours=1)).strftime("%H:%M"), (now + timedelta(hours=1)).strftime("%H:%M"),
                 marks=pytest.mark.xfail(strict=True, reason="BUG: Происходит бронирование при совпадении времени начала и конца бронирования",raises=AssertionError),
                   id="BUG: start equals stop"),
    pytest.param("small", "4", "Иван", "jon@com.ru", data, (now - timedelta(hours=2)).strftime("%H:%M"), (now - timedelta(hours=1)).strftime("%H:%M"),
                 marks=pytest.mark.xfail(strict=True, reason="BUG: Происходит бронирование на истекшее время в текущий день",raises=AssertionError),
                   id="BUG: an hour ago"),
])
def test_contain_bag(page: Page, base_url: str, room, cnt, name, email, data, time_start, time_stop):
    response = page.goto(base_url, wait_until="networkidle", timeout=60000)
    assert response is not None and response.ok, "Demo page did not load successfully"
    expect(page.get_by_role("button", name="Забронировать")).to_be_visible()
    # заполнение поля комната
    page.get_by_label("Переговорная * Выберите комнату Малая · до 4 человек Средняя · до 10").select_option(room)
    expect(page.get_by_label("Переговорная * Выберите комнату Малая · до 4 человек Средняя · до 10")).to_have_value(room)
    # заполнение поля дата
    page.locator("#date").fill(data)
    expect(page.locator("#date")).to_have_value(data)
    # время начала бронирования
    page.locator("#start-time").fill(time_start)
    expect(page.locator("#start-time")).to_have_value(time_start)
    # время конеца брони
    page.locator("#end-time").fill(time_stop)
    expect(page.locator("#end-time")).to_have_value(time_stop)
    # количество участников
    page.locator("#participants").fill(cnt)
    expect(page.locator("#participants")).to_have_value(cnt)
    # имя
    page.locator("#name").fill(name)
    expect(page.locator("#name")).to_have_value(name)
    # почта
    page.locator("#email").fill(email)
    expect(page.locator("#email")).to_have_value(email)
    # проверка на бронирование
    page.get_by_role("button", name="Забронировать").click()
    # не должно появиться сообщение что бронирование создано
    expect(page.get_by_text("Бронирование создано")).to_be_hidden()
    time.sleep(10)



# Проверка обязательности полей
def test_required_fields(page: Page, base_url: str):
    # открытие страницы
    response = page.goto(base_url, wait_until="networkidle", timeout=60000)
    assert response is not None and response.ok, "Demo page did not load successfully"
    expect(page.get_by_role("button", name="Забронировать")).to_be_visible()
    page.get_by_role("button", name="Забронировать").click()
    # не должно появиться сообщение что бронирование создано
    expect(page.get_by_text("Бронирование создано")).to_be_hidden()
    # должно появится сообщение около каждого поля
    expect(page.get_by_text("Выберите комнату.")).to_be_visible()
    expect(page.get_by_text("Укажите дату")).to_be_visible()
    expect(page.get_by_text("Укажите время начала")).to_be_visible()
    expect(page.get_by_text("Укажите время окончания")).to_be_visible()
    expect(page.get_by_text("Укажите количество участников")).to_be_visible()
    expect(page.get_by_text("Укажите имя")).to_be_visible()
    expect(page.get_by_text("Укажите рабочую почту")).to_be_visible()

