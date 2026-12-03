# EucaNutri Desktop

Windows app for RAIZ field technicians. It lets a technician analyse a eucalyptus stand, record a diagnostic visit (in the field or the office, with or without internet), classify a leaf photo and export a report of the probable nutrient deficiency (N, P, K, B) and the alternative causes to rule out.

The report presents **hypotheses for the technician to confirm**. It does not replace expert assessment.

Design: `docs/superpowers/specs/2026-12-02-desktop-app-design.md` · Plan: `docs/superpowers/plans/2026-12-02-desktop-app.md`

## What it does

| Screen | Purpose |
|---|---|
| **Talhões** | Search stands (or find the nearest one by location) and see the latest foliar and soil analyses with Fabres classes, nutrients in deficiency, external context (CE01–CE04), RAIZ visual diagnoses, photos, visits and the stand map. |
| **Nova visita** | 5-step wizard: identification · context and ruling out (drought, waterlogging, frost, herbicide, pests, diseases…) · symptoms (with the RAIZ 2019 symptom guide) · photos + image classification · result and technician hypothesis. The draft is saved at every step. |
| **Visitas** | Own visits (draft / pending / sent, editable) and QField visits (read-only), with the report on screen and **Export PDF**. |
| **Sincronização** | Sends pending visits and photos, then refreshes the local copy of the data. |

Works offline: after the first login, all 169 stands with their analyses are kept in a local database (`%LOCALAPPDATA%\EucaNutri\eucanutri.db`) and visits wait in a queue until there is a connection. Uploads are idempotent: a dropped connection never duplicates a visit.

## Limitations of this version

- **Dichotomous key not computed yet.** All symptom fields are recorded, but `ramo_chave`, `padrao_n/p/k/b`, `resultado_chave` and `fundamentacao_chave` stay empty and the report shows *"Resultado da chave: pendente (regras ainda não integradas)"*. When the QField v0.1 expressions are found, implement them in `eucanutri_app/chave/motor.py` (`motor_atual()`), and align the option lists in `eucanutri_app/chave/campos.py` with the QField form.
- **Image model**: EfficientNet-B0 only (experimental, 85 training photos), run with ONNX Runtime. ResNet50 needs access to the private Hugging Face repo.
- **Historical photos**: `eucanutri.fotografias.photo_path` is empty, so historical photos are listed but not shown.
- **External context**: CE01–CE04 currently return `dados_insuficientes` because the climate rules are not validated yet.
- **Local data is not encrypted by the app**: it assumes RAIZ laptops are managed with BitLocker. Confirm with RAIZ IT before field use.

## Setting up Supabase (once, by the project owner)

1. `supabase/migrations/18_desktop_app_access.sql` (adds `created_by` to the visit tables and the read/write policies for technicians) was applied on 2026-12-02.
2. `public.contexto_parcela` and `public.ce_guardar_contexto_visita` run with the caller's privileges (not `SECURITY DEFINER`). Technicians also need read access to the climate/context tables they use and insert access to `public.ce_contextos_visita` — or the team makes these two functions `SECURITY DEFINER`. Decide and add it to the migration before applying.
3. Expose the schema: **Settings → API → Exposed schemas → add `eucanutri`**.
4. Create one Auth user per technician (Authentication → Users → Add user) with metadata `{"full_name": "Nome Apelido"}`; that name fills `responsavel_registo`.

## Installing on a laptop

Hand out **`EucaNutri_Setup.exe`** (about 185 MB). Double-click → Instalar: it installs per user (no administrator rights) in `%LOCALAPPDATA%\Programs\EucaNutri`, adds EucaNutri to the Start menu and the desktop (right-click → *Afixar na barra de tarefas* to pin it), and appears in *Definições → Aplicações* to uninstall. A newer setup updates in place and keeps the downloaded data. Windows shows *"O Windows protegeu o seu PC"* the first time because the app is not code-signed: *Mais informações → Executar mesmo assim*. Then log in once with internet; the app downloads the data.

**Building the installer:**

1. Build the app: `.venv/Scripts/pyinstaller --noconfirm --distpath dist_onnx --workpath build_onnx eucanutri.spec`.
2. Put `config.json` (from `config.example.json`, with the project URL and the **publishable** key from Settings → API) in `dist_onnx/EucaNutri/`. Never use the secret/service key. (`config.json` next to `EucaNutri.exe` wins over `%APPDATA%\EucaNutri\config.json`.)
3. Compile with [Inno Setup 6](https://jrsoftware.org/isinfo.php): `"%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" instalador\eucanutri.iss` → `instalador/saida/EucaNutri_Setup.exe`. Raise `Versao` in the `.iss` for each release.

The icon is drawn by `ferramentas/criar_icone.py`.

## Development

```bash
cd desktop_app
python -m venv .venv
.venv/Scripts/python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu   # dev only
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/python -m pytest                 # 91 tests; -m "not modelo" skips the PyTorch comparison
.venv/Scripts/python -m eucanutri_app          # run the app
.venv/Scripts/pyinstaller --noconfirm eucanutri.spec   # build dist/EucaNutri/
```

**The image model.** The app runs `models/pesos-treino/pesos-treino-1/efficientnet_eucalipto.onnx` with ONNX Runtime, so the installer does not carry PyTorch. When the team retrains, convert the new `.pth` with `.venv/Scripts/python ferramentas/exportar_onnx.py` and run the tests: `test_onnx_da_as_mesmas_probabilidades_que_o_pytorch` checks that both give the same probabilities.

| Package | Responsibility |
|---|---|
| `dados/` | local SQLite store (snapshot, own visits and photos, metadata) |
| `sync/` | Supabase client, session in Windows Credential Manager, download, upload queue, full sync |
| `dominio/` | stand summary, search, nearest stand, new visit and photo import (EXIF GPS → EPSG:3763) |
| `classificador/` | offline EfficientNet-B0 leaf classifier (ONNX Runtime) |
| `chave/` | dichotomous key interface and the visit form fields |
| `relatorio/` | report (evidence for/against N, P, K, B, alternative causes) and PDF |
| `ui/` | theme and screens |
