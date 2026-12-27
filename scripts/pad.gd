class_name Pad
## keyboard and gamepad together
static var locked := true; static var used := false
static func key(k: Key) -> float: return 1. if locked and Input.is_physical_key_pressed(k) else 0.
static func ax(a: JoyAxis) -> float:
	if not locked: return 0.
	var v := Input.get_joy_axis(0, a); return signf(v) * maxf(0., absf(v) - .14) / .86
static func but(b: JoyButton) -> bool: return locked and Input.is_joy_button_pressed(0, b)
static func move() -> Vector2: return (Vector2(key(KEY_D) + key(KEY_RIGHT) - key(KEY_A) - key(KEY_LEFT), key(KEY_S) + key(KEY_DOWN) - key(KEY_W) - key(KEY_UP)) + Vector2(ax(JOY_AXIS_LEFT_X), ax(JOY_AXIS_LEFT_Y))).limit_length(1.)
static func gas() -> float: return clampf(maxf(key(KEY_W), key(KEY_UP)) - maxf(key(KEY_S), key(KEY_DOWN)) + ax(JOY_AXIS_TRIGGER_RIGHT) - ax(JOY_AXIS_TRIGGER_LEFT), -1., 1.)
static func side() -> float: return clampf(maxf(key(KEY_D), key(KEY_RIGHT)) - maxf(key(KEY_A), key(KEY_LEFT)) + ax(JOY_AXIS_LEFT_X), -1., 1.)
static func jump() -> bool: return key(KEY_SPACE) > 0. or but(JOY_BUTTON_A)
static func hand_brake() -> bool: return key(KEY_SPACE) > 0. or but(JOY_BUTTON_RIGHT_SHOULDER)
static func run() -> bool: return key(KEY_SHIFT) > 0. or but(JOY_BUTTON_LEFT_STICK)
static func duck() -> bool: return key(KEY_CTRL) > 0. or but(JOY_BUTTON_B)
