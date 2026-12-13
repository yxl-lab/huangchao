shader_type spatial;
uniform sampler2D surface : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D bump : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D wear : filter_linear_mipmap, repeat_enable;
uniform sampler2D baked : filter_linear_mipmap, repeat_disable;
uniform float depth = 14.5;
varying vec3 pos;
void vertex(){pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 vec2 p=pos.xz;
 vec2 t=p*.281;
 float occ=texture(baked,vec2(p.x/8.,1.+p.y/depth)).r;
 vec3 a=texture(surface,t).rgb;
 vec3 b=texture(surface,p.yx*.149+vec2(.134,.8573)).rgb;
 float w=texture(wear,t).g;
 ALBEDO=mix(a,b,.31)*vec3(.83,.708,.596)*occ;
 ROUGHNESS=.189+w*.48;
 SPECULAR=.37;
 NORMAL_MAP=texture(bump,t).rgb;NORMAL_MAP_DEPTH=.548;
 // Narrow bands of warm transmitted light at two side-curtain openings.
 float g=-p.y+.368*p.x;
 float ray1=1.-smoothstep(.016+.007*p.x,.077+.017*p.x,abs(g-10.154));
 float ray2=1.-smoothstep(.033,.16,abs(g-12.045));
 float falloff=smoothstep(.08,.41,p.x)*(1.-smoothstep(2.98,6.14,p.x));
 float base=mix(.69,1.,w);
 if(depth>10.)EMISSION=a*vec3(1.,.463,.146)*(ray1*.816+ray2*.411)*base*base*falloff*occ*occ;
 AO=occ;
}
