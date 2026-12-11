# XM4 Controls

Утилита для **Sony WH-1000XM4**. Показывает версию прошивки и заряд, устанавливает выбранный образ по Bluetooth, сохраняет калибровку и настройки наушников и сравнивает их после обновления. Форк [XM4 Firmware Tool](https://github.com/lonelyversemaker/xm4-gui).

**[English below](#english).**

**[Скачать XM4 Controls 0.1.4 для macOS](https://github.com/SharpRoma/xm4-gui/releases/download/v0.1.4/XM4-Controls-0.1.4-macOS.zip)**

[Файлы прошивки 3.0.1 и SHA-256](firmware/3.0.1/)

![XM4 Controls 0.1.4 в тёмной теме. Русский интерфейс с выбранной прошивкой и результатами проверок.](docs/main-window-ru-dark-0.1.4.png)

## Что проверено

Проверка с реальными WH-1000XM4 проводилась только на macOS. Удалось полностью прочитать 512 КиБ NVDM, сравнить активные записи и переустановить оригинальную 3.0.1 поверх той же версии. После проверки целостности и перезагрузки наушники снова подключились и сообщили версию 3.0.1. В этом запуске от начала установки до переподключения прошло около 16 минут.

Владелец также подтвердил работу модифицированной 3.0.1 на одной паре WH-1000XM4 после установки с Mac. Сборка приложения содержит исполняемые файлы для Apple Silicon и Intel. Проверки на Linux для этого форка не проводились.

## Работа с наушниками

1. Распакуйте ZIP, перенесите **XM4 Controls.app** в «Программы» и разрешите приложению доступ к Bluetooth при первом запросе. У macOS-сборки локальная подпись, она не проходила нотариальную проверку Apple.
   При первом запуске интерфейс на русском. Выберите **Вид → Язык → English** в строке меню macOS, чтобы переключиться на английский. Приложение запомнит выбор.
2. Подключите WH-1000XM4 к Mac и нажмите **Найти**. В списке устройств и журнале отображается полный Bluetooth MAC-адрес. При копировании или сохранении журнала в него попадают все шесть байт адреса. В одной строке показаны версия прошивки, заряд батареи и поле «Мин. заряд» для изменения порога операций. По умолчанию порог равен 50% и сохраняется между запусками.
3. В разделе **NVDM** нажмите **Резервная копия калибровки (NVDM)…**. Приложение сохранит файл и контрольную сумму рядом с ним. Храните копию у себя — она содержит в том числе ключи сопряжения.
4. Для обновления выберите файл прошивки или перетащите его в окно, проверьте результат распознавания, нажмите **Установить прошивку** и подтвердите. Держите наушники рядом с Mac и оставьте крышку открытой до завершения операции. Этап, скорость и оставшееся время видны и при развёрнутом журнале.
5. После переподключения нажмите **Сравнить с бэкапом** и выберите сохранённую копию. Приложение заново прочитает NVDM и покажет имена изменённых, добавленных и удалённых активных записей. Сопряжение и повторное подключение сами по себе могут изменить часть записей. Восстановление NVDM из копии в этой версии отсутствует.

В блоке **Статусы** зелёный кружок означает выполненную проверку, красный — отсутствие обязательного условия, жёлтый — предупреждение. Например, у нераспознанного образа кружок остаётся жёлтым и после того, как вы разрешили его установку. Чекбокс находится под именем файла.

### Образы прошивки

Оба образа предназначены для **Sony WH-1000XM4** и имеют версию **3.0.1**. Выбирайте по описанию и сверяйте файл по [SHA-256](firmware/3.0.1/SHA256SUMS).

| Образ | Что меняется | Скачать |
| --- | --- | --- |
| Оригинальная 3.0.1 | Штатное поведение Sony. Повторная установка с Mac и переподключение проверены. | [Оригинальный BIN](https://raw.githubusercontent.com/SharpRoma/xm4-gui/v0.1.3/firmware/3.0.1/UPG_3.0.1_enc.bin) |
| Модифицированная 3.0.1 | При включении без аудиокабеля после «Power on» шумоподавление выключено. Кнопка CUSTOM по-прежнему переключает режимы. Владелец подтвердил работу образа на своей паре WH-1000XM4. | [Модифицированный BIN](https://raw.githubusercontent.com/SharpRoma/xm4-gui/v0.1.3/firmware/3.0.1/WH-1000XM4_3.0.1_wireless-start-off_experimental.bin) |

Имя файла модификации содержит `wireless-start-off_experimental`. Утилита распознаёт официальные файлы Sony по контрольной сумме и для модификации показывает «Неизвестный файл». Восстановление по Bluetooth после неудачной загрузки остаётся непроверенным. Другие оригинальные версии доступны в [архиве MDR_Proxy](https://github.com/lzghzr/MDR_Proxy/tree/master/firmware/2943/MDRID294300).

### Диагностика бэкапа

Утилита запрашивает по одной странице и сверяет адрес каждого ответа. После четырёх секунд без данных она пишет о паузе в журнал и ждёт на том же соединении до 15 секунд с момента последних данных. При тайм-ауте видны блок, страница, адрес, полученные байты и счётчики Bluetooth-моста macOS. В журнале ошибки выделены красным, предупреждения — жёлтым, успешные этапы — зелёным. В развёрнутом журнале включите **Предупреждения и ошибки**, чтобы видеть только эти события. Кнопки копирования и сохранения выгружают полный журнал сеанса при любом фильтре. В меню **Вид → Тема** можно выбрать системную, светлую или тёмную тему. Выбор сохраняется между запусками.

![Развёрнутый журнал в тёмной теме с русскими подписями и примерами сообщений.](docs/log-ru.png)

## English

XM4 Controls installs firmware over Bluetooth and backs up and compares calibration and settings for the **Sony WH-1000XM4**. Download the [macOS release](https://github.com/SharpRoma/xm4-gui/releases/tag/v0.1.4) and unzip the app into Applications. The bundle contains Apple Silicon and Intel executables, uses an ad-hoc signature and requires Bluetooth access.

![XM4 Controls 0.1.4 in dark mode. The English interface shows the selected firmware and status checks.](docs/screenshot-en.png)

Hardware testing for this fork was performed on macOS only. A complete 512 KiB backup, active-record comparison and reinstall of stock 3.0.1 were verified. The headset reconnected after reboot. The owner also reported a successful test of the modified 3.0.1 on one WH-1000XM4 headset.

The interface starts in Russian. Choose **Вид → Язык → English** in the macOS menu bar to switch to English. The app remembers your choice.

1. Connect the headset to the Mac and click **Find**. The device selector and log show full Bluetooth MAC addresses. Copied and saved logs include all six bytes of each address. The minimum charge for operations defaults to 50% and can be adjusted under **Headphones**.
2. Use **Back up calibration (NVDM)…** and keep the dump private. It includes pairing keys. **Compare with backup** reads the headset again and lists active records that changed, appeared or disappeared. This release supports NVDM backup and comparison only.
3. Select a [WH-1000XM4 firmware image](firmware/3.0.1/), check its identity and click **Install firmware**. Keep the headset powered and the Mac awake until the operation finishes. The stage indicator stays visible when the log is expanded.
4. The log highlights errors in red, warnings in amber and successful steps in green. Expand **Log** and select **Warnings and errors** to filter the display. Copy and save always export the full session. **View → Theme** remembers your choice of System, Light or Dark. The reader requests one page at a time, verifies each address and reports a pause after four seconds. The 15-second idle timeout includes that initial pause. Diagnostics include both sides of the macOS Bluetooth bridge.

![Expanded log in dark mode with English controls and sample messages.](docs/log-en.png)

In the **Status** panel, green means a check passed, red means a requirement is missing, and yellow indicates a warning. An unrecognized image stays yellow even after you allow its installation using the checkbox below the filename.

### Firmware images

Both downloads are for the **Sony WH-1000XM4** and report version **3.0.1**. Use the [SHA-256 checksums](firmware/3.0.1/SHA256SUMS) to identify each image.

| Image | Behaviour | Download |
| --- | --- | --- |
| Stock 3.0.1 | Sony's original behaviour. Reinstallation from macOS and Bluetooth reconnection were verified. | [Stock BIN](https://raw.githubusercontent.com/SharpRoma/xm4-gui/v0.1.3/firmware/3.0.1/UPG_3.0.1_enc.bin) |
| Modified 3.0.1 | With the audio cable unplugged, noise cancelling starts off after “Power on”. CUSTOM still cycles through modes. The owner reported that the image worked on their WH-1000XM4. | [Modified BIN](https://raw.githubusercontent.com/SharpRoma/xm4-gui/v0.1.3/firmware/3.0.1/WH-1000XM4_3.0.1_wireless-start-off_experimental.bin) |

The modified filename contains `wireless-start-off_experimental`. The app identifies official Sony files by checksum and displays “Unknown file” for this community build. Bluetooth recovery after a failed boot remains unverified.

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
