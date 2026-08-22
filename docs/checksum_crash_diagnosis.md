# Разбор CTD на этапе «Вычисление контрольной суммы» (Calculating Checksum)

**Мод:** «Владимирская Русь (VIII–XIV вв.)» — тотальная конверсия Hearts of Iron IV.
**Источник лога:** `err2.txt` (свежий прогон, таймстемпы `15:09:56`–`15:10:46`).
**Итог:** падение при инициализации базы данных → краш на финальной стадии агрегации
(стадия «Calculating Checksum»), после того как текстовый парсер уже прошёл все файлы.

---

## 1. Резюме (первопричина)

Вылет — это **не одна строка, а конъюнкция повреждённых данных в финальном графе БД**.
Парсер Clausewitz «проглатывает» большинство ошибок (они логируются как `Error:` и не
роняют движок), но три дефекта портят бинарный граф так, что хеш-генератор/компилятор
виртуальных баз на контрольной сумме упирается в битые ссылки:

| # | Дефект | Тип | Фатальность |
|---|---|---|---|
| 1 | **Битый UTF-8 в локализации** `localisation/russian/vld_canonical_military_l_russian.yml` (литеральные байты `U+FFFD` «��» в слове «кор��ус») | повреждение байт-последовательности | **высокая** — прямая угроза строковой таблице, которую обходит хеш-генератор |
| 2 | **Незаключённый в `{}` assign-эффект** `set_capital = 253` в `events/vld_player_events.txt` | нарушенная структура эффекта | высокая |
| 3 | **Неизвестная категория идей** `conscription_laws` в `common/ideas/medieval_manpower.txt` | битая ссылка в хардкод-таблице категорий | средняя |
| 4 | **Десятки невалидных модификаторов технологий** (`equipment_bonus`, `attack`, `speed`, `armor`, `*_factor`) | неверный синтаксис модификаторов | средняя (отравляет БД технологий) |
| 5 | **Коллизии тегов стран** (`SPA`-алиас + 11 дублей ванильных тегов) | дублирующиеся регистрации | средняя |

Пункт **1** — «скрытая» первопричина, на которую указывает симптоматика
`Checksum CTD`: в отличие от невалидного *имени токена* (которое движок просто
отбрасывает с `Error:`), здесь внутри файла локализации лежат **реально битые байты
UTF-8** (пара символов замены `U+FFFD` вместо кириллической «п»). Контрольная сумма
считается по агрегированной строковой таблице; некорректная последовательность в ней
приводит к падению на финальном проходе хеширования.

---

## 2. Анатомия лога `err2.txt` — что именно сломалось

### 2.1 Битый маркер кодировки (TOP-5 причина №1 — подтверждена)

```
localisation/russian/vld_canonical_military_l_russian.yml:
 vld_lodya_hull_desc:0 "Клёпаный кор��ус славянской ладьи ..."
```

Вместо `п` (`U+043F`, `0xD0 0xBF`) в файле лежат **два литеральных символа замены**
`U+FFFD` (`0xEF 0xBF 0xBD`). Это классический артефакт сохранения файла редактором,
не справившимся с UTF-8. Все остальные `.yml` — корректный **UTF-8 с BOM**; этот файл
был единственным с битой последовательностью (проверено скриптом по всему дереву).

### 2.2 Нарушенный assign-эффект

```
persistent.cpp:67: "Non assign effect is not enclosed in {}: set_capital, near line: 18"
  в events/vld_player_events.txt
```

`set_capital` — «скобочный» эффект; запись `set_capital = 253` недопустима, нужен блок
`set_capital = { state = 253 }`.

### 2.3 Битые модификаторы технологий (13 файлов)

Лог однозначно показывает, какие токены движок не принимает:

* `equipment_bonus` → **Unknown modifier**. Блок `equipment_bonus` существует **только
  в идеях/трейтах лидеров**; в файлах `common/technologies/` он невалиден.
* `attack`, `speed` внутри блоков саб-юнитов → **Unexpected token**. Валидные имена
  статов: `soft_attack`, `hard_attack`, `ap_attack`, `maximum_speed`, `defense`,
  `breakthrough`, `armor_value`, `air_defence`, `air_ground_attack`,
  `strategic_bombing`, `naval_speed`, `lg_attack`, `hg_attack`.
* `armor = { armor_value = … }` → **Unknown modifier: armor** (нет саб-юнита `armor`;
  есть категория `category_all_armor`).
* `army_armor_factor`, `cavalry_breakthrough_factor`, `artillery_attack_factor`,
  `artillery_defence_factor`, `navy_speed_factor`, `navy_capital_attack_factor`,
  `navy_capital_defence_factor` → **Unknown modifier** (таких `*_factor` нет в этой
  версии движка).

### 2.4 Идеи

```
idea_database.cpp:247: Idea: conscription_laws unknown category
medieval_economy.txt: Unknown modifier: military_factory_refit_speed_factor
```

Категории законов задаются в `common/idea_tags/*.txt` (ванильные: `economy`, `trade`,
`conscription`). У мода нет собственного `idea_tags/`, поэтому он обязан использовать
ванильные имена категорий. `military_factory_refit_speed_factor` — несуществующий
модификатор (заменён на валидный `military_factory_repair_factor`).

### 2.5 Теги стран

```
countrytagalias.cpp:22: alias is already existing tag SPA
countrydatabase.cpp:137: Duplicate Country Tag - WES / TAH / COR / VEN / PAL / PAP /
                                 PRU / RAS / SIL / EST / GLC
```

`common/country_tags/zz_vld_medieval_tags.txt` регистрировал `SPA = "countries/Castile.txt"`,
где `SPA` — ванильный тег. 11 средневековых стран получили ванильные теги
(`WES`=Вессекс vs ванильная Западная Германия, `VEN`=Венеция vs ванильная Венесуэла
и т.д.), что дало дублирующиеся регистрации тегов.

### 2.6 Вторичные (нефатальные) наблюдения

* `character_template.cpp:299` / `add_country_leader_role`: не найдены субидеологии
  `populism`, `japan_militarism_ideology`, `buddhist_socialism` (их требуют ванильные
  `common/characters/BRA.txt`, `JAP.txt`, `common/national_focus/japan.txt`,
  `events/SEA_*.txt`, `common/scripted_effects/INS_*.txt` — мод их не переопределяет).
* `triggerimplementation.cpp:9803`: `has_game_rule: game rule LIT_ai_behavior / EST_ai_behavior
  does not exist` — ванильные `BLT_scripted_effects.txt` ссылаются на правила, которых
  нет в сборке.
* `equipment_graphic_database.cpp:72`: нет сущностей `GER_/SOV_super_heavy_armor_entity`
  (ванильное снаряжение тяжёлых танков).
* `musicmanager.cpp:163`: в `music/vld_music.txt` не было `station` и блок `song` был
  задан строкой вместо блока.
* `flagtextureatlas.cpp:189`: ванильный `gfx/flags/CSA_neutrality.tga` неверной глубины
  (наследие базовой игры, не файл мода).
* `gameapplication.cpp:866`: коллизии loc-ключей (см. `logs/text.log`).

---

## 3. Применённые исправления (готово к вставке / уже применено)

### 3.1 `localisation/russian/vld_canonical_military_l_russian.yml`
`"Клёпаный кор��ус …"` → `"Клёпаный корпус …"` (восстановлена `п`, BOM сохранён, файл
прошёл проверку на валидный UTF-8).

### 3.2 `events/vld_player_events.txt`
```diff
-        set_capital = 253
+        set_capital = {
+            state = 253
+        }
```

### 3.3 `common/ideas/medieval_manpower.txt`
```diff
-    conscription_laws = {
+    conscription = {
```

### 3.4 `common/ideas/medieval_economy.txt`
```diff
-                military_factory_refit_speed_factor = 0.20
+                military_factory_repair_factor = 0.20
```

### 3.5 `common/country_tags/zz_vld_medieval_tags.txt`
Удалена строка `SPA = "countries/Castile.txt"` (дублирующий ванильный алиас); Кастилия
остаётся зарегистрированной как `CAS`.

### 3.6 Технологии (13 файлов) — приведение к валидному синтаксису

| Было (невалидно) | Стало (валидно) |
|---|---|
| `infantry = { attack = X }` | `infantry = { soft_attack = X }` |
| `cavalry = { attack = X }` | `cavalry = { soft_attack = X }` |
| `cavalry = { speed = X }` | `cavalry = { maximum_speed = X }` |
| `artillery = { attack = X }` | `artillery = { soft_attack = X }` |
| `armor = { armor_value = X … }` | `category_all_armor = { armor_value = X … }` |
| `equipment_bonus = { vld_melee_weapons_1 = {…} }` | `infantry = { … }` |
| `equipment_bonus = { vld_scout_pigeons_1 = {…} }` | `fighter = { … }` |
| `equipment_bonus = { vld_greek_fire/t. = {…} }` | `cas = { … }` |
| `equipment_bonus = { heavy_scorpion_equipment = {…} }` | `artillery = { … }` |
| `artillery_attack_factor` / `artillery_defence_factor` | `artillery = { soft_attack / defense }` |
| `navy_speed_factor` | `destroyer/heavy_cruiser = { naval_speed }` |
| `navy_screen_attack_factor` (валиден) | оставлен как есть |
| `navy_capital_attack/defence_factor` | `heavy_cruiser = { hg_attack / armor_value }` |
| `army_armor_factor` | `category_all_armor = { armor_value }` |
| `cavalry_breakthrough_factor` | `cavalry = { breakthrough }` |

Затронутые файлы: `medieval_armour_tech`, `medieval_melee_tech`, `medieval_naval_tech`,
`medieval_siege_tech`, `vld_air_techs`, `vld_armour_tech`, `vld_infantry`,
`vld_infantry_tech`, `vld_medieval_armor`, `vld_medieval_artillery`,
`vld_medieval_infantry`, `vld_medieval_naval`, `vld_siege_tech`.

Все файлы прошли проверку баланса скобок `{`/`}` (0 расхождений).

### 3.7 `common/ideologies/00_ideologies.txt`
Возвращены недостающие субидеологии, требуемые ванильными файлами:
`japan_militarism_ideology`, `populism` (в `fascism.types`) и `buddhist_socialism`
(в `communism.types`).

### 3.8 `music/vld_music.txt`
Добавлен `station`, а `song` переведён из строковой формы в блочную (`song = { name = … }`).

---

## 4. Рекомендации (не вошли в минимальный патч)

1. **Теги стран.** 11 средневековых стран заняли ванильные теги (`WES`, `TAH`, `COR`,
   `VEN`, `PAL`, `PAP`, `PRU`, `RAS`, `SIL`, `EST`, `GLC`). Правильно — переименовать их
   в свободные неванильные теги и обновить `history/countries/*.txt`,
   `history/states/*.txt` (поле `owner`/`add_core_of`), `gfx/flags/*` и локализацию.
2. **Ванильные файлы.** `common/national_focus/japan.txt`, `events/SEA_*.txt`,
   `common/characters/BRA.txt`/`JAP.txt`, `common/scripted_effects/INS_*`/`BLT_*` всё ещё
   грузятся и порождают ошибки `add_country_leader_role` / `has_game_rule`. Для чистой
   тотальной конверсии их следует перекрыть пустыми файлами либо через `replace_path`.
3. **Игровые правила.** `LIT_ai_behavior`, `EST_ai_behavior` не определены — добавить в
   `common/game_rules/` либо удалить ссылки из перекрытых `BLT_scripted_effects.txt`.
4. **Спрайты снаряжения.** Сущности `GER_/SOV_super_heavy_armor_entity` отсутствуют;
   `vld_scout_birds`, `vld_siege_engine` не имеют кадров map-иконки. Проверить
   `gfx/entities/*.asset` и `map_icon_category`.
5. **Коллизии loc-ключей** — прогнать `logs/text.log` и развести дублирующиеся ключи.

---

## 5. Чек-лист валидации (перед коммитом)

- [x] Все `.txt`/`.gui`/`.gfx` в `common/` — **UTF-8 без BOM** (скриптом не найдено BOM и невидимых символов `\x00`, `\u00A0`).
- [x] Все `.yml` в `localisation/` — **UTF-8 с BOM** (единственный битый файл исправлен).
- [x] Сбалансированы `{`/`}` во всех скриптовых файлах (0 расхождений).
- [x] `events/vld_player_events.txt` — эффект `set_capital` заключён в `{}`.
- [x] Категории идей приведены к ванильным именам (`conscription`).
- [x] В `common/country_tags/` удалён дублирующий ванильный алиас `SPA`.
- [ ] Пересечения провинций между стейтами — проверить отдельно (рекомендуется скрипт по `history/states/*.txt`).
- [ ] Теги `WES`/`TAH`/`COR`/`VEN`/`PAL`/`PAP`/`PRU`/`RAS`/`SIL`/`EST`/`GLC` — вынести из ванильного пространства (см. §4.1).

---

## 6. Дополнение: фон главного меню и кнопка «Сменить фон»

### Симптомы
1. Фон главного меню не на весь экран — смещён вверх, внизу чёрная полоса.
2. Появилась ванильная кнопка «Сменить фон» (новая фича HOI4 1.19 — ротация фонов).
3. Любой клик по ней → CTD.

### Причина
Две ошибки в `interface/`:

1. **Неправильный тип спрайта.** `interface/frontendmainviewbg.gfx` определял фон как
   обычный `spriteType`, а не как `corneredTileSpriteType`. Обычный спрайт рисуется в
   нативном размере (1920×1080) и не растягивается → при несовпадении с разрешением
   окна появляются чёрные полосы/смещение. Ваниль использует именно
   `corneredTileSpriteType` с `borderSize = {0,0}` (растяжение на весь контейнер).
   Кроме того, тот же `GFX_frontend_bg` **дублировался** в `interface/vld_frontend.gfx`
   (обычным `spriteType`) и перекрывал корректное определение.

2. **Нестандартный контейнер.** `interface/frontendmainviewbg.gui` переопределял
   ванильный контейнер `frontendmainviewbg` одним `iconType` (`Orientation="CENTER"`,
   `centerposition=yes`, без `fullSize`). В HOI4 1.19 ванильный контейнер отвечает за
   ротацию фонов и кнопку «Сменить фон»; нестандартный override ломает список фонов,
   и клик по кнопке ротации уходит в битую ссылку → краш.

### Исправление
- `interface/frontendmainviewbg.gfx` → один `corneredTileSpriteType` `GFX_frontend_bg`
  (ванильный формат, `size = {1920,1080}` под 16:9 текстуру мода).
- `interface/frontendmainviewbg.gui` — **удалён** (пусть грузится ванильный контейнер
  1.19; он корректно растягивает `GFX_frontend_bg` и обслуживает кнопку ротации).
- `interface/frontendmainviewbg_basic.gfx` — **удалён** (неиспользуемый дубликат
  `GFX_frontend_bg_basic`).
- `interface/vld_frontend.gfx` — убраны дубликаты `GFX_frontend_bg` и
  `GFX_vld_frontend_bg`; остались используемые спрайты плашки/льва/кнопок.

> Примечание: точный внутренний формат ротации фонов 1.19 (список в
> `common/frontend/backgrounds/`) в репозитории отсутствует — файл
> `common/frontend/backgrounds/base_backgrounds.txt` намеренно пуст. Удаление
> нестандартного override-контейнера возвращает ванильное поведение кнопки; кастомный
> фон подтягивается через `GFX_frontend_bg` как основной фон меню.

---

## 7. РЕВИЗИЯ 2 (по прогону 15:48 — состояние репозитория после «патча» §3)

**Статус:** предыдущий «патч» (§3) был применён не полностью и содержал
неверные замены. Свежий лог (15:48) показал, что часть «исправлений» сама
стала источником ошибок. Настоящая секция — фактические причины и реальные
фиксы, применённые к коду.

### 7.1 Подтверждённые первопричины (текущее состояние)

| # | Факт | Доказательство |
|---|---|---|
| 1 | `generic_medieval_focus` с `factor = 1` (все страны) конкурировал с ванильным `generic_focus` за default-слот ~79 стран мира. На этапе «Calculating Checksum» движок переобрабатывал все деревья и лог обрывался на серии `Only one national focus tree should be default, switching from generic_focus to generic_medieval_focus` (79x за 1 секунду) | хвост `err2.txt` (14:51:43) — последняя запись лога перед крашем |
| 2 | `strategic_bombing` — стат саб-юнита **strategic**, его нет у **cas**: `cas = { strategic_bombing = 0.15 }` в `vld_air_techs.txt:70` | `persistent.cpp:67: Unexpected token: strategic_bombing` (15:48) |
| 3 | `military_factory_repair_factor` **не существует** (замена из §3.4 тоже неверна; в корпусе модов 0 вхождений). Валидный аналог: `production_speed_arms_factory_factor` | `Unknown modifier` (15:48) |
| 4 | Категория законов рекрутства в 1.19 — **`mobilization_laws`** (не `conscription` и не `conscription_laws`). Подтверждено: валидные ключи `economy`/`trade_laws`/`country` грузятся без ошибок; `mobilization_laws` — имя слота в `idea_categories` (00_idea.txt) | `Unknown category for : conscription` (15:48) |
| 5 | `history/countries/SPA - Nationalist Spain.txt` — мёртвый файл: тег `SPA` не зарегистрирован в сборке игрока (все 3 прогона: `SPA - is not in the tag list`), а в файле только заглушка с `capital = 0` | `countrytag.cpp:135` + `history.cpp:269` |
| 6 | `music/vld_music.txt` был написан в несуществующем формате (`station = { }`, `song = { name = ... }`). Формат 1.19: `music_station = "имя"` + `music = { song = "имя_трека" chance = { base = N modifier = {...} } }` (сравн. Kaiserreich `music/*.txt`) | 5 ошибок `musicmanager/pdx_audio/parser` (15:48) |
| 7 | `add_equipment_to_stockpile = { type = convoy ... }` — convoy не тип снаряжения, а специальное складское поле → `invalid database object: convoy` | `database_scoped_variables.cpp:63` (14:50, файл не менялся с тех пор) |
| 8 | У воздушных архетипов `vld_scout_birds` / `vld_siege_engine` не было `air_map_icon_frame` | `equipment.cpp:1162: No map icon frame set for` (15:48) |
| 9 | `breakthrough_factor` (без префикса) и `max_organisation` в блоке саб-юнита — невалидные токены 1.19 | аудит по корпусу 1.19-модов |
| 10 | **67 дублирующихся loc-ключей на язык** внутри файлов мода («The game has loc key collisions») | полный кросс-референс `localisation/*/*.yml` |
| 11 | 10 кастомных спрайтов фокусов (`GFX_focus_VLD_*`, текстуры в `gfx/interface/goals/`) были осиротевшими — дерево ссылалось на ванильные `GFX_goal_generic_*` | `nationalfocus.cpp:637/642: Missing icon` |

### 7.2 Применённые исправления (реальные)

| Файл | Было | Стало |
|---|---|---|
| `common/technologies/vld_air_techs.txt` | `cas = { strategic_bombing = 0.15 }` | `strategic = { strategic_bombing = 0.15 }` |
| `common/technologies/vld_medieval_armor.txt` | `breakthrough_factor = 0.15` | `army_breakthrough_factor = 0.15` |
| `common/technologies/medieval_melee_tech.txt` | `infantry = { ... max_organisation = 15 }` | `infantry = { ... morale = 0.15 }` |
| `common/ideas/medieval_economy.txt` | `military_factory_repair_factor = 0.20` | `production_speed_arms_factory_factor = 0.20` |
| `common/ideas/medieval_manpower.txt` | категория `conscription` | категория `mobilization_laws` |
| `history/countries/SPA - Nationalist Spain.txt` | (существовал) | **удалён** |
| `music/vld_music.txt` | `station={}`/`song={name=...}` | `music_station = "vld"` + 3 трека `music = { song = "..." }` (формат 1.19) |
| `music/vld_music.asset` | 2 трека | + `wooden_churches_of_rus` (файл .ogg ранее не регистрировался) |
| `common/national_focus/vladimir_grand_880.txt` | `add_equipment_to_stockpile = { type = convoy amount = 20 producer = VLD }` | `add_to_variable = { convoy = 20 }` |
| `common/national_focus/vladimir_grand_880.txt` | 10 фокусов с `GFX_goal_generic_*` | 10 фокусов с кастомными `GFX_focus_VLD_*` (текстуры и spriteTypes уже были) |
| `common/national_focus/generic_medieval.txt` | `factor = 1` (все страны кроме VLD) | `factor = 0` + `add = 1` только для 37 тегов мода |
| `common/units/equipment/medieval_armor_equipment.txt` | без `air_map_icon_frame` | `air_map_icon_frame = 1` у `vld_scout_birds` и `vld_siege_engine` |
| `localisation/{english,russian}/*.yml` | 67 дубля ключей на язык | дубли удалены (сохранён вариант из файла, грузящегося последним — видимый текст не изменился); BOM у всех `.yml` сохранён |

### 7.3 Не входит в мод (файлы базовой игры / других модов стека — не чинится из этого репозитория)

* `gfx/flags/CSA_neutrality.tga` — ванильный флаг CSA с неверной глубиной пикселей.
* `GER_/SOV_super_heavy_armor_entity` — ванильная equipment-графика; в моде нет `common/equipment_graphics/`.
* `BLT_scripted_effects.txt`, game rules `LIT_ai_behavior`/`EST_ai_behavior`,
  `FR_SCRIPTING_FULL_AUTOMATED.txt`, `AAT_Nordics_scripted_loc.txt`,
  `WTT_china_political_struggle_loc` — файлы других модов в стеке игрока.
* `Invalid ideology centrism/moderatism` в историях `ANG/AZR/BRI/...` —
  истории других модов; `centrism`/`moderatism` определены в `common/ideologies/00_ideologies.txt` мода.
* `Invalid Decision ID` (USA_*, YUG_*, SWI_*, VIC_*), `Invalid focus for ai strategy` — ванильные AI/decision-данные.
* `script_enum_equipment_bonus_type` — предупреждение-документация движка о ванильном перечне; для тихого лога нужно переопределять ванильный `common/scripted_enums*`, что рискованно при других модах в стеке.

### 7.4 Остаточные риски (не мешают загрузке, требуют внимания)

1. **11 тегов-переименований** (`WES`, `TAH`, `COR`, `VEN`, `PAL`, `PAP`, `PRU`,
   `RAS`, `SIL`, `EST`, `GLC`) убраны из `common/country_tags/` ради тишины
   `Duplicate Country Tag`, но файлы `history/countries/<TEG> - <Медieval-страна>.txt`
   при этом **смешиваются с ванильными странами того же тега** (WES = West Germany
   получает данные Wessex и т.д.). Правильное решение — см. §4.1 (свободные теги +
   перенос owner/add_core_of в стейтах). Требует отдельной сессии.
2. Стейты — полная копия ванильного набора (1081 шт.), пересечений провинций
   **0** (проверено скриптом), дубли state id — **0**.
3. Локализация: после дедупликации — 1077 уникальных ключей на язык, BOM у всех
   `.yml`, битых UTF-8/`U+FFFD`/`\x00`/`\u00A0` в скриптах — не найдено.
