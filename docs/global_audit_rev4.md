# Глобальный аудит мода «Владимирская Русь (VIII–XIV вв.)» — ревизия 4

**Дата:** 2026-08-22 · **Ветка:** `arena/01a029d5-vlr`
**Метод:** построчный аудит всех `.txt` / `.gui` / `.gfx` / `.asset` / `.yml` мода
со сверкой по официальной документации Paradox (hoi4.paradoxwikis.com):
Technology / Unit / Idea / Decision / Cosmetic tag / Modifiers / Event modding.

---

## 0. Итог

| Метрика | Значение |
|---|---|
| Файлов скриптов/локализации проаудировано | ~230 (без 1081 ванильных стейтов) |
| Ошибок-токенов («Unknown modifier/token») найдено и исправлено | 6 |
| Оборванных ссылок (ideas / events / focuses / oob / sprites / cosmetic) | 2 исправлено, 0 осталось |
| Невалидных значений `graphical_culture_2d` | 29 исправлено |
| Дублей loc-ключей внутри одного языка | **0** |
| Дублей ID (технологии / снаряжение / батальоны / теги / идеи) | **0** |
| Дисбаланс скобок `{}` | **0** |

Мод **синтаксически валиден** и не содержит внутренних обрывов ссылочного графа.
Остаётся один архитектурный дефект (см. §3) и анахроничный контент (§4), которые
требуют отдельной большой сессии и не влияют на загрузку в штатном сценарии.

---

## 1. Исправления, внесённые в этой ревизии

### 1.1. Причина падения после правок веток изучения (коммит `a78f643`)

`common/technologies/vld_air_techs.txt` — технология `vld_tech_trebuchet_1150`
содержала невалидный ключ саб-юнита:

```diff
- strategic_bomber = { air_bombing = 0.15 }
+ cas = { air_bombing = 0.15 }
```

`strategic_bomber` не является модификатором саб-юнита (движок пишет
`Unknown modifier: strategic_bomber`). Требушет по конструкции — снаряжение типа
**CAS** (архетип `vld_siege_engine` = `type = cas`, у `vld_trebuchet_equipment_1`
уже задан `air_bombing`), поэтому бонус бомбового удара вешается на `cas`.

Попутно устранены дублирующиеся ключи (портят хэш-граф контрольной суммы):
- `medieval_armor_equipment.txt`: `resources = { steel = 2 steel = 2 }` → `steel = 4`
- `medieval_melee_tech.txt`: два `soft_attack` в одном блоке
- `medieval_naval_tech.txt` / `medieval_siege_tech.txt`: два подряд блока
  `heavy_cruiser` / `artillery` → один блок

### 1.2. Невалидные 2D-графические культуры (29 файлов)

`graphical_culture_2d` с суффиксом `_gfx_2d` — не существует (валидные имена
`western_european_2d`, `eastern_european_2d`, `middle_eastern_2d`, `asian_2d`).
Исправлено в 29 странах (`common/countries/*.txt`).

### 1.3. Невалидные модификаторы идей

| Файл | Было | Стало | Обоснование |
|---|---|---|---|
| `ideas/medieval_manpower.txt` | `max_organisation = 15` | `army_org = 15` | `max_organisation` — стат саб-юнита, не модификатор страны; валиден `army_org` |
| `ideas/vladimir_ideas.txt` | `license_purchase_cost = -0.15` | `license_purchase_cost_factor = -0.15` | в движке только форма с `_factor` |
| `ideas/vld_focus_ideas.txt` | `monthly_population = 0.15` | `conscription_factor = 0.15` | `monthly_population` — «мёртвый» унаследованный модификатор без видимого эффекта; для «житницы» корректен призывной фактор |

### 1.4. Оборванные ссылки графики

- `interface/vld_portraits.gfx`: добавлен недостающий спрайт
  `GFX_idea_portrait_VLD_designer_degtyarev` (текстура существовала, спрайт — нет;
  персонаж `VLD_designer_kolesov` ссылался на несуществующий спрайт → пустой портрет).

### 1.5. Косметический тег «Белокаменной Руси»

`set_cosmetic_tag = VLD_WHITE_STONE_EMPIRE` (фокус `VLD_all_russian_tsardom` и
событие `vld_event.40`) не имел цветового определения. Создан
`common/countries/cosmetic.txt` с цветом `rgb { 212 175 55 }`. Локализация
(`VLD_WHITE_STONE_EMPIRE{, _DEF, _ADJ}`) уже была.

### 1.6. Дубли ванильных opinion-модификаторов

`common/opinion_modifiers/vld_opinions.txt` переопределял ванильные `positive_50`
и `negative_50` (→ warning «duplicate opinion modifier» + риск рассинхрона хэша).
Оставлены только кастомные `vld_tsargrad_friendship`, `vld_veche_anger`,
`negative_30`.

---

## 2. Что проверено и подтверждено как валидное

- **Модификаторы** стран во всех идеях/технологиях/решениях сверены со списком
  Modifiers (Country scope): `army_*_factor`, `cavalry_*_factor`, `breakthrough_factor`,
  `army_org`, `army_morale_factor`, `conscription{, _factor}`, `min_export`,
  `production_speed_infrastructure_factor`, `convoy_escort_efficiency`,
  `shore_bombardment_bonus`, `experience_loss_factor`, `justify_war_goal_time` и т.д. — валидны.
- **Категории законов** идей: `economy`, `trade_laws`, `mobilization_laws` — корректны
  (ванильные law-группы).
- **Ссылки**: все `enable_equipments` / `enable_subunits` / `leads_to_tech` / `need` /
  `archetype` / `parent` / `add_ideas` / `country_event` / `load_oob` / фокусы и идеи
  букмарков / `recruit_character` / `set_technology` — разрешаются в существующие объекты.
- **Спрайты**: все `GFX_*`, используемые в коде, определены в `interface/*.gfx`
  (после правки 1.4); все `texturefile` указывают на существующие `.dds`.
- **Локализация**: 1227 уникальных ключей на язык, **0 дублей** внутри языка,
  у всех `.yml` корректный UTF-8 **с BOM**, битых байт/`U+FFFD` нет.
- **Теги мода** (`common/country_tags/zz_vld_medieval_tags.txt`): 38 уникальных, без дублей.
- **Синтаксис**: баланс скобок `{}` = 0 расхождений по всем скриптам.

---

## 3. Архитектурный дефект (ТРЕБУЕТ отдельной сессии) — коллизии тегов стран

43 файла `history/countries/*.txt` используют **ванильные** теги, не зарегистрированные
в `common/country_tags/` мода: `ALB, ARM, BUL, COR, CRO, DEN, EST, FRA, GEO, GER, GLC,
GRE, HOL, IRE, ITA, LAT, LUX, PAL, PAP, POR, PRC, PRU, RAJ, RAS, ROM, SCO, SER, SIL,
SOV, SPR, SWI, TAH, TIB, TUR, VEN, WES, YUG` и др.

Следствие: средневековые страны **перекрывают ванильные** того же тега
(`WES`=Вессекс ↔ Западная Германия, `VEN`=Венеция ↔ Венесуэла, `TAH`=Саманиды ↔ Таити…),
что даёт `Duplicate Country Tag` и смешивание данных на карте мира.

**План миграции** (по одной стране за раз, с прогоном игры после каждого шага):
1. Подобрать свободный неванильный тег (3 буквы, не входит в ванильный набор и не занят).
2. Переименовать `history/countries/<OLD> - <Name>.txt` → `<NEW> - <Name>.txt`.
3. Добавить `<NEW> = "countries/<Name>.txt"` в `common/country_tags/` и переименовать
   файл цвета `common/countries/<Name>.txt` при необходимости.
4. Переименовать флаги `gfx/flags/<OLD>{,_<ideology>}.tga` → `<NEW>...` (все варианты +
   `medium/` + `small/`).
5. Обновить `owner` / `add_core_of` / `controller` в `history/states/*.txt`.
6. Обновить локализацию `<OLD>`, `<OLD>_DEF`, `<OLD>_ADJ` (и `_<ideology>` варианты).
7. Обновить ссылки в `common/bookmarks`, `common/national_focus`, `common/ai_strategy`,
   `events/`.

Рекомендация: выполнить это **до** публикации как total conversion — иначе в
лагере мира останутся ванильные державы с данными Средневековья.

---

## 4. Анахроничный контент (рекомендация к удалению)

`events/Vladimir_events.txt` (40 событий, namespace `vld_event`) — наследие
ранней 1936-версии мода: СССР, танки, «забастовка трамвайщиков», пакт
Молотова–Риббентропа, Гражданская война в Испании, `date > 1936.x.x`.
В сценарии 880–XIV вв. эти события не сработают до 1936 г., но тематически
противоречат моду. Синтаксически валидны и не роняют игру.

Аналогично — часть персонажей `common/characters/VLD.txt` с «модерновыми» ролями
(`VLD_oprichnik_malyuta` = stalinism, `VLD_commissar_marfa` = stalinism,
`VLD_air_sokol`, `VLD_admiral_ermolay`, tank manufacturer `VLD_designer_kolesov`).
Не влияют на загрузку; требуют редакторского решения.

---

## 5. Шум в логе, не относящийся к этому моду (не чинится из репозитория)

- `GER_/SOV_super_heavy_armor_entity` — ванильная графика снаряжения (нет
  `common/equipment_graphics/` в моде).
- `gfx/flags/CSA_neutrality.tga` — ванильный флаг неверной глубины пикселей.
- `BLT_scripted_effects.txt` → `LIT_ai_behavior`/`EST_ai_behavior` — файл другого мода.
- `musicmanager.cpp` `vld_faceplate` — GUI-компонент кастомной радиостанции
  (нефатально, аналогично TNO/саундтрек-модам).
- `script_enum_equipment_bonus_type` — документационное предупреждение движка.
- «loc key collisions» — внутренних дублей в моде 0, коллизия со стеком/ванилью.
