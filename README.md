# XM4 Controls

Утилита для **Sony WH-1000XM4**. Показывает версию прошивки и заряд, устанавливает выбранный образ по Bluetooth, сохраняет калибровку и настройки наушников и сравнивает их после обновления. Форк [XM4 Firmware Tool](https://github.com/lonelyversemaker/xm4-gui). [English below](#english).

**[Скачать XM4 Controls 0.1.3 для macOS](https://github.com/SharpRoma/xm4-gui/releases/download/v0.1.3/XM4-Controls-0.1.3-macOS.zip)** · [Файлы прошивки 3.0.1 и SHA-256](firmware/3.0.1/)

![Интерфейс XM4 Controls 0.1.3 на русском. Видны версия, заряд, порог для операций и отдельный раздел NVDM.](docs/screenshot-ru.png)

## Что проверено

Проверка с реальными WH-1000XM4 проводилась только на macOS. Удалось полностью прочитать 512 КиБ NVDM, сравнить активные записи и переустановить оригинальную 3.0.1 поверх той же версии. После проверки целостности и перезагрузки наушники снова подключились и сообщили версию 3.0.1. В этом запуске от начала установки до переподключения прошло около 16 минут.

Для экспериментального образа результат на наушниках пока не подтверждён. Сборка приложения содержит исполняемые файлы для Apple Silicon и Intel. Проверки на Linux для этого форка не проводились.

## Работа с наушниками

1. Распакуйте ZIP, перенесите **XM4 Controls.app** в «Программы» и разрешите приложению доступ к Bluetooth при первом запросе. У macOS-сборки локальная подпись, она не проходила нотариальную проверку Apple.
2. Подключите WH-1000XM4 к Mac и нажмите **Найти**. Под версией прошивки и зарядом можно задать минимальный заряд для операций. По умолчанию порог равен 50% и сохраняется между запусками.
3. В разделе **NVDM** нажмите **Резервная копия калибровки (NVDM)…**. Приложение сохранит файл и контрольную сумму рядом с ним. Храните копию у себя — она содержит в том числе ключи сопряжения.
4. Для обновления выберите файл прошивки или перетащите его в окно, проверьте результат распознавания, нажмите **Установить прошивку** и подтвердите. Держите наушники рядом с Mac и оставьте крышку открытой до завершения операции. Этап, скорость и оставшееся время видны и при развёрнутом журнале.
5. После переподключения нажмите **Сравнить с бэкапом** и выберите сохранённую копию. Приложение заново прочитает NVDM и покажет имена изменённых, добавленных и удалённых активных записей. Сопряжение и повторное подключение сами по себе могут изменить часть записей. Восстановление NVDM из копии в этой версии отсутствует.

### Образы прошивки

В папке [firmware/3.0.1](firmware/3.0.1/) лежат оригинальная и экспериментальная прошивки **только для WH-1000XM4**. Обе имеют номер 3.0.1. Идентифицируйте файл по имени и SHA-256.

- **Оригинальная 3.0.1** распознаётся по известной контрольной сумме. Другие оригинальные версии, включая 2.5.0, доступны в [архиве MDR_Proxy](https://github.com/lzghzr/MDR_Proxy/tree/master/firmware/2943/MDRID294300).
- **Экспериментальная 3.0.1** предназначена для старта без кабеля с выключенным шумоподавлением после подсказки «Power on». Кнопка CUSTOM должна продолжать переключать режимы. Приложение помечает образ как неизвестный. Если наушники перестанут загружаться или подключаться по Bluetooth, способ вернуть оригинальную прошивку через эту утилиту не проверен.

### Диагностика бэкапа

Утилита запрашивает по одной странице и сверяет адрес каждого ответа. После четырёх секунд без данных она пишет о паузе в журнал и ждёт на том же соединении до 15 секунд с момента последних данных. При тайм-ауте видны блок, страница, адрес, полученные байты и счётчики Bluetooth-моста macOS. Разверните **Журнал**, чтобы скопировать его в буфер, или нажмите **Сохранить журнал…**.

## English

XM4 Controls installs firmware over Bluetooth and backs up and compares calibration and settings for the **Sony WH-1000XM4**. Download the [macOS release](https://github.com/SharpRoma/xm4-gui/releases/tag/v0.1.3) and unzip the app into Applications. The bundle contains Apple Silicon and Intel executables, uses an ad-hoc signature and requires Bluetooth access.

![XM4 Controls 0.1.3 in English, with headset status, NVDM actions and firmware selection.](docs/screenshot-en.png)

Hardware testing for this fork was performed on macOS only. A complete 512 KiB backup, active-record comparison and reinstall of stock 3.0.1 were verified. The headset reconnected after reboot. The experimental image's startup behaviour and Bluetooth recovery after a failed custom boot remain unverified.

1. Connect the headset to the Mac and click **Find**. The minimum charge for operations defaults to 50% and can be adjusted under **Headphones**.
2. Use **Back up calibration (NVDM)…** and keep the dump private. It includes pairing keys. **Compare with backup** reads the headset again and lists active records that changed, appeared or disappeared. This release supports NVDM backup and comparison only.
3. Select a [WH-1000XM4 firmware image](firmware/3.0.1/), check its identity and click **Install firmware**. Keep the headset powered and the Mac awake until the operation finishes. The stage indicator stays visible when the log is expanded.
4. For backup diagnostics, expand **Log** to copy it, or use **Save log…**. The reader requests one page at a time, verifies each address and reports a pause after four seconds. The 15-second idle timeout includes that initial pause. Diagnostics include both sides of the macOS Bluetooth bridge.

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
