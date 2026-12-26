shader_type sky;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;
void sky(){
    float h=max(EYEDIR.y,0.);
    vec2 uv=EYEDIR.xz/(h+.16);
    float sun=pow(max(0.,dot(EYEDIR,normalize(vec3(-.95,.72,.33)))),9.);
    vec3 air=mix(vec3(.48,.57,.61),vec3(.045,.15,.32),smoothstep(.0,.51,h));
    float cloud=texture(weather,uv*vec2(.24,.44)).g;
    COLOR=mix(air,vec3(.85,.76,.62),.56*smoothstep(.41,.78,cloud)*smoothstep(.0,.11,h));
    COLOR+=vec3(.82,.56,.27)*sun;
}
