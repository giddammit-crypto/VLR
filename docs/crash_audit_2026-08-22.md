# Аудит world-setup и точечный фикс CTD «Setting up game / Calculating Checksum»

**Дата:** 2026-08-22 · **Ветка:** `arena/01a02a68-vlr` · **База:** `7b2c1ef` (commit WLD)
**Метод:** построчный аудит БД мода (country_tags → countries → states → OOB →
units/ideologies → scripted-контент → локализация) с кросс-референсом против
`tools/definition_1.14_backup.csv`. Старые логи (`err*.txt`) не использовались
(по инструкции — неактуальны).
**Инструмент повторного прогона:** `tools/fix_world_setup.py` (идемпотентен).

---

## 1. Резюме: первопричины

| # | Дефект | Менеджер движка | Фатальность | Статус |
|---|--------|-----------------|-------------|--------|
| 1 | **342 стейта с `owner = WLD` в топ-уровне блока `state`** вместо `history = { }` | **StateHistory** — читает владельца сценария только из `history`-блока; топ-уровневый `owner` игнорируется → 342 «бесхозных» стейта | **FATAL** — тихий CTD при загрузке (без записи в error.log; симптом задокументирован в сообщении commit WLD) | **ИСПРАВЛЕНО** |
| 2 | **58/58 стран с невалидной столицей**: 17 — море/озеро, 41 — провинция в стейте чужой страны | **CountryManager::SetCapital** — столичная провинция должна быть сухопутной и принадлежать стейту страны | FATAL-кандидат (нулевой стейт у капитолия → падение на агрегации) + нарушение целостности карты | **ИСПРАВЛЕНО** |
| 3 | **10 держав без единого стейта** (CAS, GLV, HRV, KHW, KIM, LIV, RST, SLL, TEU, TUL) | World-сетап: страна без территории | Не краш, но битый мир (0 территории, чужая/море-столица) | **ИСПРАВЛЕНО** (28 переносов) |
| 4 | `ideology = despotism` в 56 файлах стран + 2 в персонажах | **IdeologyDatabase** — `despotism` не является токеном движка HOI4 (существует только в самом файле мода, который не загружается — `common/ideologies` не в `replace_path`) | Высокая (×58 битых ссылок при создании лидеров на world-setup) | **ИСПРАВЛЕНО** → `neutrality` |
| 5 | `democratic` вместо `democracy` в `set_popularities` (57 стран), `ruling_party` (EIR/NOV/VNC) и букамеке (NOV) | Politics-инициализация — невалидный базовый токен | Высокая (шум + игнор значений) | **ИСПРАВЛЕНО** |
| 6 | `set_capital = 253` (без блока) в `events/vld_player_events.txt` | Effect-валидатор («Non assign effect is not enclosed in {}» — см. §2.2 старого разбора) | Средняя (фейл при запуске события vld_player.1) | **ИСПРАВЛЕНО** |
| 7 | `oob = ""` пустая строка у WLD | UnitDatabase/OOB-загрузчик | Низкая | **ИСПРАВЛЕНО** (строка удалена) |
| 8 | Идея-категория `trade_laws` (нет в vanilla `idea_tags`: `economy`, `trade`, `mobilization_laws`, `special_projects`) | IdeaDatabase («Idea: … unknown category» — та же классика, что `conscription_laws` в старых ревизиях) | Средняя | **ИСПРАВЛЕНО** → `trade` |
| 9 | BOM в 1142 `.txt`-скриптах (протокол: скрипты = **UTF-8 without BOM**, локализация = UTF-8 **with** BOM) | Парсер (BOM-токен в первом слове) | Средняя (риск на первой строке файла) | **ИСПРАВЛЕНО** (BOM стёрт; 42 `.yml` не тронуты, BOM на месте) |
| 10 | `ai_strategy: type = unit_ratio id = cavalry` — `id` обязан быть **именем division_template**, а не battalion-type | AIDatabase | Низкая | **ИСПРАВЛЕНО** (строка удалена) |
| 11 | `common/ideologies/00_ideologies.txt`: базовый ключ `democratic` вместо `democracy`, не было `non_aligned`/`neutrality_ideology` | IdeologyDatabase | Низкая (файл сейчас инертен, но приведён к безопасному надмножеству) | **ИСПРАВЛЕНО** |

---

## 2. Фатальный дефект: 342 бесхозных стейта (StateHistory)

**Анатомия.** Commit WLD добавлял владельца так:

```
state={
	owner = WLD #South Sumatra     <- топ-уровень блока state (НЕ читается движком!)
	id = 672
	...
	history = { }                   <- пусто: владельца сценария НЕТ
```

Движок при world-setup заполняет владельца стейта **только** из `history`-блока
(стандартный ванильный формат — `history={ owner = FRA ... }`). Топ-уровневый
`owner` — неизвестный ключ блока `state` и молча отбрасывается. Итог: 342 стейта
без владельца → исключение в StateHistory при инициализации мира → **тихий CTD
на «Calculating Checksum» без записи в error.log** — ровно тот симптом, который
описан в сообщении commit WLD и который не был устранён (fix-коммит чинил
«не то место»).

**Патч (применён ко всем 342 файлам, алгоритм в `tools/fix_world_setup.py`,
построчный, с построчной верификацией и баланс-контролем скобок):**

```diff
 state={
-	owner = WLD #South Sumatra
 	id = 672
 	name = "STATE_672"
 	manpower = 2834381
 	...
-	history = { }
+	history = {
+		owner = WLD
+	}
```

**Верификация:** 1081/1081 стейт с владельцем внутри `history`, 0 топ-уровневых
`owner`, 0 дублей state id, скобки сбалансированы.

---

## 3. Столицы: 58/58 стран

До фикса **ни у одной** страны столица не была корректна:

* **17 — море/озеро** (AQI 19, BGR 48, HRE 54, KHZ 225, NOV 218, OGH 617,
  PRM 251, RAD 209, SMO 217, TEU 5, TNG 608, TRK 229, TUL 446, VBG 249,
  VYT 220, WFR 16, WLD 1-озеро) — провинция вне любого стейта;
* **41 — провинция в стейте другой страны** (VLD 253→стейт WSX, BYZ→стейт ETB,
  ABB→стейт SIB, … ) — столица под чужим контролем на старте.

Причина — классическая путаница **id провинции / id стейта** (пример:
`capital = 253` — провинция 253 лежит в стейте 122 (WSX), тогда как стейт 253
принадлежит VLD; события/фокусы/решения мода оперируют **стейтом** 253).

**Правило перестановки (детерминированное):** новая столица = VP-провинция
первого (по id) собственного стейта страны, иначе первая сухопутная провинция
первого собственного стейта. Исключение — **VLD: 6269** (VP стейта 253, стейт
ООБ и цели `set_capital = { state = 253 }`; замысел автора сохранён).

Полная таблица (было → стало): ABB 291→2097, AQI 19→9737, ARN 243→11336,
ASU 171→9764, BGR 48→9617, BUR 21→11834, BYZ 341→9914, CAS 171→885,
DNK 37→6287, DNL 125→408, DRV 199→476, EIR 134→285, ETB 191→10493,
GLV 89→422, GRG 242→9449, GUR 438→4987, HRE 54→9620, HRV 109→6889,
KHZ 225→3520, KIE 202→11670, KHW 408→1614, KIM 402→10312, KIR 330→4801,
KRD 168→3938, LIA 328→4572, LIV 12→9262, LOM 117→819, NNZ 325→1319,
NOV 218→3151, OGH 617→4709, PCH 228→3350, PLB 454→1086, PLC 88→362,
PLK 215→382, PPS 2→9904, PRM 251→11225, PRT 303→12997, RAD 209→11202,
RST 429→8011, SCT 121→6062, SEV 222→9355, SIB 401→6502, SLL 525→1054,
SMN 266→10837, SMO 217→3529, SRB 106→619, TBN 322→8010, TEU 5→3320,
TNG 608→7911, TRK 229→1794, TUL 446→1896, VBG 249→6338, **VLD 253→6269**,
VNC 160→11584, VYT 220→3580, WFR 16→3838, **WLD 1→402** (+ убран `oob = ""`),
WSX 123→12003.

**Верификация:** 58/58 столиц = сухопутная провинция + стейт, принадлежащий
этой стране.

> Столицы подобраны алгоритмически по доступным стейтам — автору предлагается
> по исторической картине перетащить их в «правильные» провинции (например,
> VLD — 6269 уже в стейте 253; у каждой страны таблица её стейтов есть в
> `history/states/`).

---

## 4. Десять держав без территории

CAS, GLV, HRV, KHW, KIM, LIV, RST, SLL, TEU, TUL не имели ни одного стейта.
Применены 28 переносов (только `owner` в `history`-блоке стейта; cores/VP/
здания стейта не трогались; проверено, что столицы доноров не лежат в
переносимых стейтах):

| Держава | Получила стейты | От кого | Обоснование |
|---|---|---|---|
| CAS (Кастилия) | 176 Burgos, 788 Salamanca, 791 Valladolid, 793 Guadalajara | KRD | центр-север Пиренеев (Кордова держала всю Иберию, 38 стейтов) |
| GLV (Галиция-Волинь) | 93 Volhynian, 94 Polesie | WLD | Волинь + Полесье |
| HRV (Хорватия) | 103 Croatia, 109 Eastern Croatia, 104 Bosnia | SRB | Далмация (163) осталась у VNC (Венеция — исторически) |
| KHW (Хорезм) | 823 Karakalpakstan, 830 Bukhara, 831 Khiva, 832 Dashhowuz | SIB | Трансоксияна |
| KIM (Кимаки) | 583 Kazakhstan, 881 Karagandy, 882 Pavlodar | SIB | центральный Казахстан |
| LIV (Ливония) | 190 Kurzeme, 808 Riga, 811 Saaremaa | ETB | Рига/Курзень/Сааремаа |
| RST (Раштрикуты) | 425 Mysore, 427 Hyderabad, 429 Bombay, 983 Deccan States | GUR | Деккан |
| SLL (Силла) | 1030 Gyeongsang, 1031 Chungcheong Jeolla | WLD | юг/центр Кореи |
| TEU (Тевтонский орден) | 784 Ermland-Masuren, 807 Gdynia | WLD | прибалтийское Поморье |
| TUL (Тулуниды) | 1000 East Azerbaijan | SMN | южный Каспий (Табаристан) |

Столицы всех 10 переставлены на VP/первую сухопутную провинцию полученных
стейтов (таблица в §3).

---

## 5. Токены идеологии и политики

* `ideology = despotism` → `ideology = neutrality` (56 стран,
  `common/characters/VLD.txt` — 2 лидера). **Почему:** подидеологии в
  `create_country_leader` должны быть токенами, известными движку; `despotism`
  существует лишь в самом `common/ideologies/00_ideologies.txt` мода, а папка
  **не включена в `replace_path`** → файл не загружается (сканируются только
  ванильная папка), ванильный токен `despotism` отсутствует. «Вкус» деспота
  сохранён через имя/описание лидера; настоящая кастомная подидеология в движке
  HOI4 невозможна (enum фиксирован).
* `democratic` → `democracy`: `set_popularities` (57 стран), `ruling_party`
  (EIR, NOV, VNC), `ideology` блока NOV в `common/bookmarks/the_gathering_of_rus_880.txt`.
* `common/ideologies/00_ideologies.txt`: базовый ключ `democratic` → `democracy`,
  добавлены `neutrality_ideology` и `non_aligned` в `neutrality.types` — файл
  приведён к безопасной надмножеству (на случай, если он будет задействован
  overlay-механизмом; сейчас папка сознательно **не** перекрыта, грузится
  ванильная).

---

## 6. Прочие точечные фиксы

* `events/vld_player_events.txt`:
  ```diff
  -		set_capital = 253
  +		set_capital = {
  +			state = 253
  +		}
  ```
  (стирание правки §3.2 старого разбора произошло при сквоше — возвращено).
* `common/ideas/medieval_trade.txt`: блок категории `trade_laws` → `trade`.
* `common/ai_strategy/steppe_nomads_strategy.txt`: удалён
  `ai_strategy = { type = unit_ratio id = cavalry value = 60 }` — `id` у
  `unit_ratio` обязан быть именем division_template, battalion-type невалиден
  (у PCH/KHZ/TRK вообще нет ООБ — стратегия не имела бы смысла).
* BOM: удалён из **1142** `.txt` (весь скриптовый контент); 42 `.yml`
  локализации не тронуты (UTF-8 **with** BOM — требование к локализации).

---

## 7. Верификация (скрипт, повторный запуск: `python3 tools/fix_world_setup.py`)

* state id 1..1081 без пропусков и дублей; **1081/1081** стейтов с `owner`
  внутри `history`; **0** топ-уровневых `owner`.
* **58/58** столиц: сухопутная провинция + собственный стейт страны.
* 0 вхождений `despotism` / `democratic` / `trade_laws` / голого
  `set_capital = N` в скриптах; `trade = {` на месте.
* Локализация: 1155 ключей на язык, 0 дублей, 0 `U+FFFD`, BOM у всех 42 `.yml`.
* События/фокусы/решения/персонажи/идеи/GFX-спрайты: полная ссылочная
  целостность (13 событий ↔ 13 ссылок; 44 фокуса; 18/18 персонажей;
  10/10 иконок + shine; портреты; dds на месте).
* Скобки `{}` сбалансированы во всех правленых файлах.

---

## 8. Остаточные риски (НЕ устранено — осознанно / невозможно из репо)

1. **DLC-стейты.** Массив стейтов = 1..1081 (копия ванильного сета без DLC).
   Если в игре игрока установлены DLC (La35/GH/MB/AR/LA…), ванильный
   `map/states.csv` 1.19 содержит стейт-id **выше 1081** — у них не будет
   history-файлов → те же «бесхозные стейты» → тот же класс краша.
   **Проверка игроку:** посчитать файлы в `hoi4/game/history/states/`; если
   больше 1081 — докопировать недостающие `N-*.txt` в `history/states/` мода
   (с `owner = WLD` в `history`) либо запускать на базе без DLC.
2. **Dead code (папки не в `replace_path` → не загружаются):**
   `common/units/*` (+`equipment/` — всё средневековое снаряжение/батальоны),
   `common/country_leader/vld_traits.txt` (трейты `vld_grand_prince`,
   `vld_monomakh_heir`, `vld_traditionalist_boyar`, `spiritual_leader`
   **не активны** — лидеры создаются без них, нефатально),
   `common/on_actions/00_vld_on_actions.txt`,
   `common/opinion_modifiers/vld_opinions.txt` (модификаторы
   `vld_veche_anger`, `vld_tsargrad_friendship` не активны),
   `common/frontend/backgrounds/`. Если нужна активация трейтов/модификаторов —
   скопировать ванильный `common/country_leader/00_traits.txt` в мод, добавить
   кастомные трейты и добавить `replace_path = "common/country_leader"`
   (и аналогично для opinion_modifiers — с копией ванильных модификаторов,
   т.к. перекрываемая папка полностью вытесняет ваниль).
3. **`common/technologies` отсутствует в репо** — 77 техников/29 единиц
   снаряжения из `technical_audit_report.md` в гите не были (рабочее состояние
   не закоммитилось). Поэтому ни одна страна не имеет `set_technology`,
   ванильное дерево технологий доступно как есть, а OOB VLD строится на
   ванильных `infantry`/`cavalry`. Система средневековых юнитов — «мёртвый»
   код до её восстановления.
4. **56 из 58 держав без ООБ** (только VLD и WLD-пустота). ИИ-страны смогут
   строить ванильные дивизии только после исследования ванильных техников.
5. **Формат `common/countries/*.txt`** — минимальный (graphical_culture +
   color, без блока `TAG = { name = ... }`). Движок толерантен, но страны
   отображаются под тегом, а не именем. Рекомендуется привести к ванильному
   формату (имена уже есть в локализации).
6. **`common/country_tags` → `cosmetic.txt`**: `VLD_WHITE_STONE_EMPIRE`
   зарегистрирован как цветовая запись, но **не** как тег в
   `zz_vld_medieval_tags.txt` — для полноценного `set_cosmetic_tag`
   (фокус `VLD_all_russian_tsardom`) тег должен быть зарегистрирован как
   `VLD_WHITE_STONE_EMPIRE = "countries/cosmetic.txt"` (нефатально: фокус
   просто не сменит тег).
7. `wld_wilderness` имеет `removal_cost = -1` — проверить в рантайме, что
   идея корректно перманентна (нефатально).

---

## 9. Лидеры стран (аудит + доработка, 2026-08-22)

**Задача:** проверить наличие лидеров у всех держав кроме VLD; при отсутствии —
создать (портреты и имена подготовлены); советников — не создавать (ванильные).

### 9.1. Что найдено

| Группа | Статус до доработки |
|---|---|
| VLD | Лидер есть через `recruit_character = VLD_oleg_veshchiy` (первый `country_leader`-персонаж — Олег Вещий, портрет `GFX_portrait_VLD_oleg`) — не тронут по заданию |
| 39 держав (ABB…WSX) | Лидеры есть: свои тега-портреты из `gfx/leaders/<TAG>/` (40 подготовленных изображений, `portraits_all_countries.gfx`) + исторические имена (реестр `docs/880_ruler_registry.md`) |
| 18 держав (CAS, GLV, HRV, KHW, KIM, LIV, NNZ, PLB, PRT, RAD, RST, SIB, SLL, TEU, TRK, TUL, VYT) + WLD | Лидеры-плейсхолдеры на портретах состава VLD; у **WLD лидера не было вовсе** |

### 9.2. Применено

1. **WLD — создан лидер** (единственная страна без лидера):
   ```
   create_country_leader = {
       name = "Дух Тёмного Леса"
       desc = "Неведомый хранитель диких земель и тёмных болот."
       picture = "GFX_portrait_VLD_bear_mihail"
       expire = "2100.1.1"
       ideology = neutrality
   }
   ```
   (портрет — «медведь», есть готовый `portrait_VLD_bear_mihail.dds`; имя можно
   заменить, в локации WLD-имени нет).
2. **`interface/vld_portraits.gfx`: добавлено 6 spriteType**, чьи dds существовали,
   но определение спрайта отсутствовало (лидеры CAS/KHW/TUL/RAD/SIB/VYT показывали
   бы fallback-лицо): `GFX_portrait_VLD_treasurer_boris`, `_theorist_radomir`,
   `_diplomat_feofan`, `_artillery_demid`, `_raider_lyutobor`, `_bear_mihail`
   (все 1:1 к `gfx/leaders/VLD/portrait_VLD_*.dds`).
3. **`expire = "1960.1.1"` → `"920.1.1"`** у 9 плейсхолдеров (CAS, GLV, LIV, PRM,
   RAD, SIB, TEU, TRK, VYT) — приведено к единому стандарту мода (все остальные
   лидеры expire 920.1.1).
4. **Советники:** у всех 57 держав (кроме VLD) своих советников/персонажей НЕТ.
   По решению — «используем ванильных». Механически это требует одного шага с
   вашей стороны (ванильных файлов в репо нет): скопировать нужные
   `hoi4/game/common/characters/*.txt` (минимум универсальные) в `common/characters/`
   мода — папка уже в `replace_path`, менять дескриптор не нужно. Сами советы
   (`political_advisor` и т.д.) на это не влияют; краша на отсутствие советников
   нет.
5. **Не тронуто:** имена плейсхолдеров (у части — сознательный анахронизм мода:
   «Даниил Галицкий» у GLV, «Фольквин» у LIV, «Герман фон Зальца» у TEU,
   «Кончак» у TRK — см. «Следующая очередь» реестра: под них ещё не готовы
   собственные портреты); cross-маппинг текстур в `vld_portraits.gfx` (у 12
   персонажей VLD полноразмерных dds нет, автор сознательно перераспределил
   имеющиеся лица — все 140 spriteType указывают на существующие файлы).

### 9.3. Верификация

* 58/58 стран имеют лидера (57 × `create_country_leader` + VLD через recruit).
* 49 лидер-спрайтов: определения в `interface/*.gfx` — все на месте, dds — все
  на месте; 140/140 spriteType → существующая текстура.
* `expire = 1960` не осталось.
* Идеологии лидеров — только валидные токены (`neutrality`,
  `fascism_ideology` у LIV/TEU/TRK — осознанно, партия `fascism`).

---

### 9.4. Сгенерированные портреты лидеров (17 шт., 2026-08-22)

Для 17 держав, стоявших на плейсхолдер-портретах состава VLD, созданы собственные
портреты в стиле арт-дирекции мода (масляный реализм, Васнецов/Билибин, тёплое
золото/багрянец; негативный промпт по §3 `art_direction_frontend_and_loading.md`):

| Тег | Файл | Спрайт | Имя лидера |
|---|---|---|---|
| CAS | `gfx/leaders/CAS/portrait_CAS_alfonso.dds` | `GFX_portrait_CAS_alfonso` | Король Альфонсо Мудрый |
| GLV | `gfx/leaders/GLV/portrait_GLV_daniel.dds` | `GFX_portrait_GLV_daniel` | Князь Даниил Галицкий |
| HRV | `gfx/leaders/HRV/portrait_HRV_branimir.dds` | `GFX_portrait_HRV_branimir` | Князь Бранимир |
| KHW | `gfx/leaders/KHW/portrait_KHW_iraj.dds` | `GFX_portrait_KHW_iraj` | Хорезмшах Ирак |
| KIM | `gfx/leaders/KIM/portrait_KIM_kagan.dds` | `GFX_portrait_KIM_kagan` | Каган Кимаков |
| LIV | `gfx/leaders/LIV/portrait_LIV_volkwin.dds` | `GFX_portrait_LIV_volkwin` | Ландмейстер Фольквин |
| NNZ | `gfx/leaders/NNZ/portrait_NNZ_lunshun.dds` | `GFX_portrait_NNZ_lunshun` | Царь Луншунь |
| PLB | `gfx/leaders/PLB/portrait_PLB_narayanapala.dds` | `GFX_portrait_PLB_narayanapala` | Император Нараянапала |
| PRT | `gfx/leaders/PRT/portrait_PRT_kriwe.dds` | `GFX_portrait_PRT_kriwe` | Верховный Жрец Криве |
| RAD | `gfx/leaders/RAD/portrait_RAD_radim.dds` | `GFX_portrait_RAD_radim` | Вождь Радим |
| RST | `gfx/leaders/RST/portrait_RST_krishna.dds` | `GFX_portrait_RST_krishna` | Император Кришна II |
| SIB | `gfx/leaders/SIB/portrait_SIB_taibuga.dds` | `GFX_portrait_SIB_taibuga` | Вождь Тайбуга |
| SLL | `gfx/leaders/SLL/portrait_SLL_hongan.dds` | `GFX_portrait_SLL_hongan` | Король Хонган |
| TEU | `gfx/leaders/TEU/portrait_TEU_hermann.dds` | `GFX_portrait_TEU_hermann` | Герман фон Зальца |
| TRK | `gfx/leaders/TRK/portrait_TRK_konchak.dds` | `GFX_portrait_TRK_konchak` | Хан Кончак |
| TUL | `gfx/leaders/TUL/portrait_TUL_ahmad.dds` | `GFX_portrait_TUL_ahmad` | Эмир Ахмад ибн Тулун |
| VYT | *(в работе — лимит генерации изображений; временно `GFX_portrait_VLD_raider_lyutobor`, спрайт и dds валидны)* | — | Вождь Ходота |

**Формат — по правилам HOI4:** 156×210 px, DDS 32-bit RGBA (masks 0xFF0000/0xFF00/0xFF/
0xFF000000, без fourCC, без mips) — побайтовый заголовок-шаблон взят из ванильного
`portrait_KIE_askold.dds`; размер файла 131 168 байт = как у всех существующих
портретов мода. Спрайты зарегистрированы в `interface/portraits_all_countries.gfx`
(16 `spriteType`), `picture` в 16 файлах `history/countries/` переключено на свои
спрайты.

### 9.5. Быстрая проверка мода (итерация 2026-08-22b) — 18/18 PASS

Баланс скобок во всех .txt (обнаружен и устранён артефакт в
`common/ai_strategy/steppe_nomads_strategy.txt` от правки `unit_ratio` — осиротевшие
`id = cavalry`/`value = 60`/`}`), 58 тегов ↔ history ↔ определения, 1081 стейт с
owner в `history`, 58/58 столиц валидны, 58/58 лидеров, все spriteType → существующие
текстуры, токены (`despotism`/`democratic`/`trade_laws`/голое `set_capital`) чисты,
BOM в .txt = 0, yml (BOM, U+FFFD, дубли) чисты, события/фокусы/персонажи/идеи —
полная ссылочная целостность, OOB VLD в стейте VLD, `err*.txt` удалены.

---

## 10. Порядок приёмки

1. `python3 tools/fix_world_setup.py` — идемпотентный повтор (должен не
   поменять ни одной строки: «пропущено 1081»).
2. Прогон в игре **solo** (без других тоталок в стеке), сценарий 880.
3. Если появятся строки — прислать **новый** error.log: аудит продолжается
   по протоколу (menager → синтаксис → патч → верификация).
