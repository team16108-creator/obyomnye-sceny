# Рендер объёмных сцен на видеокарте (Google Colab).
#
#   blender -b -P colab/видеокарта.py -- замер B5        - 3 кадра в двух настройках, печатает секунды
#   blender -b -P colab/видеокарта.py -- окна B5 64      - все кадры окон куска -> <кусок>/fr/
#
# Качество задаётся сэмплами: 6 это нынешний процессорный режим, 64 - богатый.
import os, sys, time, json

# под Blender запуск такой: blender -b -P видеокарта.py -- замер B5 64
ARGV = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
REZH = ARGV[0] if len(ARGV) > 0 else 'замер'
KUSOK = ARGV[1] if len(ARGV) > 1 else 'B5'
SEMPLY = int(ARGV[2]) if len(ARGV) > 2 else 64
SHIR, VYS = (int(ARGV[3]), int(ARGV[4])) if len(ARGV) > 4 else (720, 1280)

KORENb = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPKA = os.path.join(KORENb, KUSOK)
os.chdir(PAPKA)
for f in ('render.py', 'sounds.py', 'textures.py'):
    src = os.path.join(KORENb, f)
    if os.path.exists(src) and not os.path.exists(f):
        os.system(f'cp "{src}" .')
if not os.path.exists('tex'):
    os.system(f'ln -sf "{os.path.join(KORENb, "tex")}" tex')
# код сцены куска
for imya in (f'scene_{KUSOK}.py', f'scene_{KUSOK.lower()}.py'):
    if os.path.exists(imya):
        os.system(f'cp "{imya}" scene.py'); print('сцена куска:', imya); break
else:
    os.system(f'cp "{os.path.join(KORENb, "scene.py")}" scene.py'); print('сцена: образец C2')

import bpy
exec(open('scene.py', encoding='utf-8').read())   # даёт S, cy, setup, shotb, pose


def vklyuchit_kartu():
    """Включает видеокарту в Cycles. Возвращает имя карты или None."""
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for tip in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = tip
        except TypeError:
            continue
        prefs.get_devices()
        karty = [d for d in prefs.devices if d.type == tip]
        if karty:
            for d in prefs.devices:
                d.use = (d.type == tip)
            S.cycles.device = 'GPU'
            return f'{tip}: ' + ', '.join(d.name for d in karty)
    S.cycles.device = 'CPU'
    return None


def nastroyki(semply, bogato):
    """bogato=False - нынешний процессорный режим; True - то, что тянет карта."""
    setup(SHIR, VYS, semply)
    if bogato:
        cy.max_bounces = 8
        cy.diffuse_bounces = 4
        cy.glossy_bounces = 4
        cy.transmission_bounces = 8
        cy.sample_clamp_indirect = 0
        cy.adaptive_threshold = .01
    else:
        cy.max_bounces = 2
        cy.diffuse_bounces = 2
        cy.glossy_bounces = 1
        cy.transmission_bounces = 2
        cy.sample_clamp_indirect = 3
        cy.adaptive_threshold = .06


karta = vklyuchit_kartu()
print('карта:', karta or 'НЕТ, считает процессор — включите GPU в Runtime → Change runtime type')
print()

if REZH == 'замер':
    okna = json.load(open('окна.json', encoding='utf-8'))
    kadry = []
    for o in okna:
        kadry += list(range(round(float(o['с']) * 25), round(float(o['по']) * 25) + 1))
    kadry = sorted(set(kadry))
    vsego = len(kadry)
    probnye = [kadry[len(kadry) // 6], kadry[len(kadry) // 2], kadry[-len(kadry) // 6]]
    os.makedirs('zamer', exist_ok=True)
    itog = {}
    for imya, semply, bogato in (('как сейчас (6 сэмплов)', 6, False),
                                 (f'богато ({SEMPLY} сэмплов)', SEMPLY, True)):
        nastroyki(semply, bogato)
        vremena = []
        for fr in probnye:
            put = f'zamer/{"bogato" if bogato else "seychas"}_{fr:04d}.jpg'
            z = time.time(); shotb(fr, put); vremena.append(time.time() - z)
        sred = sum(vremena) / len(vremena)
        itog[imya] = sred
        print(f'{imya}: {sred:.1f} с на кадр  →  кусок из {vsego} кадров за {sred * vsego / 60:.0f} мин')
    print()
    print('кадры для сравнения лежат в', os.path.join(PAPKA, 'zamer'))
else:
    okna = json.load(open('окна.json', encoding='utf-8'))
    kadry = []
    for o in okna:
        kadry += list(range(round(float(o['с']) * 25), round(float(o['по']) * 25) + 1))
    kadry = sorted(set(kadry))
    nastroyki(SEMPLY, SEMPLY > 6)
    os.makedirs('fr', exist_ok=True)
    z0 = time.time()
    for i, fr in enumerate(kadry, 1):
        put = f'fr/{fr:04d}.jpg'
        if os.path.exists(put):
            continue
        shotb(fr, put)
        if i % 25 == 0 or i == len(kadry):
            proshlo = time.time() - z0
            print(f'{i}/{len(kadry)} кадров, {proshlo / 60:.1f} мин, осталось '
                  f'{proshlo / i * (len(kadry) - i) / 60:.1f} мин', flush=True)
    print('готово:', os.path.join(PAPKA, 'fr'))
