# coding=utf-8
from __future__ import absolute_import, unicode_literals

import os
from xml.etree import ElementTree as ET

import numpy as np
import pytest

from pds4_tools import pds4_read
from pds4_tools.reader import core, general_objects
from pds4_tools.reader.label_objects import Label

DATA = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'data')


@pytest.mark.parametrize('lazy', [True, False])
@pytest.mark.parametrize('no_scale', [True, False])
def test_product_path_and_real_data(monkeypatch, lazy, no_scale):
    monkeypatch.chdir(DATA)
    relative = os.path.join('.', 'äf.xml')
    absolute = os.path.join(DATA, 'äf.xml')
    a, b = [pds4_read(path, quiet=True, lazy_load=lazy, no_scale=no_scale)
            for path in (relative, absolute)]
    assert a.label.file_path == relative and b.label.file_path == absolute
    assert len(a) == len(b) == 14
    assert a.label.file_path != a[1].parent_filename
    assert a[1].label.file_path == a[1].full_label.file_path == relative
    assert a[1].data_loaded is (not lazy)
    np.testing.assert_array_equal(a[1].data, b[1].data)
    assert a.label.file_path == relative
    assert relative in a.read_in_log


@pytest.mark.parametrize('default', ['convenient', 'unmodified'])
def test_direct_label_and_derivatives(default):
    path = os.path.join(DATA, 'colors.xml')
    label = Label.from_file(path, default_root=default)
    for branch in (label, label[0], label.find('*'), label.findall('*')[0], label.copy(),
                   label[0].copy(), list(label)[0], label.find('*', unmodified=True),
                   label.findall('*', unmodified=False)[0]):
        assert branch.file_path == path
        assert branch.default_root == default
    assert not hasattr(label.find('*', return_ET=True), 'file_path')


def test_manual_label_has_no_path():
    manual = Label(ET.fromstring('<a><b/></a>'), ET.fromstring('<a><b/></a>'))
    assert manual.file_path is manual.copy().file_path is manual[0].file_path is None


def test_remote_origin_not_cache_or_data(monkeypatch):
    base = 'https://pds.example.invalid/test/'
    original = base + 'colors.xml?version=1'
    label_cache = os.path.join(DATA, 'colors.xml')
    data_cache = os.path.join(DATA, 'colors.tab')
    calls = []

    def fake_download(url):
        calls.append(url)
        return {original: label_cache, base + 'colors.tab': data_cache}[url]

    monkeypatch.setattr(core, 'download_file', fake_download)
    monkeypatch.setattr(general_objects, 'download_file', fake_download)
    product = pds4_read(original, quiet=True, lazy_load=True)
    assert calls == [original]
    assert product.label.file_path == product[0].label.file_path == original
    assert product[0].parent_filename == base + 'colors.tab'
    assert not product[0].data_loaded
    data = product[0].data
    local = pds4_read(label_cache, quiet=True)
    np.testing.assert_array_equal(data, local[0].data)
    assert calls == [original, base + 'colors.tab']
    assert product.label.file_path == product.label.copy().file_path == original
