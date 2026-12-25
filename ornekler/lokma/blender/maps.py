"""Lokma: deniz tabanının döşemeleri ve gökyüzü. Harita pişirmesi yok, deniz açılışta kurulur (motor/js/deniz.js)."""
AYAR = dict(zeminler=['foto_coast_sand_01', 'foto_rock_face_03', 'foto_coral_gravel', 'foto_coral_ground_02'],
            gok=dict(resim='kloofendal_48d_partly_cloudy_puresky', gunes=(-.52, .74, .42), boy=2048, guc=2.1,
                     dilim=dict(resim='kloofendal_48d_partly_cloudy_puresky_16k', alt=(1, 61), en=112, olcek=1.55, canli=1.15, karsit=1.12)))
