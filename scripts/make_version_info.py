"""Gera o arquivo de versão do Windows (VS_VERSIONINFO) para o PyInstaller.

A SignPath Foundation exige que os EXEs assinados tragam nome do produto e versão nos metadados
(product-name / product-version), conferidos pela configuração em .signpath/artifact-configuration.xml.
Uso: python scripts/make_version_info.py <saida.txt>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sat_tool import __version__  # noqa: E402

PRODUCT = 'PT2VHF Sat Tool'


def render(version: str = __version__) -> str:
    nums = [int(x) for x in version.split('.')][:4]
    nums += [0] * (4 - len(nums))
    tup = tuple(nums)
    return f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={tup}, prodvers={tup}, mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
      StringStruct('CompanyName', 'PT2VHF'),
      StringStruct('FileDescription', '{PRODUCT}'),
      StringStruct('FileVersion', '{version}'),
      StringStruct('InternalName', 'PT2VHF-Sat-Tool'),
      StringStruct('LegalCopyright', 'MIT License - PT2VHF'),
      StringStruct('OriginalFilename', 'PT2VHF-Sat-Tool.exe'),
      StringStruct('ProductName', '{PRODUCT}'),
      StringStruct('ProductVersion', '{version}')])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""


if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else 'build/version_info.txt')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(), encoding='utf-8')
    print(out)
