shader_type sky;
uniform vec3 sun_dir;
uniform float cloud_cover = 0.0;
float hash(vec2 p) {
    vec3 q = fract(p.xyx * vec3(.1031,.1030,.0973));
    q += dot(q, q.yzx + 33.33);
    return fract((q.x+q.y)*q.z);
}
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f*f*(3.0-2.0*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}
void sky() {
    vec3 ray = EYEDIR;
    float y = max(ray.y,.015);
    float d = distance(ray,sun_dir);
    vec3 horizon = mix(vec3(.99,.82,.65),vec3(.81,.88,.91),smoothstep(.12,1.6,d));
    vec3 col = mix(horizon,vec3(.17,.41,.64),smoothstep(.02,.85,pow(y,.64)));
    vec2 p = ray.xz / (y+.05)*vec2(1.7,3.5)+TIME*.003;
    float f = 0.0;
    float weight = .52;
    for (int i=0;i<6;i++) {
        f += weight*noise(p);
        p = mat2(vec2(1.7,1.13),vec2(-1.13,1.7))*p;
        weight *= .49;
    }
    col = mix(col,horizon,smoothstep(.4,.78,f)*.76);
    col += vec3(1.,.72,.43)*(.32*exp(-5.*d)+.42*exp(-21.*d)+1.-smoothstep(.013,.016,d));
    COLOR = mix(col,vec3(.45,.54,.62)+f*.32,cloud_cover);
}
