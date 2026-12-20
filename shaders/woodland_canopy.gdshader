shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;

uniform sampler2D atlas : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D veins : hint_normal, filter_linear_mipmap, repeat_disable;
uniform float cutoff = .43;
uniform vec3 autumn_color : source_color;
uniform bool deciduous;
uniform float motion;
uniform float wet;
uniform float snow;
uniform int season;
varying float variation;
varying float shelter;

void vertex() {
    vec3 p = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
    float phase = dot(p.xz, vec2(.65,.29));
    variation = .5+.5*sin(phase*.73+sin(p.y*2.));
    shelter = smoothstep(.2,5.,VERTEX.y);
    float gust = sin(phase + TIME*1.36)+.46*sin(phase*1.7+TIME*2.09);
    float flutter = sin(p.y*5.3+phase*3.+TIME*4.6);
    float bend = motion * mix(.24,1.,shelter);
    VERTEX.x += bend*(gust*.045+flutter*.009);
    VERTEX.z += bend*(gust*.02-flutter*.006);
}

void fragment() {
    vec4 texel = texture(atlas,UV);
    if (deciduous && season==3) discard;
    ALPHA = texel.a;
    ALPHA_SCISSOR_THRESHOLD = cutoff;
    vec3 pigment = texel.rgb;
    if (deciduous && season==0) {
        pigment *= mix(vec3(1.05,1.04,.98),vec3(1.34,1.19,.87),variation);
    } else if (deciduous && season==2) {
        float value = dot(pigment, vec3(.26,.65,.09));
        vec3 gold = autumn_color*clamp(value*2.15,.07,1.25);
        pigment = mix(pigment,gold*(.81+.35*variation),.74+.26*variation);
    }
    float powder = snow*smoothstep(.17,.8,variation*.56+shelter*.51);
    ALBEDO = mix(pigment*(1.-.2*wet), vec3(.81,.89,.96),powder*.91);
    NORMAL_MAP = texture(veins,UV).rgb;
    NORMAL_MAP_DEPTH = .45;
    ROUGHNESS = mix(.81,.4,wet);
    BACKLIGHT = ALBEDO*.19;
    SPECULAR = .24;
}
