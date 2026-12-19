#version 330
centroid in vec2 uv;
centroid in vec3 normal;
uniform float face;
uniform float beat;
uniform float angle;
uniform sampler2D notes;
uniform sampler2D noiseMap;
uniform sampler2D hand;
uniform float inkLevel;
out vec4 frag;
const vec3 blue=vec3(.24,.84,1.16);
const vec3 honey=vec3(1.2,.57,.21);
const float pi=3.14159265;

float rand2(vec2 p){return texture(noiseMap,p/256.).r;}
float fiber(vec2 p) {
    return .5*rand2(p)+.31*rand2(p*2.86)+.19*rand2(p*6.);
}
float line(float d,float w){return 1.-smoothstep(w-.55,w+.55,abs(d));}

void main() {
    vec3 n=normalize(normal);
    float x=min(1.,abs(uv.x)),v=clamp(uv.y,0.,1.),side=sign(uv.x),h=clamp(sin(pi*v),.00001,1.);
    float bend=v-.089*x*x-.034*x*sin(7.*v+.8*side);
    float phase=bend*49.+.1*side;
    float grain=fiber(vec2(side*x*91.,bend*336.));
    float longFiber=fiber(vec2(side*x*213.,v*16.+side*x*2.));
    float folds=sin(phase+.47*sin(3.*phase)+.3*x)*x;
    float thread=sin(phase*10.1+.43*grain)*.5+.5;
    vec3 d=normalize(vec3(-.27,.84,-.3));
    vec3 lamp=normalize(vec3(-.4,.7,1.));
    float relief=.34*abs(dot(n,d))+.63*max(0.,dot(lamp,n));
    float glaze=pow(max(0.,dot(n,normalize(vec3(.42,-.3,1.)))),9.);
    float falloff=clamp(1.-n.z,0.,1.);
    float rim=pow(falloff,.66);
    float textureMat=.92+.43*(grain-.5)+.28*(longFiber-.5)+.115*folds+.045*thread;
    vec3 tint=side*face<0.?blue:honey;
    vec3 pearl=mix(vec3(.62,.73,.81),tint,.25);
    float edge=exp(-44.*(1.-x));
    float spine=exp(-90.*x);
    vec3 col=(vec3(.055,.079,.106)+pearl*(.025+.21*relief+.19*rim+
        .182*glaze+.17*x*x))*textureMat;
    // Faint inner creases catch the overhead light. A transparent margin
    // shows the other inscription on the far side of the sheet.
    col+=.12*pearl*pow(max(0.,cos(phase+.22*side)),11.)*pow(x,1.2);
    col+=.17*pearl*pow(max(0.,cos(phase*2.12)),12.)*pow(x,3.);
    col+=pearl*(.34*edge+.32*spine)+.18*pearl*pow(x,10.);
    float hair=sin(18.*x+2.*sin(phase*.16));
    col+=.025*pearl*hair*textureMat;
    vec2 see=vec2((side>0.?625.:2075.)+890.*(.5-x),92.+860.*(1.-v));
    col+=.075*texture(hand,vec2(see.x/2700.,(see.y-128.)/606.)).r*inkLevel*pearl;
    // Each tine is read at the instant it reaches the equator. The
    // opposite film reverses both time order and feed direction.
    float readTick=beat-face*(v-.5)*12.;
    float id=floor(readTick+.5);
    float age=beat-id;
    float dy=(readTick-id)*59.;
    vec2 note=texelFetch(notes,ivec2(int(mod(id,72.)),side<0.?0:1),0).rg;
    float dist=x*174.;
    float spineX=11.5;
    float dpx=(dist-spineX)*pow(h,.79);
    float g=smoothstep(.04,.19,v)*smoothstep(.02,.17,1.-v);
    float stylus=exp(-pow(abs((v-.5)*62.),1.8));
    col+=tint*g*(.22*line(dpx,.68)+.07*exp(-abs(dpx)*.15));
    col+=pearl*(.32*line(dy,.51)*smoothstep(0.,1.,1.-abs(dpx)/8.))*g;
    if(note.x>.5){
        float target=51.+4.3*(note.x-1.);
        float q=dist-target;
        float pulse=exp(-max(0.,age)*1.88)*smoothstep(-.19,.0,age);
        float width=1.+pulse*.65;
        float radius=6.8+pulse*3.4+.31*note.y;
        float l=length(vec2(q,dy));
        float lig=smoothstep(-.6,.6,dpx)*smoothstep(-.4,.4,-q);
        float halo=1.-smoothstep(14.,29.5,abs(dy));
        float glow=(exp(-l/16.)*1.26+exp(-l/39.)*.55)*halo;
        vec3 hot=mix(tint,vec3(1.),.67);
        col+=g*tint*(.15+.75*pulse)*glow;
        col+=g*lig*(hot*.77*line(dy,width)+tint*.4*exp(-abs(dy)/5.));
        col+=g*hot*(1.-smoothstep(radius-1.,radius+.34,l))*(1.+pulse*1.4);
        col+=g*(.55+pulse)*tint*line(l-radius-1.9,.71);
        col+=pulse*tint*.42*line(l-radius-18.*age,1.)*g*halo;
    }
    col+=tint*(.07*stylus+.38*line((v-.5)*708.,.59))*(1.-.92*x);
    col+=vec3(.32,.32,.25)*(.21+.59*pow(1.-h,5.))*(.36+rim);
    float alpha=clamp(.94+.08*edge-.105*x+.08*spine,.0,1.);
    frag=vec4(col,alpha);
}
