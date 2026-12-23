# E064 材质UE5导入说明

1. 解压整包,通道图导入 /Content/Planet/Region1/E064/Textures
2. BaseColor勾sRGB;Normal设NormalMap;Roughness/Metallic/Emissive关sRGB
3. 建材质 M_E064_英文名,连BaseColor/Normal/Roughness/Metallic,发光材质另连Emissive×强度
4. 玻璃材质BlendMode Translucent,Opacity见材质参数表,关阴影投射
5. 通道为程序化2048非烘焙,正式版按UV重绘/烘焙后同名替换
