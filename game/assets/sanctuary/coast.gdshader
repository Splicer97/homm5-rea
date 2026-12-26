shader_type spatial;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;
uniform vec3 centre;
varying vec3 p;
varying vec3 slope;

void vertex(){
    vec2 eye=CAMERA_POSITION_WORLD.xz-centre.xz;
    float along=dot(MODEL_MATRIX[3].xz-centre.xz,eye/max(1.,length(eye)));
    VERTEX.y-=155.*smoothstep(44.,98.,along);
    p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz-centre;
    slope=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}

void fragment(){
    vec3 w=pow(abs(slope),vec3(3.));
    w/=max(dot(w,vec3(1.)),.001);
    vec3 stone=texture(weather,p.zy*.048).rgb*w.x
              +texture(weather,p.xz*.048).rgb*w.y
              +texture(weather,p.xy*.048).rgb*w.z;
    vec3 detail=texture(weather,(p.xz+vec2(.24,.73)*p.y)*.112).rgb;
    float trees=smoothstep(.35,.68,slope.y+.38*(stone.g-.45));
    float forest=max(trees,smoothstep(.046,.083,COLOR.g-COLOR.r));
    vec3 rock=mix(vec3(.062,.099,.12),vec3(.382,.354,.267),stone.r);
    vec3 canopy=mix(vec3(.008,.061,.056),vec3(.086,.203,.096),detail.b);
    vec3 pigment=mix(rock,canopy,forest)*(.36+.83*stone.r+.45*detail.r);
    float depth=smoothstep(103.,258.,length(p.xz));
    float mist=exp(-max(0.,p.y-1.)*.068);
    float fog=clamp(.062+.70*depth+mist*.18,0.,.94);
    vec3 sky=mix(vec3(.082,.216,.247),vec3(.412,.486,.513),depth);
    sky+=vec3(.18,.115,.049)*smoothstep(.12,1.,-p.x/185.);
    ALBEDO=pigment*(1.-fog);
    EMISSION=sky*fog*(.78+.34*stone.g)+vec3(.063,.092,.093)*mist;
    float shore=1.-smoothstep(0.,3.+detail.g*5.,p.y);
    EMISSION=mix(EMISSION,vec3(.013,.094,.116)+.16*depth,shore);
    ROUGHNESS=.96;
}
