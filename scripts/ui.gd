class_name UI extends CanvasLayer
## everything drawn on the screen: small map, big map, chat, prompts, menu
var main: Node; var root := Control.new(); var prompt := Label.new(); var place := Label.new(); var clock := Label.new(); var toast := Label.new(); var log := RichTextLabel.new(); var entry := LineEdit.new(); var mini := Control.new(); var big := Control.new(); var menu := PanelContainer.new(); var speed := Label.new(); var fade := ColorRect.new(); var shop := PanelContainer.new()
var pic: ImageTexture; var zoom := .35; var off := Vector2.ZERO; var mark := Vector3.INF; var route := PackedVector3Array(); var t_place := 0.; var toast_t := 0.; var log_t := 0.; var font: FontFile; var old := ""; var flash := 0.; var red := ColorRect.new(); var bar := Control.new()
const M := 4.0   # metres in one map picture point
func _ready() -> void:
	font = load("res://assets/kit/devanagari.ttf") if ResourceLoader.exists("res://assets/kit/devanagari.ttf") else null; var th := Theme.new(); th.default_font = SystemFont.new(); (th.default_font as SystemFont).font_names = PackedStringArray(["Noto Sans", "Inter", "Cantarell", "sans-serif"]); if font: (th.default_font as SystemFont).fallbacks = [font]
	th.default_font_size = 20; root.theme = th; root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root); var im := Disk.image("res://city/map.jpg"); im.compress(Image.COMPRESS_S3TC); pic = ImageTexture.create_from_image(im)
	_lab(place, 26, Control.PRESET_TOP_LEFT, Vector2(28, 22)); _lab(clock, 18, Control.PRESET_TOP_LEFT, Vector2(28, 58)); _lab(prompt, 21, Control.PRESET_CENTER_BOTTOM, Vector2(-400, -150)); prompt.size = Vector2(800, 60); prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; _lab(toast, 34, Control.PRESET_CENTER_TOP, Vector2(-600, 110)); toast.size = Vector2(1200, 120); toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; _lab(speed, 30, Control.PRESET_BOTTOM_RIGHT, Vector2(-250, -330)); speed.size = Vector2(220, 40); speed.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	var dot := ColorRect.new(); dot.color = Color(1, 1, 1, .55); dot.size = Vector2(4, 4); dot.set_anchors_preset(Control.PRESET_CENTER); dot.position = Vector2(958, 538); dot.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(dot)
	mini.size = Vector2(230, 230); mini.position = Vector2(1920 - 258, 1080 - 258); mini.clip_contents = true; mini.draw.connect(_mini); mini.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(mini)
	log.bbcode_enabled = true; log.scroll_following = true; log.size = Vector2(760, 190); log.position = Vector2(28, 790); log.mouse_filter = Control.MOUSE_FILTER_IGNORE; log.add_theme_constant_override("outline_size", 6); log.add_theme_color_override("font_outline_color", Color(0, 0, 0, .8)); root.add_child(log)
	entry.size = Vector2(760, 44); entry.position = Vector2(28, 1000); entry.placeholder_text = "Talk to Claude... (Enter = send, Esc = close)"; entry.visible = false; entry.text_submitted.connect(func(t): entry.release_focus(); entry.visible = false; main.hold(false); if t.strip_edges() != "": chat("You", t); main.friend.hear(t)); root.add_child(entry)
	big.set_anchors_preset(Control.PRESET_FULL_RECT); big.visible = false; big.draw.connect(_big); big.gui_input.connect(_big_in); root.add_child(big)
	menu.visible = false; menu.position = Vector2(660, 200); menu.custom_minimum_size = Vector2(600, 0); root.add_child(menu); shop.visible = false; shop.position = Vector2(710, 280); shop.custom_minimum_size = Vector2(500, 0); root.add_child(shop)
	red.set_anchors_preset(Control.PRESET_FULL_RECT); red.mouse_filter = Control.MOUSE_FILTER_IGNORE; red.color = Color(.6, 0, 0, 0); root.add_child(red); bar.position = Vector2(1920 - 258, 1080 - 22); bar.size = Vector2(230, 8); bar.mouse_filter = Control.MOUSE_FILTER_IGNORE; bar.draw.connect(func(): bar.draw_rect(Rect2(0, 0, 230, 7), Color(0, 0, 0, .55)); bar.draw_rect(Rect2(1, 1, 2.28 * main.player.life, 5), Color(.35, .75, .35) if main.player.life > 35. else Color(.85, .2, .15))); root.add_child(bar)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT); fade.color = Color(0, 0, 0, 0); fade.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(fade)
func _lab(l: Label, s: int, a: int, p: Vector2) -> void: l.add_theme_font_size_override("font_size", s); l.add_theme_constant_override("outline_size", 7); l.add_theme_color_override("font_outline_color", Color(0, 0, 0, .75)); l.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(l); l.set_anchors_preset(a); l.position = Vector2({Control.PRESET_CENTER_BOTTOM: 960, Control.PRESET_CENTER_TOP: 960, Control.PRESET_BOTTOM_RIGHT: 1920}.get(a, 0), {Control.PRESET_CENTER_BOTTOM: 1080, Control.PRESET_BOTTOM_RIGHT: 1080}.get(a, 0)) + p
func chat(who: String, t: String) -> void: log.append_text("[color=%s]%s:[/color] %s\n" % ["#ffb48f" if who == "Claude" else "#9fd8ff" if who == "You" else "#ffe08a", who, t.replace("[", "(")]); log_t = 14.; log.modulate.a = 1.; main.beep("msg", -12.)
func say(t: String, s := 4.) -> void: toast.text = t; toast_t = s
func busy() -> bool: return entry.visible or big.visible or menu.visible or shop.visible
func _process(d: float) -> void:
	flash = maxf(0., flash - d * 1.6); red.color.a = flash * .32; bar.queue_redraw(); bar.visible = not big.visible
	toast_t -= d; toast.modulate.a = clampf(toast_t, 0, 1); log_t -= d; log.modulate.a = 1. if entry.visible else clampf(log_t / 2., 0, 1); t_place -= d; mini.queue_redraw(); mini.visible = not big.visible
	if big.visible: big.queue_redraw()
	if t_place < 0.:
		t_place = .6; var p: Vector3 = main.player.global_position; var n: String = main.net.name_at(p); place.text = n if n != "" else "Jaipur"; clock.text = "%02d:%02d   ₹%d" % [int(main.sky.hour), int(fmod(main.sky.hour, 1.) * 60), main.money]
		if mark != Vector3.INF:
			if p.distance_to(Vector3(mark.x, p.y, mark.z)) < 25.: mark = Vector3.INF; route = PackedVector3Array(); say("You have arrived.")
			elif route.is_empty() or _off_route(p): route = main.net.route(p, mark, main.player.ride == null)
	speed.text = "%d km/h" % int(absf(main.player.ride.v) * 3.6) if main.player.ride else ""
func _off_route(p: Vector3) -> bool:
	for i in min(route.size(), 40):
		if Vector2(route[i].x - p.x, route[i].z - p.z).length() < 40.:
			if i > 3: route = route.slice(i - 1)
			return false
	return true
func _px(p: Vector3) -> Vector2: return Vector2(p.x + 68 * 256., p.z + 54 * 256.) / M
func _mini() -> void:
	var p: Player = main.player; var c := _px(p.global_position); var yaw := p.cam.global_rotation.y; var z := 1.1 if p.ride and absf(p.ride.v) > 8 else 2.2; var mid := mini.size / 2; mini.draw_set_transform(mid, yaw, Vector2(z, z)); mini.draw_texture(pic, -c, Color(1, 1, 1, .92))
	for i in route.size() - 1: if i < 160: mini.draw_line(_px(route[i]) - c, _px(route[i + 1]) - c, Color(.1, .4, 1), 3. / z)
	mini.draw_circle(_px(main.friend.pos) - c, 5. / z, Color(1, .5, .2)); mini.draw_set_transform(mid, 0., Vector2.ONE); mini.draw_colored_polygon(PackedVector2Array([Vector2(0, -9), Vector2(6, 7), Vector2(0, 4), Vector2(-6, 7)]), Color(.8, .08, .08)); mini.draw_rect(Rect2(-mid, mini.size), Color(0, 0, 0, .6), false, 5.); var nd := Vector2(0, -100).rotated(yaw); mini.draw_string(root.theme.default_font, nd + Vector2(-6, 7), "N", 0, -1, 18, Color(.75, 0, 0))
func toggle_map() -> void: big.visible = not big.visible; off = _px(main.player.global_position); zoom = .9; main.hold(big.visible)
func _big_pos(p: Vector3) -> Vector2: return (_px(p) - off) * zoom + big.size / 2
func _big() -> void:
	big.draw_rect(Rect2(Vector2.ZERO, big.size), Color(.93, .9, .85)); big.draw_set_transform(big.size / 2 - off * zoom, 0., Vector2(zoom, zoom)); big.draw_texture(pic, Vector2.ZERO); big.draw_set_transform(Vector2.ZERO); var f := root.theme.default_font
	for i in route.size() - 1: big.draw_line(_big_pos(route[i]), _big_pos(route[i + 1]), Color(.1, .4, 1), 4.)
	for l in main.city.landmark_info: var q := _big_pos(l.pos); if Rect2(Vector2.ZERO, big.size).has_point(q): big.draw_circle(q, 6, Color(.75, .2, .12)); big.draw_string_outline(f, q + Vector2(10, 6), l.title, 0, -1, 18, 6, Color.WHITE); big.draw_string(f, q + Vector2(10, 6), l.title, 0, -1, 18, Color(.4, .08, .05))
	if zoom > 1.6:
		var n := 0
		for q in main.net.points:
			var a := _big_pos(Vector3(q[0], 0, q[1])); if n < 160 and Rect2(Vector2.ZERO, big.size).has_point(a): n += 1; big.draw_circle(a, 3, Color(.2, .3, .5)); big.draw_string(f, a + Vector2(6, 5), q[3].left(26), 0, -1, 13, Color(.12, .15, .25))
	if mark != Vector3.INF: big.draw_circle(_big_pos(mark), 10, Color(.1, .4, 1))
	big.draw_circle(_big_pos(main.friend.pos), 8, Color(1, .5, .2)); big.draw_string(f, _big_pos(main.friend.pos) + Vector2(11, 6), "Claude", 0, -1, 18, Color(.7, .25, 0)); var y: float = main.player.cam.global_rotation.y; big.draw_set_transform(_big_pos(main.player.global_position), -y); big.draw_colored_polygon(PackedVector2Array([Vector2(0, -14), Vector2(9, 10), Vector2(0, 6), Vector2(-9, 10)]), Color(.8, .05, .05)); big.draw_set_transform(Vector2.ZERO)
	big.draw_rect(Rect2(0, big.size.y - 44, big.size.x, 44), Color(0, 0, 0, .7)); big.draw_string(f, Vector2(24, big.size.y - 15), "Left click: set route    Right click: fast travel by taxi (₹60)    Scroll: zoom    Drag: move    M: close      © OpenStreetMap contributors, Overture Maps", 0, -1, 18, Color.WHITE)
var _drag := false; var _moved := 0.
func _big_in(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP and e.pressed: _z(1.2, e.position)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN and e.pressed: _z(1 / 1.2, e.position)
		elif e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed: _drag = true; _moved = 0.
			else:
				_drag = false; if _moved < 6.: mark = _at(e.position); route = main.net.route(main.player.global_position, mark, main.player.ride == null)
		elif e.button_index == MOUSE_BUTTON_RIGHT and e.pressed: var p := _at(e.position); toggle_map(); main.taxi(p)
	elif e is InputEventMouseMotion and _drag: off -= e.relative / zoom; _moved += e.relative.length()
func _z(k: float, at: Vector2) -> void: var m := off + (at - big.size / 2) / zoom; zoom = clampf(zoom * k, .13, 8.); off = m - (at - big.size / 2) / zoom
func _at(s: Vector2) -> Vector3: var q := (off + (s - big.size / 2) / zoom) * M; return Vector3(q.x - 68 * 256., 0, q.y - 54 * 256.)
func _clear(p: PanelContainer) -> VBoxContainer:
	for c in p.get_children(): p.remove_child(c); c.queue_free()
	var mg := MarginContainer.new()
	for s in ["left", "right", "top", "bottom"]: mg.add_theme_constant_override("margin_" + s, 26)
	p.add_child(mg); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 10); mg.add_child(v); return v
func _btn(v: Container, t: String, f: Callable) -> Button: var b := Button.new(); b.text = t; b.pressed.connect(f); v.add_child(b); return b
func open_shop(title: String, items: Array) -> void:
	var v := _clear(shop); var l := Label.new(); l.text = title; l.add_theme_font_size_override("font_size", 26); v.add_child(l)
	for i in items: _btn(v, "%s   -   ₹%d" % [i[0], i[1]], func(): main.buy(i[0], i[1]); shop.visible = false; main.hold(false))
	_btn(v, "No thanks, just looking", func(): shop.visible = false; main.hold(false)); shop.visible = true; main.hold(true)
func open_garage() -> void:
	var v := _clear(shop); var l := Label.new(); l.text = "Garage: what shall I bring?"; l.add_theme_font_size_override("font_size", 26); v.add_child(l); var g := GridContainer.new(); g.columns = 3; g.add_theme_constant_override("h_separation", 10); g.add_theme_constant_override("v_separation", 10); v.add_child(g); var one: Button = null
	for q in main.GARAGE: var b := _btn(g, q[0], func(): shop.visible = false; main.hold(false); main.deliver(q[1])); b.custom_minimum_size = Vector2(190, 44); one = one if one else b
	_btn(v, "Nothing now", func(): shop.visible = false; main.hold(false)); shop.visible = true; main.hold(true); one.grab_focus()
func toggle_menu() -> void:
	if menu.visible: menu.visible = false; main.hold(false); return
	var v := _clear(menu); var l := Label.new(); l.text = "Jaipur"; l.add_theme_font_size_override("font_size", 38); v.add_child(l); _btn(v, "Resume", toggle_menu); var o: Dictionary = main.opt
	for s in [["Mouse speed", "sens", .4, 3.], ["Volume", "vol", 0., 1.], ["Field of view", "fov", 55., 95.], ["People", "people", 0., 60.], ["Traffic", "cars", 0., 40.], ["Minutes per day", "day", 4., 240.], ["Time of day", "hour", 0., 23.9]]:
		var h := HBoxContainer.new(); var a := Label.new(); a.text = s[0]; a.custom_minimum_size.x = 260; var sl := HSlider.new(); sl.min_value = s[2]; sl.max_value = s[3]; sl.step = (s[3] - s[2]) / 100.; sl.value = main.sky.hour if s[1] == "hour" else o[s[1]]; sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sl.value_changed.connect(func(x): main.set_opt(s[1], x)); h.add_child(a); h.add_child(sl); v.add_child(h)
	var hb := HBoxContainer.new(); v.add_child(hb)
	for q in [["Fast", 0], ["Balanced", 1], ["Best", 2], ["Ray traced", 3]]: var b := _btn(hb, q[0], func(): main.set_opt("quality", q[1]); toggle_menu(); toggle_menu()); b.disabled = o.quality == q[1]
	var hc := HBoxContainer.new(); v.add_child(hc); _btn(hc, "Garage", func(): toggle_menu(); open_garage())
	for q in [["Rain: on" if o.rain > 0. else "Rain: off", func(): main.set_opt("rain", 0. if o.rain > 0. else 1.)], ["View: from behind" if o.outside else "View: through your eyes", func(): main._swap()]]: _btn(hc, q[0], func(): q[1].call(); toggle_menu(); toggle_menu())
	var hw := HBoxContainer.new(); v.add_child(hw); var a2 := Label.new(); a2.text = "You are"; hw.add_child(a2)
	for q in ["arjun", "vikram", "imran", "suresh", "pooja", "sunita", "farida", "kamla"]: var b := _btn(hw, q.capitalize(), func(): main.set_opt("who", q); toggle_menu(); toggle_menu()); b.disabled = o.who == q
	var k := Label.new(); k.text = "On foot:  WASD walk · Shift sprint · Ctrl crouch · Space jump · Left mouse punch · E use, get in\nDriving:  WASD drive · Space handbrake · G horn · R radio · L headlights · E get out\nB garage · M map · T talk to Claude · H call an auto · C first / third person · Esc menu · a gamepad works too"; k.add_theme_font_size_override("font_size", 15); v.add_child(k); _btn(v, "Save and quit", func(): main.save(); get_tree().quit()); menu.visible = true; main.hold(true)
