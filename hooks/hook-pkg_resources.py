from PyInstaller.utils.hooks import collect_submodules
hiddenimports = collect_submodules('pkg_resources')
