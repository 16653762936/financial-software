# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(['accounting_app.py'],
             pathex=['.'],
             binaries=[],
             datas=[],
             hiddenimports=[],
             hookspath=[],
             hooksconfig={},
             runtime_hooks=[],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher,
             noarchive=False)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

executable = EXE(pyz,
          a.scripts,
          a.binaries,
          a.zipfiles,
          a.datas,
          [],
          name='会计记账软件',
          debug=False,
          bootloader_ignore_signals=False,
          strip=False,
          upx=True,
          upx_exclude=[],
          runtime_tmpdir=None,
          console=False,
          disable_windowed_traceback=False,
          argv_emulation=False,
          target_arch=None,
          codesign_identity=None,
          entitlements_file=None )

# 如果需要创建安装包，可以使用以下配置
# coll = COLLECT(executable,
#              a.binaries,
#              a.zipfiles,
#              a.datas,
#              strip=False,
#              upx=True,
#              upx_exclude=[],
#              name='会计记账软件')
