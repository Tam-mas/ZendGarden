shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
uniform float motion;
uniform bool bloom=false;
uniform bool stone=false;
uniform float wet;
uniform float snow;
uniform int season;
varying float tip;
varying float patch_tone;

void vertex() {
    vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    tip=smoothstep(0.,.21,VERTEX.y);
    float wave=dot(p.xz,vec2(.65,.29));
    patch_tone=.5+.5*sin(wave+cos(p.z*1.8));
    float gust=sin(wave+TIME*1.36)+.46*sin(wave*1.7+TIME*2.09);
    vec3 bend=vec3(.032,-.008*gust,.013)*gust*motion*tip;
    // Account for the different rotations of each clump.
    if(bloom && season==3) VERTEX.y *= .12;
    if(!stone) VERTEX += transpose(mat3(MODEL_MATRIX))*bend;
}
void fragment() {
    vec3 grass = COLOR.rgb;
    if(season==0) grass *= vec3(1.09,1.14,.94);
    if(season==2) grass = mix(grass,vec3(.69,.46,.16),patch_tone*.59);
    if(season==3) grass = mix(grass,vec3(.42,.35,.22),.6);
    grass *= mix(.52,1.24,tip)*(.9+patch_tone*.22);
    ALBEDO = mix(grass*(1.-wet*.22),vec3(.83,.9,.95),snow*tip);
    ROUGHNESS = .92-wet*.37;
    SPECULAR = .16;
    BACKLIGHT = ALBEDO*.18;
    if(stone){
        ALBEDO=mix(COLOR.rgb*(1.-wet*.26),vec3(.79,.86,.94),snow*smoothstep(.0,.48,tip));
        BACKLIGHT=vec3(0.);
    }
}
