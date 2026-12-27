# python3 render.py proba 9.0 12.6 14.4      - мелкие пробные кадры по секундам речи -> proba/
# python3 render.py chistovik 205 450         - чистовые кадры с N по M (25 к/с) -> fr/, готовые пропускает
import sys
exec(open('scene.py', encoding='utf-8').read())
mode, args = sys.argv[1], sys.argv[2:]
if mode == 'proba':
    setup(200, 356, 4); os.makedirs('proba', exist_ok=True)
    for t in map(float, args): shotb(round(t * 25), f'proba/{t:06.2f}.jpg')
else:
    setup(720, 1280, 6); os.makedirs('fr', exist_ok=True)
    for fr in range(int(args[0]), int(args[1]) + 1):
        p = f'fr/{fr:04d}.jpg'
        if not os.path.exists(p): shotb(fr, p)
