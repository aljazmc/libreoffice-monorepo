"""A universal test, for every extension."""

import os
from xml.etree import ElementTree

DESCRIPTION = "{http://openoffice.org/extensions/description/2006}"


def test_description(folder):
    """The identifier of description.xml ends with the folder's name."""
    description = ElementTree.parse(os.path.join(folder, "description.xml"))
    identifier = description.find(f"{DESCRIPTION}identifier").get("value")
    assert identifier.endswith("." + os.path.basename(folder)), identifier
