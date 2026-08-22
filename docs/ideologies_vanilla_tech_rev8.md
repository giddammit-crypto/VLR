# Ревизия 8 — средневековые идеологии + возврат к ванильному дереву технологий

**Дата:** 2026-08-22 · **Ветка:** `arena/01a029d5-vlr`

---

## 0. Что сделано (кратко)

1. **Идеологии государств переименованы под Средневековье** — через локализацию,
   без изменения внутренних ключей движка (это гарантирует отсутствие вылетов).
2. **Ветки развития возвращены к ванильным** — все 18 кастомных файлов технологий
   удалены (это и был источник ошибок/вылетов). Ванильное дерево исследований
   грузится без изменений и лишь **переименовано** под средневековую тематику.
3. **Фокусы Владимирской Руси проверены — все рабочие.**

---

## 1. Идеологии (переименование)

Внутренние ключи движка (`neutrality`, `democratic`, `fascism`, `communism`)
**сохранены** — их переименовывать нельзя (хардкод). Изменены только отображаемые
названия через локализацию.

### Основные идеологии (уже были заданы в `medieval_politics_l_*.yml`)

| Ключ | Английский | Русский |
|---|---|---|
| `neutrality` | Feudal Autocracy | Самодержавие |
| `democratic` | Veche Republic | Вече |
| `fascism` | Militarist Order | Орда |
| `communism` | Communal Theocracy | Община |

### Субидеологии (новый файл `vld_ideologies_l_*.yml`)

| Ключ | EN | RU |
|---|---|---|
| `despotism` | Princely Autocracy | Княжеское самодержавие |
| `oligarchism` | Boyar Duma | Боярская дума |
| `anarchism` | Free Hosts | Вольница |
| `centrism` | Clan Nobility | Родовая знать |
| `moderatism` | Elder Council | Совет старейшин |
| `mod_neutrality` | Appanage Nobility | Удельная знать |
| `conservatism` | Boyar Liberty | Боярская вольность |
| `liberalism` | Merchant Liberty | Посадская вольница |
| `socialism` | Common Folk | Чёрные люди |
| `democratic_opposition` | Veche Opposition | Вечевая оппозиция |
| `fascism_ideology` | War-band Order | Дружинный порядок |
| `nazism` | Horde Order | Ордынский порядок |
| `gen_nazism` | Steppe Host | Степное воинство |
| `falangism` | Warriors | Ратники |
| `rexism` | Voivodeship | Воеводство |
| `emperor_fascism` | Khan's Horde | Ханская орда |
| `japan_militarism_ideology` | Princely Militarism | Княжеский милитаризм |
| `populism` | Rabble | Чернь |
| `marxism` | Communal Equality | Общинное равенство |
| `leninism` | Peasant Truth | Смердская правда |
| `stalinism` | Bailiff Rule | Тиуново правление |
| `anti_revisionism` | Old Faith | Старая вера |
| `anarchist_communism` | Peasant Free Host | Смердская вольница |
| `buddhist_socialism` | Monastic Commune | Монастырская община |

---

## 2. Возврат к ванильному дереву технологий

### Удалено
18 кастомных файлов из `common/technologies/`:
`medieval_armour_tech`, `medieval_fort_tech`, `medieval_industry_tech`,
`medieval_melee_tech`, `medieval_naval_tech`, `medieval_siege_tech`,
`vld_air_techs`, `vld_armour_tech`, `vld_industry`, `vld_infantry`,
`vld_infantry_tech`, `vld_medieval_armor`, `vld_medieval_artillery`,
`vld_medieval_industry`, `vld_medieval_infantry`, `vld_medieval_naval`,
`vld_naval_tech`, `vld_siege_tech`.

Именно эти файлы были источником `Unknown modifier`, битых модификаторов и,
в итоге, крашей на этапе вычисления контрольной суммы.

### Убраны ссылки
Блоки `set_technology = { vld_tech_* = 1 }` удалены из **57** файлов
`history/countries/*.txt` (страны стартуют без технологий — корректно для 880 г.).

### Почему игра не сломается
- `common/technologies` **не** входит в `replace_path` → ванильное дерево
  исследований грузится из базовой игры.
- Средневековые батальоны имеют `active = yes` → доступны без технологий.
- Средневековое снаряжение не закрыто `enable_equipments` → доступно к выпуску.

### Переименование под Средневековье (только локализация)
Новый файл `vld_tech_theme_l_*.yml` переименовывает **категории** исследований:

| Категория | EN | RU |
|---|---|---|
| `infantry_weapons` | Warcraft | Ратное дело |
| `support_weapons` | Support | Поддержка |
| `armor` | Armour & Cavalry | Броня и конница |
| `artillery` | Siegecraft | Осадное дело |
| `air_equipment` | Scouting & Pigeons | Разведка и голуби |
| `naval_equipment` | Shipbuilding | Судостроение |
| `industry` | Crafts & Industry | Ремёсла и промыслы |
| `electronics` | Literacy | Письменность |

Названия вкладок-папок уже были заданы в `medieval_military_l_*.yml`
(Infantry Host & Arms, Siege Engines/Scouts/Greek Fire, River & Sea Flotilla,
Smithies/Bloomeries/Guilds).

> Отдельные названия технологий внутри веток остаются ванильными — по
> договорённости их разработка переносится на позже.

---

## 3. Фокусы Владимирской Руси — проверка

Автоматическая проверка прошла **без единой ошибки**:

- все `add_ideas` → идеи существуют (60 шт.);
- все `country_event = { id = vld_chronicle.* }` → события существуют (14 шт.);
- все `prerequisite = { focus = ... }` и `relative_position_id` → фокусы существуют (45 шт.);
- все кастомные иконки `GFX_focus_VLD_*` → спрайты определены (135 шт.);
- все цели `create_wargoal target = KIE/NOV/VBG/KHZ/PCH/BGR/BYZ` → теги зарегистрированы (57 шт.);
- все ссылки на стейты (`253 = {...}`, `219`, `248`, `252`, `202`) → стейты существуют (1081 шт.).

---

## 4. Попутное исправление

Устранён дубль loc-ключей `SRB_neutrality`/`SRB_neutrality_DEF`, оставшийся после
консолидации Сербии в Рашку (ревизия 6): в `medieval_world` остались «сербские»
ключи, а канонические «рашские» — в `medieval_realms`. Дубль удалён,
`SRB_neutrality_ADJ` добавлен в `medieval_realms`.

---

## 5. Верификация

| Проверка | Результат |
|---|---|
| Баланс скобок `{}` по всем скриптам | **0 расхождений** |
| Висячие ссылки на удалённые технологии / `set_technology` | **0** |
| Дубли loc-ключей (EN + RU) | **0** |
| Основные идеологии заданы | да |
| Субидеологии заданы | да |
| Фокусы VLD резолвятся | да (0 ошибок) |

---

## 6. Рекомендация

Обязателен первый запуск мода (solo, без других модов). Если в `error.log`
появятся новые строки — пришлите лог, продолжу по остатку.
