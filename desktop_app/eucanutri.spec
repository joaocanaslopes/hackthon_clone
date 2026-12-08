# PyInstaller build: pyinstaller eucanutri.spec  ->  dist/EucaNutri/EucaNutri.exe (one-folder)
from pathlib import Path

RAIZ = Path(SPECPATH)
PESOS = RAIZ.parent / "models" / "pesos-treino" / "pesos-treino-1" / "efficientnet_eucalipto.onnx"
UI = RAIZ / "eucanutri_app" / "ui"

a = Analysis(
    [str(RAIZ / "eucanutri_app" / "__main__.py")],
    pathex=[str(RAIZ)],
    datas=[
        (str(UI / "tema.qss"), "eucanutri_app/ui"),
        (str(UI / "mapa.html"), "eucanutri_app/ui"),
        (str(UI / "leaflet"), "eucanutri_app/ui/leaflet"),
        (str(UI / "icone.ico"), "eucanutri_app/ui"),
        (str(UI / "fontes"), "eucanutri_app/ui/fontes"),
        (str(PESOS), "modelos"),
    ],
    hiddenimports=["keyring.backends.Windows", "pyproj", "shapely", "onnxruntime"],
    # PyTorch is only needed to convert the model (ferramentas/exportar_onnx.py), never at run time.
    excludes=["tkinter", "matplotlib", "IPython", "pytest", "torch", "torchvision", "onnx"],
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="EucaNutri", console=False, icon=str(UI / "icone.ico"))
coll = COLLECT(exe, a.binaries, a.datas, name="EucaNutri")
