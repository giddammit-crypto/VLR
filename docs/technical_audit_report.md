# Технический аудит и валидация модификации «Владимирская Русь (VIII–XIV вв.)»

Сквозная проверка цепочки **Снаряжение → Батальон → Технология → Спрайт (GFX)**,
устранение конфликтов связей и синтаксических ошибок.

## Итог валидации

| Метрика | Значение |
|---|---|
| Технологий определено | 77 |
| Единиц снаряжения | 29 |
| Батальонов (sub-units) | 19 |
| Разорванных ссылок (enable/path/prereq/need/archetype) | **0** |
| Несбалансированных скобок / кавычек | **0** |

Автоматический кросс-референс-скрипт проходит без ошибок.

---

## 1. Созданные канонические файлы

### `common/units/equipment/vld_ships.txt` (§3.1)
- Архетипы `vld_lodya_hull`, `vld_dromon_hull` (`is_archetype = yes`, `type = naval`).
- Боевые корабли `vld_lodya_equipment_1` (880, destroyer) и
  `vld_dromon_equipment_1` (950, heavy_cruiser) со ссылкой на архетип.
- У всех `type = naval`, `interface_category = naval`, все поля из §3.1.

### `common/units/ships.txt` (§3.2)
- **Активны**: `destroyer` (ладьи) и `heavy_cruiser` (дромоны) —
  `type = { naval ... }`, `group = ocean_active`, валидные категории.
- Заглушки `light_cruiser`, `battleship`, `battle_cruiser`, `carrier`,
  `submarine` с корректными `type`/`group`/`categories`.
- Флот полностью вынесен из `infantry.txt`.

### `common/technologies/vld_naval_tech.txt` (§3.3)
- `vld_tech_slavic_longship_880` → `vld_tech_byz_dromon_1050`.
- Связи строго через `path = { lead_to_tech = ...; research_cost_coeff = 1 }`.
- Папка `naval_folder`, категория `naval_equipment`.

### `common/technologies/vld_siege_tech.txt` (§3.4)
- `vld_tech_scorpions_880` → `vld_tech_heavy_trebuchet_1150`.
- `enable_equipments = { heavy_scorpion_equipment }` (существующий архетип).
- Бонусы вынесены в `equipment_bonus`, папка `air_techs_folder`.

---

## 2. Устранённые дубликаты и конфликты

| Удалено | Причина |
|---|---|
| `common/technologies/vld_naval.txt` | Дубликат ветки флота; ID заменены каноническими из §3.3 |
| `common/technologies/vld_air.txt` | Дубликат air-ветки (локализационные только ID) |
| `common/technologies/vld_armor.txt` | Дубликат броне-ветки |
| `common/units/equipment/ships.txt` | Замещён `vld_ships.txt`; старые `ship_hull_*`/`vld_boat_1`/`vld_galley_1`/`vld_dromon_1` более не используются ни одним батальоном |

ID `vld_tech_weapons_880` **сохранён** (используется 59 файлами истории стран)
как совместимый псевдоним в `vld_infantry.txt`, с корректными папкой/категорией
и бонусами в `equipment_bonus`.

---

## 3. Исправления чек-листа

### 3.1. Технологии
- `leads_to_tech` → **`lead_to_tech`** (единственный поддерживаемый токен) во
  всех файлах (`vld_air_techs`, `vld_armour_tech`, `vld_infantry_tech`).
- Вложенные `path = { path = { ... } }` повсеместно сведены к одиночному `path`.
- Во все `path` добавлен `research_cost_coeff = 1`.
- Неподдерживаемые прямые модификаторы (`infantry_attack`, `cavalry_attack_factor`,
  `recon_factor`, `coordination_bonus`, `monthly_population`, `soft_attack` и т.п.)
  перенесены в **`equipment_bonus`** или **`sub_unit_modifiers`**.
- Каждой технологии добавлены/проверены `folder` и `categories`.
- Папки канонизированы: `infantry_folder`, `armour_folder` (с **u**),
  `naval_folder`, `air_techs_folder`, `industry_folder`.

### 3.2. Батальоны
- `infantry.txt` содержит только `infantry` и `cavalry`; корабли и техника вычищены.
- Роты поддержки (`artillery`, `engineer`, `recon`) в `support.txt` с
  `type = { ... support }` и `group = support`; все три активны.
- `heavy_scorpion_brigade` переведён в линейную артиллерию
  (`type = { artillery }`, `group = artillery`) в `medieval_subunits.txt`.
- Удалён невалидный токен `category_tanks` (использован `category_all_armor`).
- Все сухопутные батальоны привязаны к `infantry`/`mobile`/`armor`/`artillery`.

### 3.3. Снаряжение
- Всему флоту задан `type = naval`; каждый buildable-юнит ссылается на архетип.
- `interface_overview_category` отсутствует (используются валидные
  `interface_category`).
- Батальоны переориентированы на славянское снаряжение
  (`vld_melee_weapons_1`, `vld_light_cavalry_equipment_1`,
  `vld_heavy_druzhina_equipment_1`, `vld_gulyay_gorod_equipment_1`,
  `vld_support_equipment_1`, `heavy_scorpion_equipment`).

### 3.4. Решения, события, GFX
- Все решения с `modifier = {}` имеют `days_remove`.
- `add_army_experience` / `can_be_banned` / `interface_overview_category` —
  не найдены (используется корректный `army_experience = X`).
- В `interface/vld_technologies.gfx` добавлены спрайты GFX из канонической
  матрицы: `GFX_vld_tech_spears_880_medium`, `GFX_vld_tech_light_cav_medium`,
  `GFX_vld_tech_heavy_cavalry`, `GFX_vld_tech_gulyay_gorod`,
  `GFX_vld_tech_artillery_medium`, `GFX_vld_tech_support_medium`,
  `GFX_vld_tech_naval_medium`, `GFX_vld_tech_dromon_medium` и др.
- Добавлена локализация (EN/RU, UTF-8 BOM) для новых ID флота и осады.

> Все используемые папки технологий — ванильные, поэтому их координатные сетки
> уже существуют в `countrytechnologyview.gui` базовой игры; отдельный
> override-файл интерфейса не требуется.

---

## 4. Каноническая цепочка зависимостей (после аудита)

| Снаряжение | Батальон | Технология | GFX |
|---|---|---|---|
| vld_melee_weapons_1 | infantry / cavalry | vld_tech_spears_880 | GFX_vld_tech_spears_880_medium |
| vld_light_cavalry_equipment_1 | vld_light_cavalry_unit | vld_tech_light_cav_880 | GFX_vld_tech_light_cav_medium |
| vld_heavy_druzhina_equipment_1 | vld_heavy_druzhina_unit | vld_tech_heavy_druzhina_950 | GFX_vld_tech_heavy_cavalry |
| vld_gulyay_gorod_equipment_1 | vld_gulyay_gorod_unit | vld_tech_gulyay_gorod_1250 | GFX_vld_tech_gulyay_gorod |
| heavy_scorpion_equipment | artillery / heavy_scorpion_brigade | vld_tech_scorpions_880 | GFX_vld_tech_artillery_medium |
| vld_support_equipment_1 | engineer / recon | (fort_tech ветка) | GFX_vld_tech_support_medium |
| vld_lodya_equipment_1 | destroyer | vld_tech_slavic_longship_880 | GFX_vld_tech_naval_medium |
| vld_dromon_equipment_1 | heavy_cruiser | vld_tech_byz_dromon_1050 | GFX_vld_tech_dromon_medium |
