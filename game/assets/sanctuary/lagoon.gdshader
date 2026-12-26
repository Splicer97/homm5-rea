shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D currents : filter_linear_mipmap, repeat_enable;
uniform sampler2D reflection : filter_linear, repeat_disable;
uniform bool has_reflection = false;
varying vec2 p;

void vertex() {
    p=VERTEX.xz;
}

void fragment() {
    // The sea is drawn only by the main camera. Two independent wave trains
    // distort the mirrored town, with finer ripples beside the embankment.
    vec3 a=texture(currents, p*vec2(.014,.019)+TIME*vec2(.004,.012)).rgb;
    vec3 b=texture(currents, vec2(p.x-.41*p.y,p.y+.33*p.x)*.033+TIME*vec2(-.008,.016)).rgb;
    vec2 wave=(a.rg-.5)*1.36+(b.rg-.5)*.81;
    float d=length(p*vec2(.748,1.));
    float foam=a.b*.61+b.b*.39;
    float edge=d-74.5+wave.y*.91;
    float shelf=1.-smoothstep(0.,19.,abs(edge));
    float inland=1.-smoothstep(59.,72.,d);
    vec3 sea=mix(vec3(.008,.102,.134),vec3(.008,.257,.244),.73*shelf+.62*inland);
    sea*=.78+.58*foam+.21*wave.y;
    if (has_reflection) {
        vec2 uv=vec2(1.-SCREEN_UV.x,SCREEN_UV.y)+wave*vec2(.009,.021);
        vec3 mirror=texture(reflection,uv).rgb;
        if(!OUTPUT_IS_SRGB) mirror=pow(max(mirror,vec3(0.)),vec3(2.2));
        sea=mix(sea,mirror*vec3(.87,.99,1.),.49+.15*shelf);
    }
    sea+=vec3(.072,.234,.204)*shelf*smoothstep(.35,.8,foam);
    sea+=vec3(.44,.67,.59)*smoothstep(.41,.72,foam)*(1.-smoothstep(.15,2.4,abs(edge)));
    vec2 impact=vec2(abs(p.x)-20.,p.y-23.9)*vec2(.62,1.);
    float ring=length(impact)+.63*wave.x;
    sea+=vec3(.38,.72,.69)*(1.-smoothstep(1.,4.7,ring))*(.44+foam);
    sea+=vec3(.11,.29,.26)*pow(.5+.5*sin(ring*4.-TIME*3.),5.)*(1.-smoothstep(2.,9.,ring));
    float sun=exp(-abs(p.x+.42*p.y+46.)*.025);
    sea+=vec3(1.,.72,.35)*smoothstep(.26,.63,wave.y+.19*wave.x)*sun;
    sea=mix(sea,vec3(.275,.423,.462),smoothstep(116.,285.,d));
    // Match the sky at the far edge of the plane from every orbit angle.
    sea=mix(sea,vec3(.48,.57,.61),smoothstep(235.,556.,d));
    ALBEDO=sea;
}
