# -*- coding: utf-8 -*-
from imio.pm.wsclient.config import ACTION_SUFFIX
from plone import api
from plone.base.interfaces import INonInstallable
from zope.interface import implementer


@implementer(INonInstallable)
class HiddenProfiles:
    def getNonInstallableProfiles(self):
        """Hide the uninstall profile from the site creation and the add-ons control panel."""
        return ["imio.pm.wsclient:uninstall"]


def uninstall(context):
    """Remove the generated actions (the sent elements keep their annotation)."""
    object_buttons = api.portal.get_tool("portal_actions").object_buttons
    object_buttons.manage_delObjects(
        [
            action_id
            for action_id in object_buttons.objectIds()
            if action_id.startswith(ACTION_SUFFIX)
        ]
    )
