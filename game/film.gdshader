shader_type spatial;
render_mode unshaded, cull_disabled;
uniform float on = 1.0;
uniform float start = 0.;
float hash21(vec2 v){return fract(sin(dot(v,vec2(127.1,311.7)))*43758.5453);}
float noise(vec2 p){
 vec2 f=fract(p);p=floor(p);f=f*f*(3.-2.*f);
 return mix(mix(hash21(p),hash21(p+vec2(1.,0.)),f.x),mix(hash21(p+vec2(0.,1.)),hash21(p+1.),f.x),f.y);
}
float hill(vec2 uv,float h,float s){return smoothstep(h-.003,h+.001,uv.y+noise(uv*vec2(7.,.4)+s)*.042);}
float line(vec2 p,vec2 a,vec2 b,float w){
 vec2 d=b-a;return smoothstep(w+.001,w-.001,length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.)));
}
void fragment(){
 float tm=TIME-start;float t=floor(tm*24.)/24.;
 vec2 uv=UV;uv.x+=.0012*(hash21(vec2(floor(uv.y*130.),t))-.5);
 vec3 c=vec3(.035,.078,.137);
 if (on>.01){
 vec2 p=uv+vec2(.032*sin(t*.155),.006*sin(t*.35));
 c=mix(vec3(.022,.148,.314),vec3(.83,.866,.775),smoothstep(.06,.545,p.y));
 float haze=noise(p*vec2(5.,21.)+vec2(.024*t,2.))*.77+noise(p*vec2(16.,50.)+.043*t)*.23;
 c=mix(c,vec3(.917,.907,.729),smoothstep(.48,.87,haze)*.61);
 float sun=length((p-vec2(.665,.411))*vec2(1.36,1.));
 c+=vec3(.41,.308,.132)*exp(-sun*7.)+smoothstep(.049,.046,sun)*vec3(.98,.67,.39);
 c=mix(c,vec3(.128,.294,.373),hill(p,.555,2.)*.68);
 if(p.y>.563){
  float d=p.y-.562;float v=noise(vec2(23.*p.x,158.*sqrt(d)+t*1.7)+.45*noise(vec2(71.*p.x,t)))*.77+noise(p*vec2(42.,132.)-t*.53)*.23;
  c=mix(vec3(.082,.249,.305),vec3(.011,.071,.136),min(1.,d*2.))*(.48+v*1.24);
  c+=vec3(.67,.47,.267)*exp(-abs(p.x-.667)*11.)*(.19+smoothstep(.47,.761,v)*1.96);
  c+=vec3(.14,.28,.34)*smoothstep(.68,.765,v);
 }
 if(p.x<.482&&hill(p,.634+pow(abs(p.x-.169),1.6)*.62+.043*noise(p*23.),1.)>.5)c=vec3(.015,.048,.057);
 float u=abs(p.x-.226);
 if(p.y>.305&&p.y<.608&&u<.018+.062*(p.y-.3)){
 c=vec3(.795,.734,.584)*(.43+6.*(p.x-.2));if(p.y<.389||p.y>.508&&p.y<.56)c=vec3(.43,.087,.043);
 }
 if(p.y>.287&&p.y<.316&&u<.027)c=vec3(1.21,.813,.293);
 if(p.y<.288&&p.y>.251+u*1.15&&u<.037)c=vec3(.189,.07,.035);
 float light=sin(t*.72);
 c+=vec3(.68,.59,.181)*smoothstep(.78,.998,light)*exp(-length(p-vec2(.226,.302))*16.);
 for(int i=0;i<4;i++){
  float n=float(i);vec2 b=vec2(fract(.347+n*.067+.026*t),.219+.031*n+.014*sin(1.2*t+n));
  for(int j=0;j<2;j++){float side=j==0?-1.:1.;c=mix(c,vec3(.012,.047,.066),line(p,b,b+vec2(.013*side,.008*sin(t*4.+n)-.005),.0017));}
 }
 float bar=smoothstep(.118,.122,uv.y)*smoothstep(.882,.878,uv.y);c=c*bar+vec3(.011,.019,.023);
 c*=.893+.112*cos(uv.y*1100.)+.019*sin(21.*t);
 c+=(hash21(floor(uv*vec2(538.,318.))+t)-.5)*.012;
 c*=1.-.44*pow(length(uv-.5),1.9);
 }else{c=vec3(.013,.022,.022)+.034*smoothstep(.13,.017,abs(uv.y-.19-uv.x*.035));}
 ALBEDO=c*1.48;
}
