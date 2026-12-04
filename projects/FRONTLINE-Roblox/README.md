# FRONTLINE — Roblox Studio prototype

Проект уже собран в подключённом Roblox Studio. Он включает меню, два режима, FPS-камеру, серверную проверку выстрелов, винтовку, перезарядку, XP, монеты и сохранение статистики через DataStoreService. Арена использует бесплатные модели из Toolbox.

## Что лежит в архиве

- FRONTLINE_Server.lua — сервер, режимы, попадания, прогресс и DataStore.
- FRONTLINE_Client.lua — меню, HUD, FPS-камера, отдача и ввод для ПК/телефона.
- ArenaBuilder.lua — базовая арена, спавны и настройки освещения.
- RifleTemplateBuilder.lua — шаблон оружия для ServerStorage.
- ToolboxPolish.lua — размещение моделей и удаление скриптов/эффектов.
- ToolboxAssets.md — атрибуция и ссылки на Toolbox-модели.

## Текущая сцена в Roblox Studio

Сцена открыта как Place1 и пока не сохранена. В ней уже находятся арена, две Toolbox-модели, FRONTLINE_Server, FRONTLINE_Client и шаблон винтовки. Нажми File → Save to File (Ctrl+Shift+S), сохрани как FRONTLINE.rbxlx, затем при необходимости File → Publish to Roblox под своим аккаунтом.

## Сборка заново в пустом месте

1. Создай Baseplate.
2. Выполни ArenaBuilder.lua в View → Command Bar в режиме Edit.
3. Через Toolbox Creator Store вставь модели по ID из ToolboxAssets.md в Workspace.FRONTLINE_Arena.
4. Выполни ToolboxPolish.lua в Command Bar.
5. Создай Script в ServerScriptService и вставь FRONTLINE_Server.lua.
6. Создай LocalScript в StarterPlayer → StarterPlayerScripts и вставь FRONTLINE_Client.lua.
7. Выполни RifleTemplateBuilder.lua в Command Bar.
8. Нажми Play. Для сетевого теста выбери Test → Start и добавь второго игрока.

## Прогресс и ограничения

XP и кредиты начисляются за убийства; Level растёт после накопления XP. DataStore сохраняет Level, XP, Credits, Kills и Deaths. В локальном Studio тесте для DataStore надо включить Game Settings → Security → Enable Studio Access to API Services.

Это стартовая версия: карты и ассеты ещё не прошли многопользовательский сетевой тест, баланс оружия и сохранение требуют проверки на опубликованном опыте. Каталог оружия, матчинговые очереди, раундовые таймеры, анимации, звуки, прицеливание и косметика ещё не добавлены. Созданные Roblox Studio модели и place не опубликованы.
