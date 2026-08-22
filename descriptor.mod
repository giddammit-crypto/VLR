name = "Владимирская Русь (VIII-XIV вв.)"
tags = {
	"Historical"
	"Map"
	"National Focuses"
	"Technologies"
}
supported_version = "1.19.*"
remote_file_id = "vlr_vladimir_rus_mod"

# Medieval-only total conversion. The vanilla country database, country
# history and state ownership are fully replaced so only the 57 medieval
# realms are registered and own territory. The rest of the world map remains
# but is unowned wilderness.
replace_path = "common/country_tags"
replace_path = "history/countries"
replace_path = "history/states"
replace_path = "gfx/loadingscreens"
replace_path = "music"
replace_path = "common/bookmarks"
replace_path = "history/units"

# Vanilla country-scoped content references tags that no longer exist in this
# conversion (GER/USA/JAP/SPR/...), producing "unknown country tag" noise and
# dangling focus/trigger references. Each directory is replaced with the mod's
# own medieval-only content (or an empty placeholder where the mod has none).
replace_path = "common/national_focus"
replace_path = "events"
replace_path = "common/characters"
replace_path = "common/decisions"
replace_path = "common/decisions/categories"
replace_path = "common/ai_strategy"
replace_path = "common/ai_templates"
replace_path = "common/ideas"
replace_path = "common/scripted_effects"
replace_path = "common/scripted_triggers"
replace_path = "common/scripted_localisation"
replace_path = "common/autonomous_states"
replace_path = "common/military_industrial_organization"
