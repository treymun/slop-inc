shader_type canvas_item;
render_mode unshaded;
// Keep the relief of the ivory miniatures on both sides of a purchase.
// A single colour multiplication used to crush the detail of dark stamps.
varying vec4 stamp;
void vertex() {
    stamp=COLOR;
}
void fragment() {
    vec4 figure=texture(TEXTURE,UV);
    vec2 h=TEXTURE_PIXEL_SIZE*3.8;
    float relief=texture(TEXTURE,UV-h).r-texture(TEXTURE,UV+h).r;
    float ink=clamp((.85-figure.r)*.45+relief*.52,.0,.48);
    float light=smoothstep(.23,.64,stamp.r+stamp.g*.41);
    vec3 white=stamp.rgb*(1.-ink);
    vec3 dark=mix(stamp.rgb,vec3(.76,.68,.52),ink*.78);
    COLOR=vec4(mix(dark,white,light),stamp.a*figure.a);
}
