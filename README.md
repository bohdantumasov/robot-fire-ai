# AI Fire Response Robot

Мобільна роботизована система для виявлення, прогнозування та локалізації осередків пожеж на основі ШІ.

**Статус: демонстраційна реалізація архітектури, не оригінальний код наукового дослідження.** Моделі створені на синтетичних даних для перевірки програмного конвеєра. Не призначено для роботи в умовах реальної пожежі. Фізичне переміщення та активація вогнегасника заблоковані. Для публікації МАН замініть демо-моделі й дані на фактичні та перевірте відповідність лістингам і результатам.

## Швидкий запуск (Linux / Windows)
Потрібен Python 3.11–3.13 (рекомендовано 3.11 або 3.12) (версії пакетів у requirements.txt відповідають демо-моделям; для ARM64 перевірити доступність коліс).
```bash
python -m venv .venv
# Linux: source .venv/bin/activate
# Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
python -m unittest discover -s tests -v
```
За замовчуванням запускається симуляція з тимчасовою БД без мережі та обладнання. Для повторного навчання: `python -m training.train_models`. Метрики `results/synthetic_metrics.json` характеризують виключно синтетичний набір.

## Апаратний моніторинг (лише стенд)
1. На Raspberry Pi OS налаштуйте власну точку доступу: `AP_PASSWORD='...' bash deployment/setup_ap.sh` (NetworkManager, працювати з локальної консолі). Для Інтернету — Ethernet або другий Wi-Fi адаптер. Канал 6 на всіх ESP32. Wi-Fi і BLE використовуються спільно на Pi, Bluetooth на секторних модулях не потрібен.
2. Встановіть `sudo apt install mosquitto mosquitto-clients bluez`. Скопіюйте конфіг і ACL з deployment у відповідні шляхи /etc/mosquitto. Створіть користувачів `sudo mosquitto_passwd -c /etc/mosquitto/fire-passwords firepi` і `sudo mosquitto_passwd /etc/mosquitto/fire-passwords sector`; надайте mosquitto доступ на читання файлів, перезапустіть службу. Обмежте доступ до порту 1883 локальною мережею. Для експлуатації налаштуйте TLS; MQTT тут лише локальний WPA2 стенд.
3. Скопіюйте `.env.example` у `.env`, заповніть MQTT і PACKET_KEY. Випадковий ключ: `python -c "import secrets; print(secrets.token_hex(32))"`. Той самий ключ у всіх ESP32 (спільний ключ не забезпечує ідентифікацію окремого скомпрометованого вузла). Не публікуйте секрети.
4. Для ESP32-CAM див. firmware/ESP32_CAM/README.md. Установіть бібліотеки Arduino, скопіюйте secrets.example.h у secrets.h. Прошийте кожен модуль. Дані підписуються та передаються MQTT або через ESP-NOW.
5. Запустіть `python main.py --live-monitor`. Це моніторинг і демо-аналіз, не автономне керування.
6. За потреби створіть безкоштовний Supabase проєкт, виконайте database/supabase_schema.sql в SQL Editor, заповніть SUPABASE_URL і серверний ключ (legacy service_role JWT для поточного клієнта). Плануйте database/cleanup.sql щогодини. Не розміщуйте ключ у браузері, GitHub або ESP32. Відсутність хмари не блокує локальний запис.
7. `pip install -r dashboard/requirements.txt`; `streamlit run dashboard/app.py` — локальна панель.
8. Для PRIZM Pro див. firmware/TETRIX_PRIZM_Pro/README.md. Перевірка STOP через BLE: після налаштування фактичної адреси та UUID `python -m src.control.ble_prizm`. Не підключайте механізм гасіння.

## Структура
| Папка | Призначення |
|---|---|
| src/ai | Ознаки та застосування моделей |
| src/network | Підписані пакети, MQTT |
| src/database | SQLite, черга синхронізації, Supabase |
| src/navigation | D* Lite |
| src/vision | Адаптер MobileNetV2 |
| src/control | BLE та блокування фізичних дій |
| firmware | ESP32-CAM, PRIZM Pro, опційний BLE міст |
| training, datasets, models | Навчання, синтетичні дані та демо-моделі |
| database | SQL-схеми й очищення |
| deployment | Mosquitto, Wi-Fi AP, systemd |
| tests, simulations, results | Перевірки та демонстрація |

## Часові параметри
Опитування 2 с, передавання 30/5 с, Heartbeat 10 с, втрата зв'язку 30 с, аналіз останніх 5 хв при новому вимірюванні, хмара 60 с, очищення 24 год. Інтервали є початковими проєктними припущеннями. Реальна точність не підтверджена. Звичайні записи видаляються, записи активної події зберігаються; для вже синхронізованих доподієвих записів архівація в хмарі не гарантується.

## Обмеження та джерела
Докладно: [архітектура](docs/architecture.md), [статус перевірки](docs/verification.md). Бібліотеки та апаратні параметри потребують тестування на конкретних платах. Для реального навчання замініть synthetic_demo.csv та узгодьте ознаки, мітки, часові вікна, пороги, версії sklearn. Не завантажуйте неперевірені joblib-файли (pickle може виконувати код).

- Espressif ESP-NOW: https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/network/esp_now.html
- Arduino ESP32: https://docs.espressif.com/projects/arduino-esp32/en/latest/libraries/espnow.html
- PRIZM Pro: https://www.pitsco.com/products/tetrix-prizm-pro-controller
- Supabase REST: https://supabase.com/docs/guides/api
- Bleak: https://bleak.readthedocs.io/

Авторство наукового дослідження та умови ліцензії визначає власник репозиторію. Ліцензію не обрано без його дозволу.
