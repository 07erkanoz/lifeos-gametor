precision highp float; precision highp int; precision highp sampler2DArray; precision highp sampler2DShadow; precision highp samplerCube;
layout(std140) uniform Frame {
  mat4 uVP; mat4 uShadowM; mat4 uHeroInv;
  vec4 uCam;      // xyz, zaman
  vec4 uSun;      // yön, gölge teksel boyu
  vec4 uSunCol;   // rgb, ıslaklık
  vec4 uAmb;      // rgb çarpan, bulut
  vec4 uHero;    // xyz, yarıçap
  vec4 uWind;     // yön xz, şiddet, kalite
  vec4 uFog;      // rgb, yoğunluk
  vec4 uHL;       // far konumu, şiddet
  vec4 uHLd;      // far yönü, yağmur
  vec4 uProbe;    // iki prob karışımı, dünya boyu, kahraman yarı eni ve yarı boyu (0: temas gölgesi yok)
  vec4 uBlob[12]; // temas karartması küreleri: xyz, yarıçap (sayısı uWind.w)
  vec4 uSis;      // x: sisin başladığı uzaklık
};
