shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform vec4 pigment : source_color;
uniform bool blade;
uniform float wet;
uniform float frost;
varying float exposure;
void vertex() {
    vec3 p = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
    float gust = sin(.81*p.x + p.z*.68 + TIME*1.4) + .52*sin(2.31*p.x + TIME*2.6);
    float flutter = sin(7.*p.z+TIME*4.2+p.x*4.);
    float weight = blade ? smoothstep(0.,.18,p.y) : 1.;
    float field = sin(1.82*p.x + 1.17*p.z + .6*sin(p.z*3.1));
    if (blade) {
        gust *= .68+.36*field;
        VERTEX.z += weight*.021*sin(1.31*p.z+TIME*1.7+gust);
    }
    VERTEX.x += weight * (.025*gust+.005*flutter)*(1.+wet);
    VERTEX.y += weight * .007*flutter;
    exposure = blade ? mix(.24,1.18,weight)*(.97+.18*field) : .84+.15*flutter;
}
void fragment() {
    vec3 color = mix(pigment.rgb,vec3(.72,.8,.84),frost);
    ALBEDO = color * exposure * (1.-wet*.24);
    ROUGHNESS = mix(.73,.34,wet);
    SPECULAR = .16 + wet*.23;
    if (!FRONT_FACING) NORMAL = -NORMAL;
}
void light() {
    float facing = dot(NORMAL,LIGHT);
    float wrap = max(0.,(facing+.32)/1.32);
    float through = max(0.,-facing)*pow(max(0.,dot(-LIGHT,VIEW)),3.);
    DIFFUSE_LIGHT += LIGHT_COLOR*ATTENUATION*(vec3(wrap)+vec3(1.,.76,.37)*through*1.65)/PI;
}
