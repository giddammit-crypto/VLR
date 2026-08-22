name = "Владимирская Русь (VIII-XIV вв.)"
tags = {
	"Historical"
	"Map"
	"National Focuses"
	"Technologies"
}
supported_version = "1.19.*"
remote_file_id = "vlr_vladimir_rus_mod"

# Keep the vanilla database loaded for HOI4 1.19. The mod adds medieval
# content on top of it and overrides individual files where necessary.
# Replacing all national focuses while vanilla characters/ideas/MIOs still load
# creates thousands of dangling has_completed_focus references and can crash on
# "Preparing game". Therefore common/national_focus is intentionally NOT a
# replace_path.
replace_path = "gfx/loadingscreens"
replace_path = "music"
replace_path = "common/decisions"
replace_path = "common/decisions/categories"
replace_path = "common/bookmarks"
replace_path = "history/units"
replace_path = "common/ai_templates"
replace_path = "common/ai_strategy"
replace_path = "common/on_actions"
replace_path = "common/scripted_effects"
replace_path = "common/scripted_triggers"
replace_path = "events"
