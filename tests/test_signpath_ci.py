"""Assinatura pela SignPath Foundation: o CI só assina com os segredos e nunca quebra sem eles."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def _workflow():
    return (ROOT / '.github' / 'workflows' / 'windows.yml').read_text(encoding='utf-8')


def test_signing_is_gated_by_both_secrets_and_skipped_on_pull_requests():
    wf = _workflow()
    assert "secrets.SIGNPATH_API_TOKEN != ''" in wf and "secrets.SIGNPATH_ORGANIZATION_ID != ''" in wf
    assert "github.event_name != 'pull_request'" in wf.split('SIGNPATH_ENABLED:')[1].splitlines()[0]
    uses = [m.start() for m in re.finditer(r'uses: (signpath/github-action-submit-signing-request|actions/upload-artifact)', wf)]
    assert len(uses) == 4
    for pos in uses:
        step = wf[wf.rfind('- name:', 0, pos):pos]
        assert "if: env.SIGNPATH_ENABLED == 'true'" in step


def test_installer_is_built_from_the_signed_exe_and_checksums_come_after_signing():
    wf = _workflow()
    assert wf.index('substituir pelos EXEs assinados') < wf.index('Inno Setup installer')
    assert wf.index('substituir pelo Setup assinado') < wf.index('- name: Checksums')
    assert wf.index('substituir pelo Setup assinado') < wf.index('Instalar em pasta temporária')
    assert 'actions: read' in wf


def test_exe_and_setup_carry_product_name_and_version_metadata():
    from scripts.make_version_info import render, PRODUCT
    from sat_tool import __version__
    info = render()
    assert f"StringStruct('ProductName', '{PRODUCT}')" in info
    assert f"StringStruct('ProductVersion', '{__version__}')" in info
    assert _workflow().count("--version-file 'signpath-version-info.txt'") == 2
    iss = (ROOT / 'installer' / 'setup.iss').read_text(encoding='utf-8')
    assert 'VersionInfoProductName={#AppName}' in iss and 'VersionInfoProductTextVersion={#AppVersion}' in iss


def test_artifact_configuration_enforces_metadata():
    root = ET.parse(ROOT / '.signpath' / 'artifact-configuration.xml').getroot()
    ns = {'s': 'http://signpath.io/artifact-configuration/v1'}
    pe = root.find('s:zip-file/s:pe-file', ns)
    assert pe.get('product-name') == 'PT2VHF Sat Tool'
    assert pe.get('product-version') == '${version}'
    assert pe.find('s:authenticode-sign', ns) is not None
