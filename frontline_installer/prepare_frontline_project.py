#!/usr/bin/env python3
"""Apply the shared Android/mobile input and missing arena handlers to the restored Godot project."""
from __future__ import annotations

import argparse
import re
from pathlib import Path


MOBILE_CONTROLS = r'''extends CanvasLayer

class TouchStick extends Control:
    signal value_changed(value: Vector2)
    var finger_id := -1
    var value := Vector2.ZERO

    func _ready() -> void:
        mouse_filter = Control.MOUSE_FILTER_STOP
        custom_minimum_size = Vector2(184, 184)

    func _gui_input(event: InputEvent) -> void:
        if event is InputEventScreenTouch:
            if event.pressed and finger_id == -1:
                finger_id = event.index
                _update_value(event.position)
                accept_event()
            elif not event.pressed and event.index == finger_id:
                finger_id = -1
                value = Vector2.ZERO
                value_changed.emit(value)
                queue_redraw()
                accept_event()
        elif event is InputEventScreenDrag and event.index == finger_id:
            _update_value(event.position)
            accept_event()

    func _update_value(screen_position: Vector2) -> void:
        var local_position: Vector2 = screen_position
        var radius := minf(size.x, size.y) * 0.36
        value = ((local_position - size * 0.5) / maxf(1.0, radius)).limit_length(1.0)
        value_changed.emit(value)
        queue_redraw()

    func _draw() -> void:
        var center := size * 0.5
        var radius := minf(size.x, size.y) * 0.42
        draw_circle(center, radius, Color(0.025, 0.09, 0.14, 0.68))
        draw_arc(center, radius, 0.0, TAU, 56, Color(0.25, 0.72, 0.9, 0.82), 2.0, true)
        draw_circle(center + value * radius * 0.58, radius * 0.42, Color(0.12, 0.48, 0.66, 0.92))
        draw_arc(center + value * radius * 0.58, radius * 0.42, 0.0, TAU, 48, Color(0.48, 0.86, 1.0, 0.95), 2.0, true)


class TouchLook extends Control:
    signal moved(delta: Vector2)
    var finger_id := -1

    func _ready() -> void:
        mouse_filter = Control.MOUSE_FILTER_STOP

    func _gui_input(event: InputEvent) -> void:
        if event is InputEventScreenTouch:
            if event.pressed and finger_id == -1:
                finger_id = event.index
                accept_event()
            elif not event.pressed and event.index == finger_id:
                finger_id = -1
                accept_event()
        elif event is InputEventScreenDrag and event.index == finger_id:
            moved.emit(event.relative)
            accept_event()


var _player: FrontlinePlayer
var _stick: TouchStick
var _look: TouchLook
var _fire_held := false
var _aim_held := false
var _jump_pending := false
var _pending_look := Vector2.ZERO


func _ready() -> void:
    if OS.get_name() != "Android" and OS.get_name() != "iOS":
        queue_free()
        return

    layer = 30
    process_mode = Node.PROCESS_MODE_ALWAYS
    var root := Control.new()
    root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    root.mouse_filter = Control.MOUSE_FILTER_IGNORE
    add_child(root)

    _look = TouchLook.new()
    _look.anchor_left = 0.46
    _look.anchor_top = 0.12
    _look.anchor_right = 1.0
    _look.anchor_bottom = 0.98
    _look.mouse_filter = Control.MOUSE_FILTER_STOP
    root.add_child(_look)
    _look.moved.connect(_on_look_moved)

    _stick = TouchStick.new()
    _stick.anchor_left = 0.0
    _stick.anchor_top = 1.0
    _stick.anchor_right = 0.0
    _stick.anchor_bottom = 1.0
    _stick.offset_left = 30
    _stick.offset_top = -218
    _stick.offset_right = 214
    _stick.offset_bottom = -34
    root.add_child(_stick)

    var fire := _make_button(root, "ОГОНЬ", Vector2(126, 126), -164, -178, 23)
    fire.button_down.connect(_set_fire.bind(true))
    fire.button_up.connect(_set_fire.bind(false))

    var aim := _make_button(root, "ПРИЦЕЛ", Vector2(92, 60), -166, -254, 13)
    aim.button_down.connect(_set_aim.bind(true))
    aim.button_up.connect(_set_aim.bind(false))

    var reload := _make_button(root, "R", Vector2(72, 58), -258, -112, 12)
    reload.pressed.connect(_reload)

    var jump := _make_button(root, "ПРЫЖОК", Vector2(86, 58), -266, -184, 11)
    jump.pressed.connect(_jump)


func _process(_delta: float) -> void:
    if not is_instance_valid(_player):
        for candidate in get_tree().get_nodes_in_group("players"):
            if candidate is FrontlinePlayer and candidate.local_control:
                _player = candidate
                break

    if is_instance_valid(_player):
        _player.mobile_move = Vector2(_stick.value.x, -_stick.value.y)
        _player.mobile_fire = _fire_held
        _player.mobile_aim = _aim_held
        if _jump_pending:
            _player.mobile_jump = true
            _jump_pending = false
        if _pending_look != Vector2.ZERO:
            _player.mobile_look += _pending_look
            _pending_look = Vector2.ZERO


func _on_look_moved(delta: Vector2) -> void:
    _pending_look += delta


func _set_fire(value: bool) -> void:
    _fire_held = value


func _set_aim(value: bool) -> void:
    _aim_held = value


func _jump() -> void:
    _jump_pending = true


func _reload() -> void:
    if is_instance_valid(_player):
        _player.mobile_reload()


func _make_button(root: Control, caption: String, button_size: Vector2, left: float, top: float, font_size: int) -> Button:
    var button := Button.new()
    button.text = caption
    button.custom_minimum_size = button_size
    button.anchor_left = 1.0
    button.anchor_top = 1.0
    button.anchor_right = 1.0
    button.anchor_bottom = 1.0
    button.offset_left = left
    button.offset_top = top
    button.offset_right = left + button_size.x
    button.offset_bottom = top + button_size.y
    button.focus_mode = Control.FOCUS_NONE
    button.add_theme_font_size_override("font_size", font_size)
    button.add_theme_color_override("font_color", Color("#f0f8fc"))
    button.add_theme_color_override("font_hover_color", Color("#ffffff"))
    button.add_theme_stylebox_override("normal", _button_style(Color(0.035, 0.17, 0.25, 0.88)))
    button.add_theme_stylebox_override("hover", _button_style(Color(0.06, 0.30, 0.42, 0.96)))
    button.add_theme_stylebox_override("pressed", _button_style(Color(0.08, 0.42, 0.56, 1.0)))
    root.add_child(button)
    return button


func _button_style(fill: Color) -> StyleBoxFlat:
    var style := StyleBoxFlat.new()
    style.bg_color = fill
    style.border_color = Color("#58c9ee")
    style.set_border_width_all(2)
    style.set_corner_radius_all(16)
    style.content_margin_left = 8
    style.content_margin_right = 8
    style.content_margin_top = 8
    style.content_margin_bottom = 8
    return style
'''


ARENA_HELPERS = r'''

func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE:
        _toggle_pause()


func _toggle_pause() -> void:
    paused = not paused
    if is_instance_valid(pause_overlay):
        pause_overlay.visible = paused
    if OS.get_name() == "Android" or OS.get_name() == "iOS":
        Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
    else:
        Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if paused else Input.MOUSE_MODE_CAPTURED


func _update_hud() -> void:
    if is_instance_valid(local_player):
        if is_instance_valid(health_label):
            health_label.text = "HEALTH  %03d" % local_player.health
        if is_instance_valid(ammo_label):
            ammo_label.text = "RIFLE  %02d / %03d" % [local_player.ammo, local_player.reserve_ammo]
    if is_instance_valid(room_label):
        room_label.text = "ROOM  %s" % Net.session_code
    if is_instance_valid(players_label):
        players_label.text = "PLAYERS  %d/%d" % [players.size(), Net.MAX_PLAYERS]


func show_toast(message: String, duration: float = 2.0) -> void:
    if not is_instance_valid(toast_label):
        return
    toast_label.text = message
    await get_tree().create_timer(duration).timeout
    if is_instance_valid(toast_label) and toast_label.text == message:
        toast_label.text = ""


func register_kill() -> void:
    kills += 1
    show_toast("ELIMINATION  •  %d" % kills, 1.2)


func _on_peer_connected(peer_id: int) -> void:
    if not get_tree().get_multiplayer().is_server():
        return
    var nickname := "Operator %d" % peer_id
    _spawn_player(peer_id, Net.selected_character, nickname)
    rpc("receive_player", peer_id, Net.selected_character, nickname)


func _on_peer_disconnected(peer_id: int) -> void:
    _remove_player(peer_id)
    if get_tree().get_multiplayer().is_server():
        rpc("remove_remote_player", peer_id)


@rpc("any_peer", "reliable")
func request_roster() -> void:
    if not get_tree().get_multiplayer().is_server():
        return
    var sender := get_tree().get_multiplayer().get_remote_sender_id()
    for peer_id in players.keys():
        var player := players[peer_id] as FrontlinePlayer
        if is_instance_valid(player):
            rpc_id(sender, "receive_player", int(peer_id), player.character_type, player.operator_name)


@rpc("authority", "call_remote", "reliable")
func receive_player(peer_id: int, skin: int, nickname: String) -> void:
    if not players.has(peer_id):
        _spawn_player(peer_id, skin, nickname)


@rpc("authority", "call_remote", "reliable")
func remove_remote_player(peer_id: int) -> void:
    _remove_player(peer_id)
'''


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one target occurrence, found {count}")
    return source.replace(old, new, 1)


def patch_player(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    if "var mobile_move := Vector2.ZERO" not in source:
        source = replace_once(
            source,
            "var hit_flash := 0.0",
            "var hit_flash := 0.0\nvar mobile_move := Vector2.ZERO\nvar mobile_look := Vector2.ZERO\nvar mobile_fire := false\nvar mobile_aim := false\nvar mobile_jump := false",
            "player mobile state",
        )
    source = source.replace(
        "        Input.mouse_mode = Input.MOUSE_MODE_CAPTURED",
        "        if OS.get_name() != \"Android\" and OS.get_name() != \"iOS\":\n            Input.mouse_mode = Input.MOUSE_MODE_CAPTURED",
        1,
    )
    source = replace_once(
        source,
        "    if local_control:\n        _move_local(delta)",
        "    if local_control:\n"
        "        if mobile_look.length_squared() > 0.0:\n"
        "            yaw -= mobile_look.x * MOUSE_SENSITIVITY * 1.5\n"
        "            pitch = clampf(pitch - mobile_look.y * MOUSE_SENSITIVITY * 1.5, -0.62, 0.42)\n"
        "            rotation.y = yaw\n"
        "            camera_pivot.rotation.x = pitch\n"
        "            mobile_look = Vector2.ZERO\n"
        "        if OS.get_name() == \"Android\" or OS.get_name() == \"iOS\":\n"
        "            camera.fov = 61.0 if mobile_aim else 74.0\n"
        "        if mobile_fire:\n"
        "            _try_fire()\n"
        "        _move_local(delta)",
        "player physics mobile controls",
    )
    source = replace_once(
        source,
        "var input_vector := Vector2(horizontal, vertical).normalized()",
        "var input_vector := (Vector2(horizontal, vertical) + mobile_move).limit_length(1.0)",
        "player movement vector",
    )
    source = replace_once(
        source,
        "var speed := SPRINT_SPEED if Input.is_key_pressed(KEY_SHIFT) else BASE_SPEED",
        "var speed := SPRINT_SPEED if Input.is_key_pressed(KEY_SHIFT) or mobile_move.length() > 0.92 else BASE_SPEED",
        "player sprint",
    )
    source = replace_once(
        source,
        "elif Input.is_key_pressed(KEY_SPACE):\n        velocity.y = JUMP_VELOCITY",
        "elif Input.is_key_pressed(KEY_SPACE) or mobile_jump:\n        velocity.y = JUMP_VELOCITY\n        mobile_jump = false",
        "player jump",
    )
    if "func mobile_reload() -> void:" not in source:
        source = replace_once(
            source,
            "func _reload() -> void:",
            "func mobile_reload() -> void:\n    _reload()\n\n\nfunc _reload() -> void:",
            "player reload bridge",
        )
    path.write_text(source, encoding="utf-8")


def patch_arena(path: Path) -> None:
    source = path.read_text(encoding="utf-8")
    source = source.replace("    Input.mouse_mode = Input.MOUSE_MODE_CAPTURED", "    if OS.get_name() != \"Android\" and OS.get_name() != \"iOS\":\n        Input.mouse_mode = Input.MOUSE_MODE_CAPTURED", 1)
    if 'const MUTED := Color("#91a7b9")' not in source:
        source = replace_once(
            source,
            'const ACCENT := Color("#50c6eb")',
            'const ACCENT := Color("#50c6eb")\nconst MUTED := Color("#91a7b9")',
            "arena muted color",
        )
    # Add only missing helpers. The restored arena already implements some
    # of these methods; appending the whole block causes GDScript duplicate
    # function parse errors and prevents both platform exports.
    helper_matches = list(re.finditer(r"(?m)^(?:@rpc[^\\n]*\\n)*func [^\\n]+", ARENA_HELPERS))
    for index, match in enumerate(helper_matches):
        end = helper_matches[index + 1].start() if index + 1 < len(helper_matches) else len(ARENA_HELPERS)
        block = ARENA_HELPERS[match.start():end].strip()
        signature = match.group(0).splitlines()[-1]
        function_name = re.match(r"func ([^(]+)", signature).group(1)
        if re.search(rf"(?m)^func {re.escape(function_name)}\\(", source):
            continue
        source += "\\n\\n" + block + "\\n"
    path.write_text(source, encoding="utf-8")


def patch_project(project: Path) -> None:
    project_file = project / "project.godot"
    source = project_file.read_text(encoding="utf-8")
    entry = 'MobileControls="*res://scripts/mobile_controls.gd"'
    if entry not in source:
        source = replace_once(
            source,
            'Music="*res://scripts/music.gd"',
            'Music="*res://scripts/music.gd"\n' + entry,
            "mobile controls autoload",
        )
    project_file.write_text(source, encoding="utf-8")
    (project / "scripts" / "mobile_controls.gd").write_text(MOBILE_CONTROLS, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True, type=Path)
    args = parser.parse_args()
    project = args.project.resolve()
    if not (project / "project.godot").is_file():
        raise SystemExit(f"Godot project not found: {project}")
    patch_player(project / "scripts" / "player.gd")
    patch_arena(project / "scripts" / "arena.gd")
    patch_project(project)
    print("Applied FRONTLINE Android touch HUD, mobile movement/aim/fire/reload/jump, and completed missing arena handlers.")


if __name__ == "__main__":
    main()
