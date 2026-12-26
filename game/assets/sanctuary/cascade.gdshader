shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform sampler2D currents : filter_linear_mipmap, repeat_enable;

void fragment() {
    float v=UV.y;
    float x=UV.x+.021*sin(v*8.-TIME*3.)*v;
    vec2 flow=vec2(x*.94,(v-TIME*.58)*.083);
    float threads=texture(currents,flow).b;
    float veil=texture(currents,flow*vec2(.34,.41)+vec2(.56,.13)).b;
    float lace=smoothstep(.22,.74,.62*threads+.38*veil);
    float spray=smoothstep(.72,1.,v+threads*.11)+1.-smoothstep(.0,.27,v);
    vec3 clear=mix(vec3(.016,.203,.229),vec3(.087,.48,.56),veil);
    ALBEDO=mix(clear,vec3(.77,.94,.96),clamp(lace*.78+spray,0.,1.));
    float edge=min(x,1.-x)+.18*(veil-.56)+.079*(threads-.5);
    ALPHA=smoothstep(.0,.115,edge)*(.26+.51*lace+.23*spray);
}
