shader_type canvas_item;

// 1919: a picture printed like an old photograph (sepia, soft contrast, darker corners).
uniform float amount : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	vec4 c = texture(TEXTURE, UV) * COLOR;
	float l = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	vec3 sep = vec3(l * 1.12 + 0.04, l * 0.96 + 0.025, l * 0.72 + 0.01);
	vec2 d = UV - 0.5;
	sep *= clamp(1.0 - dot(d, d) * 0.9, 0.0, 1.0);
	COLOR = vec4(mix(c.rgb, sep, amount), c.a);
}
