shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add;
void vertex(){
 MODELVIEW_MATRIX=VIEW_MATRIX*mat4(vec4(INV_VIEW_MATRIX[0].xyz,0.0),vec4(INV_VIEW_MATRIX[1].xyz,0.0),vec4(INV_VIEW_MATRIX[2].xyz,0.0),MODEL_MATRIX[3]);
}
void fragment(){
 float light=1.-smoothstep(.04,.51,length(UV-.5));
 ALBEDO=vec3(.99,.687,.356);
 ALPHA=.108*light*light;
}
