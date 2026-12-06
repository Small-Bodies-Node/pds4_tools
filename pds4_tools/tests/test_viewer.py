from __future__ import absolute_import
from __future__ import division
from __future__ import print_function
from __future__ import unicode_literals

import pytest

from . import PDS4ToolsTestCase

from pds4_tools import pds4_read
from pds4_tools.extern import six


@pytest.mark.parametrize('unit', ['W / (sr um m2)', None])
def test_image_view_unit(unit):

    tk = pytest.importorskip('Tkinter' if six.PY2 else 'tkinter')
    pytest.importorskip('matplotlib')
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(str(error))

    from pds4_tools.viewer.core import PDS4Viewer
    from pds4_tools.viewer.image_view import open_image

    viewer = PDS4Viewer(root)
    try:
        structures = pds4_read(PDS4ToolsTestCase.data('\u00e4f.xml'), lazy_load=True, quiet=True)
        structure = structures['data_Primary']
        if unit is not None:
            structure.meta_data['Element_Array']['unit'] = unit

        image = open_image(viewer, structure)
        image.show_window()
        root.update_idletasks()
        header = image._header.winfo_children()[0]
        pixel_line = header.winfo_children()[2]
        widgets = pixel_line.pack_slaves()
        labels = [widget.cget('text') for widget in widgets if isinstance(widget, tk.Label)]

        if unit is None:
            assert labels[-1] == 'Value'
        else:
            assert labels[-2:] == ['Value', 'Unit']
            unit_value = widgets[-1].winfo_children()[0]
            assert unit_value.cget('text') == unit
            assert unit_value.winfo_width() == unit_value.winfo_reqwidth()
    finally:
        viewer.quit()
