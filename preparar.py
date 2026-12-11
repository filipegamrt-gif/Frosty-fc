# Ajusta o projeto Android gerado: tela deitada, tela cheia e ícone do app.
import pathlib
from PIL import Image, ImageDraw

base = pathlib.Path('android/app/src/main')

# 1) sempre deitado
mp = base / 'AndroidManifest.xml'
s = mp.read_text(encoding='utf-8')
if 'screenOrientation' not in s:
    s = s.replace('android:launchMode="singleTask"',
                  'android:launchMode="singleTask"\n            android:screenOrientation="sensorLandscape"', 1)
    mp.write_text(s, encoding='utf-8')

# 2) tela cheia e tela sempre ligada
java = base / 'java/com/frosty/fc/MainActivity.java'
java.write_text('''package com.frosty.fc;

import android.os.Bundle;
import android.view.WindowManager;

import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        hideBars();
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) hideBars();
    }

    private void hideBars() {
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        WindowInsetsControllerCompat c = new WindowInsetsControllerCompat(getWindow(), getWindow().getDecorView());
        c.hide(WindowInsetsCompat.Type.systemBars());
        c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
    }
}
''', encoding='utf-8')

# 3) ícone (icone.png, quadrado)
res = base / 'res'
crop = Image.open('icone.png').convert('RGB')
S = 760
canvas = Image.new('RGB', (S, S), 'white')
canvas.paste(crop.resize((560, 560), Image.LANCZOS), ((S - 560) // 2, (S - 560) // 2 - 10))
sizes = {'mdpi': (48, 108), 'hdpi': (72, 162), 'xhdpi': (96, 216), 'xxhdpi': (144, 324), 'xxxhdpi': (192, 432)}
for d, (leg, ad) in sizes.items():
    folder = res / f'mipmap-{d}'
    folder.mkdir(parents=True, exist_ok=True)
    sq = crop.resize((leg, leg), Image.LANCZOS)
    sq.save(folder / 'ic_launcher.png')
    m = Image.new('L', (leg * 4, leg * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, leg * 4 - 1, leg * 4 - 1), fill=255)
    m = m.resize((leg, leg), Image.LANCZOS)
    r = Image.new('RGBA', (leg, leg), (0, 0, 0, 0))
    r.paste(sq, (0, 0), m)
    r.save(folder / 'ic_launcher_round.png')
    canvas.resize((ad, ad), Image.LANCZOS).save(folder / 'ic_launcher_foreground.png')
print('Projeto ajustado.')
