"""python dipingi_sfondo.py NOME — dipinge le due luci con le stesse pennellate, così si possono mescolare nella pagina."""
import sys
from pathlib import Path
import cv2, numpy as np
from kit import pittura
U = Path(__file__).parent / 'gioco' / sys.argv[1]
for p in ('spento', 'acceso'):
    I = cv2.imread(str(U / f'{p}-r.png')).astype(np.float32) / 255; z = pittura.dipingi(I, np.zeros(I.shape[:2], np.float32), 1.0); o = np.clip(pittura.colore(z, vignetta=0) * 255, 0, 255).astype(np.uint8); cv2.imwrite(str(U / f'{p}.webp'), o, [cv2.IMWRITE_WEBP_QUALITY, 84]); print(p, (U / f'{p}.webp').stat().st_size // 1024, 'KB')
