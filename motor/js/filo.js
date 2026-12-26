// pipeline/filo.mjs üretir; elle değiştirme. Araç modelleri CC BY 4.0: künyede FILO_KUNYE bulunmalı.
export const FILO = {
  f_sedan: {boy: 4.55, en: 1.687, yuk: 1.504, dingil: [-1.487, 1.339], iz: 1.465, iza: 1.465, r: 0.312, teker: 'f_sedan_t', kutle: 1320, pay: 20, a: 1.63, T: 1.22},
  f_hatch: {boy: 3.95, en: 1.68, yuk: 1.483, dingil: [-1.127, 1.357], iz: 1.449, iza: 1.449, r: 0.299, teker: 'f_hatch_t', kutle: 1120, pay: 17, a: 1.65, T: 1.21},
  f_suv: {boy: 4.32, en: 1.74, yuk: 1.531, dingil: [-1.383, 1.301], iz: 1.482, iza: 1.482, r: 0.334, teker: 'f_suv_t', kutle: 1450, pay: 12, a: 1.62, T: 1.22},
  f_station: {boy: 4.68, en: 1.974, yuk: 1.464, dingil: [-1.427, 1.38], iz: 1.701, iza: 1.754, r: 0.322, teker: 'f_station_t', kutle: 1520, pay: 11, a: 1.61, T: 1.23},
  f_uckapi: {boy: 3.92, en: 1.66, yuk: 1.454, dingil: [-1.157, 1.306], iz: 1.466, iza: 1.464, r: 0.281, teker: 'f_uckapi_t', kutle: 1080, pay: 9, a: 1.65, T: 1.2},
  f_minivan: {boy: 4.65, en: 1.704, yuk: 1.778, dingil: [-1.5, 1.366], iz: 1.43, iza: 1.43, r: 0.321, teker: 'f_minivan_t', kutle: 1750, pay: 7, a: 1.59, T: 1.24},
  f_pikap: {boy: 5.2, en: 1.779, yuk: 1.704, dingil: [-1.723, 1.484], iz: 1.464, iza: 1.464, r: 0.377, teker: 'f_pikap_t', kutle: 2000, pay: 4, a: 1.57, T: 1.25},
  f_panelvan: {boy: 4.95, en: 1.923, yuk: 2.065, dingil: [-1.789, 1.378], iz: 1.65, iza: 1.65, r: 0.353, teker: 'f_panelvan_t', kutle: 2100, pay: 6, a: 1.56, T: 1.25, is: 0.6},
  f_kamyon: {boy: 6.3, en: 2.233, yuk: 2.789, dingil: [-2.082, 1.546], iz: 1.899, iza: 1.897, r: 0.366, teker: 'f_kamyon_t', kutle: 4200, pay: 4, a: 1.37, T: 1.36, is: 0.75},
  f_kasali: {boy: 6, en: 2.267, yuk: 2.843, dingil: [-1.782, 1.549], iz: 1.806, iza: 1.75, r: 0.372, teker: 'f_kasali_t', kutle: 3900, pay: 2, a: 1.4, T: 1.34, is: 0.75},
  f_ambulans: {boy: 5.4, en: 1.914, yuk: 2.4, dingil: [-1.929, 1.458], iz: 1.635, iza: 1.642, r: 0.344, teker: 'f_ambulans_t', kutle: 3200, pay: 0.6, a: 1.46, T: 1.31, renkli: 1, parkta: 0},
  f_otobus: {boy: 11.4, en: 2.399, yuk: 2.821, dingil: [-3.045, 2.237], iz: 1.938, iza: 1.993, r: 0.505, teker: 'f_otobus_t', kutle: 10500, pay: 6, a: 0.93, T: 1.6, renkli: 1},
  f_taksi: {boy: 5, en: 1.837, yuk: 1.478, dingil: [-1.495, 1.236], iz: 1.462, iza: 1.462, r: 0.337, teker: 'f_taksi_t', kutle: 1750, pay: 8, a: 1.59, T: 1.24, renkli: 1},
  f_polis: {boy: 5, en: 1.807, yuk: 1.816, dingil: [-1.433, 1.252], iz: 1.438, iza: 1.438, r: 0.331, teker: 'f_polis_t', kutle: 1850, pay: 1.2, a: 1.58, T: 1.24, renkli: 1},
  f_cop: {boy: 7.6, en: 2.231, yuk: 2.811, dingil: [-2.533, 1.411], iz: 1.892, iza: 1.87, r: 0.461, teker: 'f_cop_t', kutle: 9000, pay: 1.6, a: 0.93, T: 1.6, renkli: 1},
};
export const FILO_KUNYE = 'Araçlar: DanielZhabotinsky, comrade1280, own.guest (Sketchfab), CC BY 4.0, değiştirildi.';
