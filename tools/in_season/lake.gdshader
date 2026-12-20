shader_type spatial;
render_mode unshaded, fog_disabled;
uniform sampler2D reflection : filter_linear, repeat_disable;
uniform float rain;
uniform float haze;
uniform vec2 impact;
uniform float age = 10.0;
uniform vec3 sun_dir;
varying vec3 pos;
void vertex() {
    pos = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
vec2 rings(vec2 p) {
    vec2 id = floor(p);
    float seed = fract(sin(dot(id,vec2(13.77,51.49)))*1251.8);
    vec2 v = fract(p)-.5;
    float phase = fract(TIME*1.28+seed);
    float delta = length(v)-phase*.45;
    return v*sin(delta*109.)*exp(-abs(delta)*31.)*(1.-phase);
}
void fragment() {
    vec2 p = pos.xz;
    float t = TIME*.78;
    float slow = sin(p.x*3.+p.y*1.7+t);
    float wave = sin(p.y*8.+slow*1.4+t*1.6)+.42*cos(15.*p.y-3.1*p.x-t*2.);
    float fine = cos(p.x*4.8+p.y*27.+2.*wave+t*3.);
    vec2 tilt = vec2(.23*slow+.19*fine,wave*.61+fine*.25);
    if (rain>.01) tilt += 9.*rain*(rings(p*2.5)+rings(p*3.1+vec2(.4,.72)));
    vec2 delta = p-impact;
    float front = length(delta)-age*1.27;
    float wake = sin(front*31.)*exp(-abs(front)*4.)*(1.-smoothstep(.1,3.6,age));
    tilt += delta/max(.01,length(delta))*wake*2.4;
    vec2 uv = vec2(SCREEN_UV.x,1.-SCREEN_UV.y);
    float dist = distance(pos,CAMERA_POSITION_WORLD);
    float glancing = 1.-clamp((CAMERA_POSITION_WORLD.y-pos.y)/dist,0.,1.);
    float fresnel = .23+.72*pow(glancing,4.);
    vec2 bend = tilt*(.023+rain*.016)*clamp(6./dist,.22,1.);
    vec3 mirror = texture(reflection,uv+bend).rgb;
    vec3 deep = mix(vec3(.045,.225,.226),vec3(.12,.37,.34),.45+.22*slow+.14*wave);
    vec3 col = mix(deep,mirror*vec3(.86,.95,.97),fresnel);
    vec3 normal = normalize(vec3(tilt.x*.18,1.,tilt.y*.13));
    vec3 ray = normalize(pos-CAMERA_POSITION_WORLD);
    float highlight = max(0.,dot(reflect(ray,normal),sun_dir));
    col += vec3(1.,.86,.59)*(1.-rain)*(.16*pow(highlight,96.)+.92*pow(highlight,1100.));
    col += vec3(.22,.3,.31)*max(wake,0.);
    ALBEDO = mix(col,vec3(.68,.74,.76),haze*smoothstep(2.,35.,dist));
}
