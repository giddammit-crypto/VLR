# Разбор `error.log` и `text.log` из `e9bb5b1`

**Источник:** `error.log` (26 029 строк) и `text.log` (194 строки), извлечённые
непосредственно из git-объектов коммита `e9bb5b1` (`Add error.log and text.log`).
Логи относятся к запуску HOI4 1.19.

## Исправленные ошибки, влияющие на world setup

### Невалидная идеология лидера — 50 сообщений history + 2 сообщения characters

В логе:

```text
history/countries/VLD - Vladimir.txt:16: create_country_leader:
Invalid ideology neutrality
common/characters/VLD.txt:14: neutrality is not a valid ideology
```

`ruling_party = neutrality` и значение в `set_popularities` используют **группу**
идеологий и остаются верными. Поле `ideology` в `create_country_leader` и
`country_leader` ожидает **подидеологию** из `neutrality.types`. Поэтому 52
ссылки в `history/countries/*.txt` и `common/characters/VLD.txt` заменены на:

```pdx
ideology = neutrality_ideology
```

Этот ключ определён в `common/ideologies/00_ideologies.txt`. Исправление устраняет
ошибки `effectimplementation.cpp:488`/`character_template.cpp:299`, возникавшие
при создании стартовых лидеров.

### Невалидная категория закона торговли

В логе:

```text
Idea: trade unknown category
common/ideas/medieval_trade.txt: Unknown category for : trade
```

Группа law-идей должна иметь ключ `trade_laws`, а не `trade`. Восстановлен блок:

```pdx
ideas = {
    trade_laws = {
        law = yes
        # medieval trade laws
    }
}
```

Также из `vld_industrial_cooperation` удален неподдерживаемый в текущей БД
модификатор `license_purchase_cost_factor`, который порождал отдельное сообщение
`Unknown modifier`.

`tools/fix_world_setup.py` больше не выполняет старую ошибочную замену
`trade_laws -> trade`; повторный запуск скрипта теперь сохраняет корректный ключ.

## Остальные сообщения из лога

Большая часть оставшихся сообщений не указывает на битый файл VLR. Это каскад
vanilla/DLC-контента (`common/on_actions`, `common/operations`,
`common/units/names_divisions`, MIO, raids, faction goals), который ссылается на
удалённые в total conversion теги `GER`, `USA`, `FRA`, `JAP` и т. п. Примеры:

```text
GER - is not in the tag list
Error reading division names group ... unknown tag ... AFG
Unable to find focus tree with ID: german_focus
```

Причина — мод заменяет `common/country_tags`, `history/countries` и
`history/states`, оставляя только средневековые теги. Дополнительный vanilla/DLC
контент загружается после части `replace_path`, поэтому одними новыми
`replace_path` в `descriptor.mod` эти ссылки надёжно не отключить. Такие записи
сильно засоряют лог, но не являются конкретным CTD-исключением из StateHistory.

Есть также диагностические предупреждения `equipment_database.cpp:656` для
`vld_*` equipment: они требуют документационный script enum для бонусов
оборудования и сами по себе не означают несуществующий archetype.

## Проверка патча

Выполнено после изменений:

```bash
python3 tools/fix_world_setup.py
git diff --check
```

Скрипт не внёс повторных изменений; 52 стартовые ссылки лидеров используют
`neutrality_ideology`, а `trade_laws` сохраняется после повторного запуска.
