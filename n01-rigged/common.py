# Shared config for F1-01/F3-01/N-01/N-02 rig+material (H-02/C-07 method)
import os
BASE = os.path.expanduser('~/workspace/proactivity/yujin-characters')
TEX = os.path.expanduser('~/workspace/proactivity/yujin-textures/fullpack')
CHARS = {
 'F1-01': dict(name='同盟制式士兵', en='AllianceTrooper', height=1.80, xscale=1.0,
   design='production-pack-4k/01-人物总装/02-五势力制式与精锐/F1-01-同盟制式士兵',
   kit='production-pack-4k/人物施工包/F1-01-同盟制式士兵',
   pose_name='持枪姿势',
   pose=[('upperarm_l','X',-0.90),('lowerarm_l','X',-0.30),('upperarm_r','X',-0.90),('upperarm_r','Y',-0.45),('lowerarm_r','X',-0.45),('head','X',0.08)]),
 'F3-01': dict(name='母巢感染者', en='HiveInfected', height=1.70, xscale=0.84,
   design='production-pack-4k/01-人物总装/02-五势力制式与精锐/F3-01-母巢感染者（制式）',
   kit='production-pack-4k/人物施工包/F3-01-母巢感染者（制式）',
   pose_name='巨爪姿势',
   pose=[('spine_03','X',0.14),('upperarm_l','X',-0.75),('lowerarm_l','X',-0.40),('upperarm_r','X',-0.35),('lowerarm_r','X',-0.30),('head','X',0.16)]),
 'N-01': dict(name='军械官', en='Quartermaster', height=1.83, xscale=1.13,
   design='production-pack-4k/01-人物总装/05-NPC/N-01-军械官',
   kit='production-pack-4k/人物施工包/N-01-军械官',
   pose_name='检修姿势',
   pose=[('upperarm_l','X',-0.55),('lowerarm_l','X',-0.75),('upperarm_r','X',-0.55),('lowerarm_r','X',-0.75),('head','X',0.14)]),
 'N-02': dict(name='委托管理员', en='CommissionAdmin', height=1.75, xscale=0.88,
   design='production-pack-4k/01-人物总装/05-NPC/N-02-委托管理员',
   kit='production-pack-4k/人物施工包/N-02-委托管理员',
   pose_name='平板姿势',
   pose=[('upperarm_r','X',-0.65),('lowerarm_r','X',-0.55),('upperarm_l','X',-0.25),('lowerarm_l','X',-0.35),('head','X',0.10)]),
}
def outdir(code):
    return os.path.join(BASE, code.replace('-','') + '-绑骨成品')
def stagedir(code):
    return os.path.join(BASE, code.replace('-','') + '-git-stage', code.replace('-','') + '-绑骨成品')
def workdir(code):
    return os.path.join(BASE, '.work4', code)
