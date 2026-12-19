#version 330
in vec2 coords;
uniform float angle;
uniform float face;
centroid out vec2 uv;
centroid out vec3 normal;
const float pi=3.14159265359;

// Curved paper, measured from the foot to the free end. The binding
// follows a bowed ridge, the two fore edges roll away from the light.
vec3 paper(float u,float v){
    float b=abs(u),s=sign(u),h=clamp(v,0.,1.);
    float w=pow(max(0.,sin(h*pi)),.79);
    float tilt=.44*sin(5.9*h+.28*sin(angle))-.18+.09*sin(2.*angle);
    float lobe=(1.06-.27*(h-.5)+.09*sin(8.*h+1.2*s));
    float vein=face*(25.*sin(5.1*h-.35+.15*cos(angle))+
               34.*h*h*h+13.*sin(angle)*h*h+8.*(h-.5));
    float arch=sin(3.7*h-.35+0.23*cos(angle))*48.;
    float r=u*w*181.*lobe;
    float fold=-w*(74.*b+13.*sin(b*4.4+1.8*h)*b+26.*sin(6.*h+2.7*b)*b*b);
    fold+=w*(8.*cos(4.*b+4.*h+s*.4)*sin(pi*b)+4.*sin(8.*b+2.3*h)*b);
    fold+=w*9.*sin((h-.12*b*b)*44.+.7*s)*b*b;
    float a=tilt*face;
    float x=vein+cos(a)*r+sin(a)*fold;
    float z=arch-sin(a)*r+cos(a)*fold;
    float y=(h-.5)*708.+w*h*15.*sin(b*5.2+2.*h)*b-4.5*pow(1.-h,5.);
    return vec3(x,y,z);
}

void main(){
    float u=coords.x,v=coords.y;
    uv=coords;
    vec3 p=paper(u,v);
    float d=.0008;
    vec3 du=paper(u+d,v)-paper(u-d,v);
    vec3 dv=paper(u,v+d)-paper(u,v-d);
    vec3 crossUV=cross(du,dv);
    normal=dot(crossUV,crossUV)>.00000001?normalize(crossUV):vec3(0.,0.,1.);
    float proj=1860./(1860.-p.z);
    vec2 px=vec2(300.,484.)+vec2(p.x,-p.y)*proj;
    gl_Position=vec4(px/vec2(300.,470.)-1.,-p.z/300.,1.);
}
