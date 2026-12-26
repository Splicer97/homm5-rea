shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform sampler2D craft : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D weather : filter_linear_mipmap, repeat_enable;
varying vec3 p;
varying vec3 local_n;
void vertex(){
    p = VERTEX;
    local_n = NORMAL;
    if(COLOR.a > .90 && COLOR.a < .94 && COLOR.g < .52){
        float flicker=sin(TIME*6.+p.x*3.+p.z*2.);
        VERTEX.y+=.21*flicker;
        VERTEX.x+=.12*sin(TIME*4.+p.y*2.);
    }
    if(COLOR.a < .40){
        VERTEX.xz += vec2(.10,.055)*sin(TIME*1.6+p.z*.55+p.y*.34);
    }
}
void fragment(){
    vec3 c=COLOR.rgb;
    vec2 st=p.xz+p.y*vec2(.65,1.2);
    vec3 n=abs(local_n);
    vec2 plane=n.y>.81?p.xz:vec2(n.x>n.z?p.z:p.x,p.y);
    vec3 wear=texture(weather,st*.083).rgb;
    float patina=.67+.58*wear.r;
    float brass=smoothstep(.35,.68,c.r-c.b);
    float lamp=smoothstep(.84,.98,c.g)*smoothstep(.88,.98,max(c.r,c.b));
    vec3 base=pow(c,vec3(2.2));
    float emboss=0.;
    // Alpha tags are authored in districts.py and by the terrain builder.
    if(COLOR.a < .40){
        float leaf=texture(weather,st*.18).b;
        base*=mix(vec3(.39,.49,.5),vec3(1.48,1.36,.98),leaf);
        base+=vec3(.079,.058,.009)*smoothstep(.56,.88,leaf);
        emboss=leaf;
    } else if(COLOR.a < .5){
        float soil=texture(weather,st*.043).g;
        float paver=texture(craft,p.xz*.052).r;
        float garden=1.-smoothstep(.28,.65,soil+.25*(paver-.5));
        base=mix(vec3(.32,.26,.18)*(.19+1.21*paver),vec3(.055,.107,.041)*(.31+1.17*wear.b),garden);
        emboss=mix(paver,wear.b,garden);
    } else if (COLOR.a < .7) {
        // Glaze follows each slope, including shallow eaves and hipped ends.
        vec2 axis=n.x>n.z ? vec2(sign(local_n.x),0.) : vec2(0.,sign(local_n.z));
        vec2 uv=vec2(dot(p.xz,vec2(axis.y,-axis.x)),p.y-.45*dot(p.xz,axis));
        float tile=texture(craft,uv*vec2(.13,.14)).g;
        patina*=.37+1.42*tile;
        base+=vec3(.034,.078,.073)*smoothstep(.52,.9,tile);
        emboss=tile*1.35;
        brass=0.;
    } else if(COLOR.a < .76) {
        // Natural stone is separate from the cut blocks on the city walls.
        float crag=texture(weather,plane*.133).r;
        base*=.43+crag;
        base=mix(base,vec3(.083,.138,.052),smoothstep(.38,.78,wear.g)*n.y);
        emboss=crag;
    } else if(COLOR.a < .88) {
        float block=texture(craft,plane*vec2(.082,.106)).r;
        patina*=.19+1.43*block;
        base*=mix(vec3(.71,.81,.94),vec3(1.26,1.16,.94),wear.g);
        emboss=block*1.15;
    } else if(COLOR.a < .90) {
        // Brocade on banners and battened sails.
        vec2 weave=plane*vec2(4.,5.);
        float motif=sin(weave.x+weave.y)*sin(weave.x-weave.y);
        base+=vec3(.11,.06,.012)*smoothstep(.76,.97,motif);
        brass=0.;
    } else if(COLOR.a > .95 && COLOR.a < .98) {
        // Moving caustics on the shrine pools.
        float ripple=sin(length(p.xz)*5.-TIME*2.+wear.r*2.6);
        base+=vec3(.08,.31,.32)*smoothstep(.78,.99,ripple);
        emboss=ripple*.35;
    } else if (brass>.3) {
        float scroll=sin(plane.y*14.+sin(plane.x*9.)*2.);
        patina*=.88+.23*scroll;
        base=mix(base,vec3(.066,.21,.17),.44*smoothstep(.61,.93,wear.g));
    } else if(c.r>c.g*1.45 && c.r<.76) {
        float lacquer=texture(craft,plane*.18).b;
        patina*=.44+1.13*lacquer;
        emboss=lacquer*.56;
    }
    vec3 normal=FRONT_FACING ? NORMAL : -NORMAL;
    NORMAL=normalize(normal+vec3(dFdx(emboss),dFdy(emboss),0.)*.35);
    ALBEDO=base*patina;
    METALLIC=.46*brass;
    ROUGHNESS=.64-.39*brass;
    EMISSION=ALBEDO*(.054+lamp*.84+brass*.16);
    if (COLOR.a > .90 && COLOR.a < .94) {
        EMISSION=base*(.64+.27*wear.r);
        if(c.g < .52) EMISSION*=1.6+.42*sin(TIME*5.+p.y*4.);
    }
    if (c.g>.73 && c.b>.64 && c.r<.45) {
        float glint=pow(max(0.,dot(normal,normalize(vec3(-.5,.7,.5)))),9.);
        float rim=pow(1.-clamp(dot(normal,VIEW),0.,1.),2.);
        ALBEDO*=.33;
        EMISSION=base*(.32+.34*normal.y+.37*rim)+vec3(1.,.98,.82)*(glint+.17*rim);
        ROUGHNESS=.14;
    }
    float depth=length(VERTEX);
    float air=.086*smoothstep(227.,390.,depth);
    ALBEDO*=1.-air;
    EMISSION+=vec3(.19,.28,.33)*air;
    float haze=smoothstep(99.,160.,length(p.xz*vec2(.8,1.)));
    ALBEDO*=1.-.78*haze;
    EMISSION=mix(EMISSION,vec3(.16,.27,.29),haze*.68);
}
