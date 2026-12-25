"""Hareket kütüphanesi: animasyonlu glb/fbx/bvh dosyalarını iskeletten bağımsız kliplere çevirir.
blender -b -P hareket.py -- cikti_klasoru dosya.glb [dosya2.glb ...]      (ad değiştirme ve seçme: hareket/klipler.json)"""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np; from mathutils import Matrix, Quaternion, Vector; from kemik import *
A = sys.argv[sys.argv.index('--') + 1:]; OUT, DOSYA = A[0], A[1:]; HZ = 30
SEC = json.load(open(os.path.join(OUT, 'klipler.json'))) if os.path.exists(os.path.join(OUT, 'klipler.json')) else None
D180 = Quaternion((0, 0, 0, 1)); klip = {}; veri = []; off = 0; DURUS = None
def oyun(q): return (q.x, q.z, -q.y, q.w)   # Blender → oyun ekseni
for d in DOSYA:
    bpy.ops.wm.read_factory_settings(use_empty=True); ek = d.rsplit('.', 1)[-1].lower(); s = bpy.context.scene; s.render.fps = HZ
    {'glb': bpy.ops.import_scene.gltf, 'gltf': bpy.ops.import_scene.gltf, 'fbx': bpy.ops.import_scene.fbx, 'bvh': bpy.ops.import_anim.bvh}[ek](filepath=d)
    arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'), key=lambda o: len(o.data.bones)); E = eslestir([b.name for b in arm.data.bones]); yok = [a for a in ADLAR if a not in E]; print('KEMIK', os.path.basename(d), len(E), 'eksik', yok, flush=True)
    W = arm.matrix_world; mq = W.to_quaternion(); rest = {a: (W @ arm.data.bones[E[a]].matrix_local) for a in E}; hz = rest['pelvis'].translation.z - min(rest[k].translation.z for k in ('foot_l', 'foot_r'))
    yuz = (rest['ball_l'].translation - rest['foot_l'].translation) if 'ball_l' in E else Vector((0, -1, 0)); don = Quaternion((0, 0, 1), math.atan2(yuz.x, yuz.y))   # yüzü +Y'ye çevir
    g = lambda v: np.array([v.x, v.z, -v.y]); kendi = yonler({k: g(don @ m.translation) for k, m in rest.items()}); DURUS = DURUS or kendi; DZ = {k: Quaternion((q[3], q[0], -q[2], q[1])) for k, q in hizala(DURUS, kendi).items()}   # ortak duruş -> bu dosyanın duruşu
    arm.animation_data_create()
    for act in sorted(bpy.data.actions, key=lambda a: a.name):
        ham = act.name.split('|')[-1]; ad = (SEC or {}).get(ham, None if SEC else ham)
        if not ad or ad in klip: continue
        for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
        arm.animation_data.action = act
        if hasattr(act, 'slots') and act.slots: arm.animation_data.action_slot = act.slots[0]
        a, b = act.frame_range; n = max(2, int(round(b - a)) + 1); K = np.zeros((n, len(ADLAR), 4), np.float32); P = np.zeros((n, 3), np.float32)
        for f in range(n):
            s.frame_set(int(a) + f); DQ = {}
            for k in ADLAR:
                if k in E: q = (W @ arm.pose.bones[E[k]].matrix).to_quaternion() @ rest[k].to_quaternion().inverted(); DQ[k] = don @ q @ don.inverted() @ DZ[k]
                else: DQ[k] = DQ[UST[k]]
            for i, k in enumerate(ADLAR): K[f, i] = oyun(DQ[UST[k]].inverted() @ DQ[k] if UST[k] else DQ[k])
            v = don @ ((W @ arm.pose.bones[E['pelvis']].matrix).translation - rest['pelvis'].translation) / hz; P[f] = (v.x, v.z, -v.y)
        for i in range(len(ADLAR)):   # işaret sürekliliği
            for f in range(1, n):
                if (K[f, i] * K[f - 1, i]).sum() < 0: K[f, i] *= -1
        q16 = np.clip(np.round(K * 32767), -32767, 32767).astype('<i2'); p16 = np.clip(np.round(P * 8192), -32767, 32767).astype('<i2'); b_ = q16.tobytes() + p16.tobytes(); b_ += b'\0' * (-len(b_) % 4)
        klip[ad] = dict(n=n, off=off, dongu='Loop' in ham, kaynak=ham); veri.append(b_); off += len(b_)
    print('KLIP', len(klip), off >> 10, 'KB', flush=True)
open(os.path.join(OUT, 'hareket.bin'), 'wb').write(b''.join(veri)); json.dump(dict(hz=HZ, kemik=ADLAR, ust=[ADLAR.index(UST[a]) if UST[a] else -1 for a in ADLAR], durus=DURUS, klip=klip), open(os.path.join(OUT, 'hareket.json'), 'w'), ensure_ascii=False)
