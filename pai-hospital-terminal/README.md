 # PAI Hospital Terminal — репозиторий

Полный исходный проект приложен отдельным ZIP-архивом в чате. Сегменты source.part01 … source.part06 — служебная копия исходного архива для сборки GitHub Actions.

Workflow собирает отдельно:
- Windows EXE → artifact PAI-Hospital-Terminal-Windows
- Android APK → artifact PAI-Hospital-Terminal-Android

Модуль PHP/MySQL находится в архиве в каталоге server/. До размещения на сайте требуется настроить config.php и SQL-запрос под фактическую схему пациентов МИС.

Платежи не проводятся: QR/NFC используются только в локальном тестовом сценарии. Интерфейс сообщает «Платёж не выполняется».
