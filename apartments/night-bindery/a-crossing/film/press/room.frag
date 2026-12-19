#version 330
uniform sampler2D plate;
uniform sampler2D hand;
uniform sampler2D noiseMap;
uniform sampler2D paper;
uniform float frame;
uniform float face;
uniform float time;
uniform float angle;
uniform vec2 energy;
uniform float localFrame;
layout(location=0) out vec4 full;
layout(location=1) out vec4 bloom;

vec2 nv(vec2 p){return texture(noiseMap,p/256.).xy-.5;}
float grain(vec2 p){return texture(noiseMap,p/256.).z-.5;}
float sq(float x){return x*x;}
float ball(vec2 p){return exp(-dot(p,p));}
vec2 pen(vec2 pos,float f){
    vec2 seed=vec2(mod(f*37.,253.),mod(f*7.,251.));
    return 2.85*nv(pos*.019+seed)+2.55*nv(pos*.038-seed)
        +1.85*nv(pos*.084+seed)+.75*nv(pos*.19-seed);
}

vec3 ink(vec2 p,vec3 tint,float lightAmount){
    // A slow hand and a fast nib. A fresh, locally correlated field pulls
    // the centre lines at each exposure. The dry strokes follow other paths.
    vec2 v=vec2(.72*time,-1.06*time);
    vec2 floatAway=2.4*nv(p*.015+v)+2.3*nv(p*.032-v);
    float f=floor(frame*.5);
    vec2 displacement=1.12*mix(pen(p,f),pen(p,f+1.),.26*mod(frame,2.))+.75*nv(p*.067+frame);
    vec2 d=pen(p,frame+15.);
    float k=grain(p*.014+v*.52)*2.9;
    float appear=smoothstep(0.,7.,localFrame+k-p.y*.0048);
    float fade=1.-smoothstep(113.,121.9,localFrame+k-p.y*.002);
    float power=appear*fade;
    float swing=1.+(1.-power)*1.58;
    vec2 ctr=p+floatAway+displacement*swing;
    vec2 uv=(ctr-vec2(0.,128.))/vec2(2700.,606.);
    float core=texture(hand,uv).r;
    float scratch=textureLod(hand,uv+(d-displacement)*1.62*swing/vec2(2700.,606.),.95).g;
    float dust=textureLod(hand,uv+2.14*pen(p,frame+93.)/vec2(2700.,606.),1.0).r;
    float pencil=clamp(.84+grain(p*1.1+frame)*.24+.1*lightAmount,0.,1.);
    vec3 white=mix(vec3(1.),tint,.33);
    return power*(core*white*1.10+scratch*.74*tint+dust*tint*.25)*pencil;
}
vec4 sculpture(vec2 p){
    vec2 uv=(p-vec2(1050.,0.))/vec2(600.,940.);
    return texture(paper,uv);
}

void main(){
    vec2 p=gl_FragCoord.xy;
    vec2 uv=p/vec2(2700.,1080.);
    vec2 floorPos=p-vec2(1350.,839.);
    vec3 bg=texture(plate,uv).rgb;
    float onLeft=step(p.x,1350.);
    vec3 aqua=vec3(.33,1.,1.15),amber=vec3(1.22,.59,.24);
    vec3 tint=(p.x-1350.)*face<0.?aqua:amber;
    float lightAmount=mix(energy.y,energy.x,onLeft);
    float sideWall=1.-smoothstep(0.,530.,abs(p.x-1350.));
    float wall=(1.-smoothstep(699.,837.,p.y));
    // Keep the real change of light in the room, saving headroom on the
    // white water for a soft contact shadow and an inverted reflection.
    vec3 color=bg*vec3(.829,.852,.905)*(.91+.10*sideWall);
    color*=1.-.19*wall*(1.-sideWall);
    color*=1.-.084*sq(2.*uv.x-1.);
    color+=vec3(.001,.003,.011);
    color+=vec3(.018,.023,.034)*ball((p-vec2(1340.,365.))/vec2(720.,384.));
    vec3 radiation=vec3(0.);
    if(p.y>750.){
        vec2 flow=vec2(cos(angle),sin(angle));
        vec2 n=nv(vec2(p.x/37.,p.y/4.)+flow*3.45);
        vec2 wave=nv(vec2(p.x/200.,p.y/9.)+flow*7.76);
        float spread=smoothstep(0.,155.,floorPos.y);
        float fog=smoothstep(782.,890.,p.y);
        vec2 src=vec2(p.x+spread*(n.x*87.+wave.y*226.),837.-floorPos.y*2.9+spread*42.*wave.x);
        vec4 reflectArt=sculpture(src);
        color*=1.-.46*ball(floorPos/vec2(78.,12.))-.215*ball(floorPos/vec2(286.,31.));
        color*=1.-.4*ball((floorPos-vec2(42.,6.))/vec2(155.,12.));
        color=mix(color,reflectArt.rgb*.65,.49*fog*reflectArt.a*(1.-.55*spread));
        color+=tint*.048*lightAmount*ball(floorPos/vec2(310.,76.));
        // The two lines leave a suggestion of colour in the specular floor.
        float my=679.-(p.y-844.)*2.32+n.y*50.+wave.x*83.;
        float reflected=texture(hand,vec2((p.x+wave.x*145.)/2700.,(my-128.)/606.)).r;
        color+=fog*tint*reflected*.066*(.42+lightAmount)*smoothstep(0.,9.,min(localFrame,122.-localFrame));
    }
    if(p.x>1056. && p.x<1644. && p.y<920.){
        vec4 leaf=sculpture(p);
        color=mix(color,leaf.rgb,leaf.a);
        radiation+=max(vec3(0.),leaf.rgb-.48)*leaf.a*.8;
    }
    if(p.y>130.&&p.y<724.){
        vec3 writing=ink(p,tint,lightAmount);
        color+=writing;
        radiation+=writing*(.96+.16*lightAmount);
    }
    full=vec4(color,1.);
    bloom=vec4(radiation,1.);
}
