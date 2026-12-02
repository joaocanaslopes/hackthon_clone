# PyInstaller build: pyinstaller eucanutri.spec  ->  dist/EucaNutri/EucaNutri.exe (one-folder)
from pathlib import Path

RAIZ = Path(SPECPATH)
PESOS = RAIZ.parent / "models" / "pesos-treino" / "pesos-treino-1" / "efficientnet_eucalipto.pth"
UI = RAIZ / "eucanutri_app" / "ui"

a = Analysis(
    [str(RAIZ / "eucanutri_app" / "__main__.py")],
    pathex=[str(RAIZ)],
    datas=[
        (str(UI / "tema.qss"), "eucanutri_app/ui"),
        (str(UI / "mapa.html"), "eucanutri_app/ui"),
        (str(UI / "leaflet"), "eucanutri_app/ui/leaflet"),
        (str(PESOS), "modelos"),
    ],
    hiddenimports=["keyring.backends.Windows", "pyproj", "shapely"],
    excludes=["tkinter", "matplotlib", "IPython", "pytest"],
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="EucaNutri", console=False)
coll = COLLECT(exe, a.binaries, a.datas, name="EucaNutri")
