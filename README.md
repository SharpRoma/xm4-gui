# XM4 Controls

Утилита для **Sony WH-1000XM4** на macOS. Устанавливает прошивку по Bluetooth, сохраняет настройки и калибровку наушников и показывает, какие записи изменились после обновления. Форк [XM4 Firmware Tool](https://github.com/lonelyversemaker/xm4-gui).

**[English below](#english)**

[Скачать XM4 Controls 0.1.4 для macOS](https://github.com/SharpRoma/xm4-gui/releases/download/v0.1.4/XM4-Controls-0.1.4-macOS.zip) · [Описание и загрузка прошивок на русском](firmware/3.0.1/README.md) · [Работа с NVDM](#работа-с-nvdm)

**Перед любой операцией отключите наушники от Sony | Sound Connect и разорвите Bluetooth-соединение с телефоном и другими устройствами. Оставьте WH-1000XM4 подключёнными только к компьютеру, на котором запущена утилита.** Это относится и к чтению бэкапа, и к проверкам, в том числе при включённом подключении к двум устройствам.

Публичная **0.1.4** поддерживает установку прошивки, создание бэкапа и сравнение NVDM. На скриншотах показана **тестовая 1.4.11**, в которой также доступны восстановление и сверка выбранных настроек. Адрес устройства и данные бэкапа на скриншотах приведены для примера.

![Главное окно XM4 Controls 1.4.11 на русском в тёмной теме](docs/main-ru-dark-1.4.11.png)

### Образы прошивки

Все четыре образа предназначены для WH-1000XM4 и отображаются в наушниках как **3.0.1**. Выбирайте по поведению при включении без аудиокабеля. CUSTOM в таблице предполагает, что кнопке назначено управление окружающим звуком.

| Образ | После «Power on» без кабеля | Как включить шумоподавление (ANC) |
| --- | --- | --- |
| Оригинал Sony | Включено шумоподавление | Штатное переключение |
| Старт с выключенными режимами | ANC и Ambient Sound выключены | Доступно через CUSTOM и Sound Connect |
| Старт с Ambient Sound | Включён Ambient Sound, слышно окружение | Доступно через CUSTOM и Sound Connect |
| Без шумоподавления | ANC и Ambient Sound выключены | ANC недоступно. CUSTOM переключает «Выкл.» ↔ Ambient Sound. В Sound Connect кнопка шумоподавления не нажимается |

Проверки на реальных наушниках для этого форка проводились только на macOS. Владелец проверил все три модификации на своей паре WH-1000XM4 с Mac, включая обе новые версии — со стартом в Ambient Sound и без шумоподавления. [Скачать BIN, посмотреть подробные описания и сверить SHA-256](firmware/3.0.1/README.md)

### Установка прошивки

1. Распакуйте ZIP, перенесите **XM4 Controls.app** в «Программы» и разрешите доступ к Bluetooth. Сборка для Apple Silicon и Intel имеет локальную подпись и не проходила нотариальную проверку Apple.
2. Подключите наушники только к этому Mac и нажмите **Найти**. Проверьте модель, версию и заряд. Порог **Мин. заряд** по умолчанию равен 50%. Перед установкой сохраните бэкап NVDM.
3. Выберите скачанный BIN прошивки или перетащите его в окно. Для экспериментального образа сверьте SHA-256 и включите **Разрешить неизвестные образы**. Нажмите **Установить прошивку** и подтвердите. Держите наушники включёнными и рядом с Mac, оставьте крышку MacBook открытой до завершения операции.
4. **После перезагрузки при любой перепрошивке синий индикатор мигает. Это нормально.** Дождитесь окончания операции в утилите, затем проверьте подключение к Mac и версию через **Найти**. Цвет сам по себе не подтверждает окончание записи. В проверенном случае переустановка оригинальной 3.0.1 поверх той же версии заняла около 16 минут до переподключения. [Значения сигналов индикатора у Sony](https://helpguide.sony.net/mdr/wh1000xm4/v1/en/contents/TP0002752775.html)

### Работа с NVDM

NVDM хранит калибровку, настройки и данные сопряжения конкретных наушников. Перед прошивкой нажмите **Резервная копия калибровки (NVDM)…**. Утилита сохранит 512 КиБ в файл `.bin` и создаст рядом `.sha256`. Храните оба файла у себя — бэкап содержит ключи сопряжения. Загрузчик прошивки принимает образы из раздела выше. Бэкап выбирают в блоке **NVDM**.

| Что нужно сделать | Как это работает |
| --- | --- |
| Посмотреть всё, что изменилось | **Сравнить с бэкапом** заново читает весь NVDM и перечисляет изменённые, добавленные и удалённые активные записи. Даже обычное переподключение может изменить записи Bluetooth. В 0.1.4 выберите файл после нажатия кнопки. В 1.4.11 сначала нажмите **Выбрать бэкап** и проверьте имя файла рядом с кнопкой. |
| Вернуть конкретные настройки (1.4.11, прошивка 3.0.1) | Выберите исходный бэкап этих наушников → **Восстановить выбранные настройки**. Отметьте нужные пункты или нажмите **Выбрать все**, затем **Записать в наушники**. Утилита пропускает совпадения, записывает отличия по одному и перечитывает значения. Запись целого раздела и восстановление заводской калибровки из дампа не поддерживаются. |
| Проверить результат (1.4.11, прошивка 3.0.1) | Нажмите **Сверить выбранные настройки** с тем же исходным бэкапом. Для каждого отмеченного пункта утилита проверяет и значение через интерфейс управления (MDR), и значение в свежем снимке NVDM. Чтобы проверить сохранение после выключения, перезапустите наушники, подключите только к этому Mac и повторите сверку. |

В список из **16 пунктов** входят голосовые подсказки, две записи назначения CUSTOM, ручной профиль эквалайзера, Custom 1, Custom 2, выбранный пресет, уровень Ambient Sound, текущий режим окружающего звука, DSEE Extreme, сенсорная панель, автопауза при снятии, чувствительность и включение Speak-to-Chat, приоритет качества или стабильности Bluetooth, подключение к двум устройствам. В тесте на WH-1000XM4 девять значений были записаны и перечитаны, семь уже совпадали. При последующей сверке все 16 совпали с исходным бэкапом по MDR и NVDM.

![Выбор настроек для записи из бэкапа в тестовой 1.4.11](docs/settings-ru-dark-1.4.11.png)

### Журнал и диагностика

При чтении NVDM утилита запрашивает по одной странице и сверяет адрес каждого ответа. После 4 секунд без данных она сообщает о паузе и продолжает ждать на том же соединении до 15 секунд с момента получения последних байтов. При тайм-ауте журнал показывает блок, страницу, адрес и счётчики принятых и переданных байтов Bluetooth-моста.

В развёрнутом журнале фильтр **Предупреждения и ошибки** меняет только видимые строки. Копирование и сохранение включают полный журнал и полные Bluetooth-адреса устройств. Язык и тема доступны в меню **Вид**. При первом запуске 1.4.11 выбирает русский интерфейс для русскоязычной системы и английский для остальных, затем запоминает выбор пользователя.

![Развёрнутый журнал в тёмной теме с русскими подписями](docs/log-ru-dark-1.4.11.png)

## English

XM4 Controls installs firmware over Bluetooth and backs up and compares calibration and settings for the **Sony WH-1000XM4**. This fork has been tested with hardware on macOS only.

[Download XM4 Controls 0.1.4 for macOS](https://github.com/SharpRoma/xm4-gui/releases/download/v0.1.4/XM4-Controls-0.1.4-macOS.zip) · [Firmware guide and downloads in English](firmware/3.0.1/README.en.md) · [Working with NVDM](#working-with-nvdm)

**Before every operation, disconnect the headset from Sony | Sound Connect and disconnect the phone and all other devices over Bluetooth. Keep the headset connected only to the computer running XM4 Controls.** This includes backups and read-only checks, even when multipoint is enabled.

Public release **0.1.4** supports flashing, backup and NVDM comparison. The screenshots show **test build 1.4.11**, which adds selective settings restore and verification. The device address and backup data shown are examples.

![XM4 Controls 1.4.11 main window in English in dark mode](docs/main-en-dark-1.4.11.png)

### Firmware images

All four images target the WH-1000XM4 and report version **3.0.1**. Choose by behaviour when powering on with the audio cable unplugged. The CUSTOM examples assume the button is assigned to Ambient Sound Control.

| Image | After “Power on” without a cable | Switching to noise cancelling (ANC) |
| --- | --- | --- |
| Sony stock | Noise cancelling is on | Standard controls |
| Start with both modes off | ANC and Ambient Sound are off | Available via CUSTOM and Sound Connect |
| Start with Ambient Sound | Ambient Sound is on | Available via CUSTOM and Sound Connect |
| No noise cancelling | ANC and Ambient Sound are off | ANC is unavailable. CUSTOM cycles between Off and Ambient Sound. The noise-cancelling button in Sound Connect cannot be pressed |

The owner tested all three modifications on one WH-1000XM4 using a Mac, including both new images, **Start with Ambient Sound** and **No noise cancelling**. [Download the BIN files, read the descriptions and check SHA-256](firmware/3.0.1/README.en.md)

### Installing firmware

1. Unzip **XM4 Controls.app**, move it to Applications and grant Bluetooth access. The app includes Apple Silicon and Intel executables, uses an ad-hoc signature and has not been notarized by Apple.
2. Connect the headset only to this Mac and click **Find**. Check the model, firmware and battery level. **Min. charge** defaults to 50%. Make an NVDM backup before flashing.
3. Select the firmware BIN or drop it onto the window. For a community image, verify its SHA-256 and enable **Allow unknown images**. Click **Install firmware** and confirm. Keep the headset powered on and near the Mac, and keep the MacBook lid open until the operation finishes.
4. **After any reflash, the headset flashes blue when it reboots. This is normal.** Wait for the utility to finish, reconnect to the Mac and use **Find** to check the firmware version. The LED colour alone does not confirm completion. In the stock 3.0.1 reinstall test, it took about 16 minutes from the start of the operation to reconnection. [Sony’s indicator guide](https://helpguide.sony.net/mdr/wh1000xm4/v1/en/contents/TP0002752775.html)

### Working with NVDM

NVDM holds this headset’s calibration, settings and Bluetooth pairing data. Before flashing, click **Back up calibration (NVDM)…** to save a 512 KiB `.bin` and a matching `.sha256` file. Keep both private because the backup contains pairing keys. Select backups in the **NVDM** panel. The firmware installer takes a firmware image from the guide above.

| Task | What the app does |
| --- | --- |
| See everything that changed | **Compare with backup** reads the whole NVDM again and lists changed, added and removed active records. Bluetooth records can change during an ordinary reconnection. In 0.1.4 the button opens the file picker. In 1.4.11 click **Choose backup** first and check the filename beside the button. |
| Restore individual settings (1.4.11, firmware 3.0.1) | Choose this headset’s original backup, click **Restore selected settings**, tick individual items or **Select all**, then click **Write to headphones**. The app skips matching values, writes each difference and reads it back. Whole-partition writes and restoration of factory calibration from a dump are unsupported. |
| Verify the result (1.4.11, firmware 3.0.1) | Use **Check selected settings** with the same original backup. For each selected item the app checks both the value read through the control interface (MDR) and the value in a fresh NVDM snapshot. To check persistence after power-off, restart the headset, reconnect only to this Mac and repeat the check. |

The **16 items** cover voice guidance, two CUSTOM button assignments, manual EQ, Custom 1, Custom 2, the selected EQ preset, Ambient Sound level, current ambient control mode, DSEE Extreme, the touch panel, pause when removed, Speak-to-Chat sensitivity and enablement, Bluetooth sound quality or stability priority, and multipoint. In the hardware test, nine values were written and read back and seven already matched. A subsequent check found that all 16 matched the original backup through both MDR and NVDM.

![Choosing settings to restore in test build 1.4.11](docs/settings-en-dark-1.4.11.png)

### Log and diagnostics

The reader requests one NVDM page at a time and checks each response address. After 4 seconds without data it logs a pause and waits on the same connection for up to 15 seconds from the last received bytes. On timeout the log shows the block, page, address and the macOS Bluetooth bridge’s received and forwarded byte counts.

Expand **Log** and select **Warnings and errors** to filter the display. Copy and save always include the full session and full Bluetooth device addresses. Language and theme are available under **View**. On first launch, 1.4.11 uses Russian on a Russian-language system and English elsewhere. The app remembers your choice.

![Expanded log with English controls in dark mode](docs/log-en-dark-1.4.11.png)

## Build and test

For a source installation on macOS, install the Xcode Command Line Tools and use Python 3.10 or later.

```sh
git clone https://github.com/SharpRoma/xm4-gui.git
cd xm4-gui
python3 -m venv .venv
.venv/bin/pip install -e '.[dev,build]'
.venv/bin/python -m pytest
.venv/bin/python -m xm4gui
```

For a universal2 release, use the universal2 Python 3.13 from python.org and the Qt version used for this build. The release environment omits optional numerical dependencies.

```sh
/Library/Frameworks/Python.framework/Versions/3.13/bin/python3.13 -m venv .venv-universal
.venv-universal/bin/pip install 'PySide6-Essentials==6.9.2' pyinstaller pillow
.venv-universal/bin/pip install --no-deps 'xm4_optimizer @ git+https://github.com/lonelyversemaker/wh1000xm4-anc-optimizer@v0.1.1-macos'
.venv-universal/bin/pip install --no-deps -e .
PYTHON=.venv-universal/bin/python ./packaging/build_macos.sh
```

The build produces `dist/XM4 Controls.app`. The app uses the [macOS port](https://github.com/lonelyversemaker/wh1000xm4-anc-optimizer) of [wh1000xm4-anc-optimizer](https://github.com/randwardatake/wh1000xm4-anc-optimizer). See [NOTICE](NOTICE) and [LICENSE](LICENSE) for application credits and licensing.
