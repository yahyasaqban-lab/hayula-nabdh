# Hayula Nabdh — Packaging Specs

## Build Native Desktop Bundles

```bash
python3 -m pip install pyinstaller pywebview
```

### macOS (.app)
```bash
pyinstaller --name "HayulaNabdh" \
  --windowed --onefile \
  --add-data "nabdh/web:nabdh/web" \
  --osx-bundle-identifier "xyz.hayula.nabdh" \
  app.py
```

### Windows (.exe)
```bat
pyinstaller --name HayulaNabdh --windowed --onefile ^
  --add-data "nabdh\web;nabdh/web" ^
  app.py
```

### Linux
```bash
pyinstaller --name hayula-nabdh --windowed --onefile \
  --add-data "nabdh/web:nabdh/web" \
  app.py
```
