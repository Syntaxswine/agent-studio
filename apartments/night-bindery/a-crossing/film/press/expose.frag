#version 330
uniform sampler2D full;
uniform sampler2D bloom;
uniform sampler2D noiseMap;
uniform float frame;
out vec4 frag;
vec3 spread(vec2 uv,float lod) {
    vec2 d=exp2(lod)*vec2(.61/2700.,.61/1080.);
    vec3 g=textureLod(bloom,uv+d*vec2(-1.,1.),lod).rgb+
           textureLod(bloom,uv+d,lod).rgb+
           textureLod(bloom,uv-d,lod).rgb+
           textureLod(bloom,uv-d*vec2(-1.,1.),lod).rgb;
    return g*.25;
}
void main(){
    vec2 uv=gl_FragCoord.xy/vec2(2700.,1080.);
    vec3 image=texture(full,uv).rgb;
    vec3 g=spread(uv,1.6)*.35+spread(uv,2.62)*.37+spread(uv,3.9)*.34+
            spread(uv,5.1)*.25+spread(uv,6.31)*.15;
    vec3 hot=pow(max(vec3(0.),g),vec3(1.08));
    vec3 c=image+hot;
    // A gentle shoulder on the white cores, dark stock between the letters.
    c=min(c,.78)+.22*(1.-exp(-max(vec3(0.),c-.78)/.22));
    c+=(texture(noiseMap,gl_FragCoord.xy/256.+frame*vec2(.331,.049)).b-.5)*.018;
    frag=vec4(c,1.);
}
