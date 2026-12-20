shader_type spatial;
render_mode cull_disabled;
uniform sampler2D soil : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float wet;
uniform float frost;
varying vec3 pos;
void vertex() {
    pos = (MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
    vec2 p = pos.xz;
    vec3 tex = texture(soil,UV).rgb;
    float detail = texture(soil,p*.164).g;
    float edge = abs(p.x+1.5*sin(p.y*.45));
    float grass = smoothstep(.71,1.33,edge+detail*.42-.22);
    float ao = 1.-.65*exp(-length(p-vec2(2.3,1.))*2.8)
                 -.61*exp(-length(p-vec2(-2.,0.))*1.73)
                 -.54*exp(-length(p-vec2(-2.1,3.))*2.5);
    vec3 base = mix(vec3(.34,.24,.16),vec3(.29,.48,.26),grass);
    ALBEDO = mix(tex*base*(.66+detail*.93),vec3(.78,.86,.89),frost*smoothstep(.25,.73,detail))*ao*(1.-.41*wet);
    SPECULAR = wet*.33;
    ROUGHNESS = .98-wet*.58;
}
